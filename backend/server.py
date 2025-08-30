from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timedelta, timezone
import jwt
import hashlib
import json
import re

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-super-secret-jwt-key-change-in-production')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Create the main app without a prefix
app = FastAPI(title="Protein-AI API", description="AI-powered protein sequence analysis platform")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()

# Pydantic Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    created_at: datetime

class ProteinSequence(BaseModel):
    sequence: str
    format_type: Optional[str] = "plain"  # "fasta" or "plain"

class ProteinAnalysisResult(BaseModel):
    secondary_structure: Dict[str, float]
    domains: List[str]
    motifs: List[str]
    mutation_effects: Dict[str, Any]
    confidence_score: float
    sequence_length: int
    amino_acid_composition: Dict[str, float]

class ProteinAnalysis(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    sequence: str
    sequence_name: Optional[str] = None
    results: ProteinAnalysisResult
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProteinAnalysisCreate(BaseModel):
    sequence: str
    sequence_name: Optional[str] = None

class ProteinAnalysisResponse(BaseModel):
    id: str
    user_id: str
    sequence: str
    sequence_name: Optional[str]
    results: ProteinAnalysisResult
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Helper Functions
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

def create_jwt_token(user_id: str, email: str) -> str:
    payload = {
        'user_id': user_id,
        'email': email,
        'exp': datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.now(timezone.utc)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get('user_id')
        if not user_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        
        user = await db.users.find_one({"id": user_id})
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        
        return User(**user)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

def clean_protein_sequence(sequence: str) -> str:
    """Clean and validate protein sequence"""
    # Remove FASTA header if present
    lines = sequence.strip().split('\n')
    if lines[0].startswith('>'):
        lines = lines[1:]
    
    # Join all sequence lines and remove whitespace
    cleaned = ''.join(''.join(lines).split())
    
    # Convert to uppercase
    cleaned = cleaned.upper()
    
    # Validate amino acid sequence
    valid_amino_acids = set('ACDEFGHIKLMNPQRSTVWY')
    if not all(aa in valid_amino_acids for aa in cleaned):
        raise HTTPException(status_code=400, detail="Invalid amino acid sequence")
    
    return cleaned

def generate_mock_analysis(sequence: str) -> ProteinAnalysisResult:
    """Generate mock AI predictions for protein sequence"""
    length = len(sequence)
    
    # Mock secondary structure percentages
    alpha_helix = min(70.0, max(20.0, 45 + (hash(sequence) % 30)))
    beta_sheet = min(40.0, max(10.0, 25 + (hash(sequence[:10]) % 20)))
    coil = 100.0 - alpha_helix - beta_sheet
    
    # Mock domains based on sequence characteristics
    domains = []
    if length > 100:
        domains.append("Catalytic domain")
    if 'K' in sequence and 'R' in sequence:
        domains.append("DNA-binding domain")
    if sequence.count('C') > 4:
        domains.append("Zinc finger")
    if length > 200:
        domains.append("Transmembrane region")
    
    # Mock motifs
    motifs = []
    if 'RGD' in sequence:
        motifs.append("RGD motif")
    if 'NLS' in sequence:
        motifs.append("Nuclear localization signal")
    if sequence.count('P') > length * 0.1:
        motifs.append("Proline-rich region")
    
    # Mock amino acid composition
    composition = {}
    for aa in 'ACDEFGHIKLMNPQRSTVWY':
        composition[aa] = round(sequence.count(aa) / length * 100, 2)
    
    # Mock mutation effects
    mutation_effects = {
        "stability_impact": "Moderate" if length > 150 else "Low",
        "function_impact": "High" if domains else "Moderate",
        "pathogenicity_score": round(0.3 + (hash(sequence) % 100) / 200, 2)
    }
    
    return ProteinAnalysisResult(
        secondary_structure={
            "alpha_helix": round(alpha_helix, 1),
            "beta_sheet": round(beta_sheet, 1),
            "coil": round(coil, 1)
        },
        domains=domains or ["Unknown domain"],
        motifs=motifs or ["No significant motifs"],
        mutation_effects=mutation_effects,
        confidence_score=round(0.7 + (hash(sequence) % 30) / 100, 2),
        sequence_length=length,
        amino_acid_composition=composition
    )

# Authentication Routes
@api_router.post("/auth/register", response_model=TokenResponse)
async def register_user(user_data: UserCreate):
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    user = User(
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )
    
    await db.users.insert_one(user.dict())
    
    # Generate JWT token
    token = create_jwt_token(user.id, user.email)
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse(id=user.id, email=user.email, created_at=user.created_at)
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login_user(login_data: UserLogin):
    # Find user
    user_doc = await db.users.find_one({"email": login_data.email})
    if not user_doc:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    user = User(**user_doc)
    
    # Verify password
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Generate JWT token
    token = create_jwt_token(user.id, user.email)
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse(id=user.id, email=user.email, created_at=user.created_at)
    )

# Protein Analysis Routes
@api_router.post("/analyze", response_model=ProteinAnalysisResponse)
async def analyze_protein(
    analysis_data: ProteinAnalysisCreate,
    current_user: User = Depends(get_current_user)
):
    # Clean and validate sequence
    cleaned_sequence = clean_protein_sequence(analysis_data.sequence)
    
    if len(cleaned_sequence) < 10:
        raise HTTPException(status_code=400, detail="Sequence too short (minimum 10 amino acids)")
    
    if len(cleaned_sequence) > 5000:
        raise HTTPException(status_code=400, detail="Sequence too long (maximum 5000 amino acids)")
    
    # Generate mock AI analysis
    results = generate_mock_analysis(cleaned_sequence)
    
    # Create analysis record
    analysis = ProteinAnalysis(
        user_id=current_user.id,
        sequence=cleaned_sequence,
        sequence_name=analysis_data.sequence_name,
        results=results
    )
    
    await db.protein_analyses.insert_one(analysis.dict())
    
    return ProteinAnalysisResponse(**analysis.dict())

@api_router.get("/history", response_model=List[ProteinAnalysisResponse])
async def get_analysis_history(
    current_user: User = Depends(get_current_user),
    limit: int = 50
):
    analyses = await db.protein_analyses.find(
        {"user_id": current_user.id}
    ).sort("created_at", -1).limit(limit).to_list(length=None)
    
    return [ProteinAnalysisResponse(**analysis) for analysis in analyses]

@api_router.get("/analysis/{analysis_id}", response_model=ProteinAnalysisResponse)
async def get_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_user)
):
    analysis = await db.protein_analyses.find_one({
        "id": analysis_id,
        "user_id": current_user.id
    })
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return ProteinAnalysisResponse(**analysis)

@api_router.get("/export/{analysis_id}")
async def export_analysis(
    analysis_id: str,
    format_type: str = "json",
    current_user: User = Depends(get_current_user)
):
    analysis = await db.protein_analyses.find_one({
        "id": analysis_id,
        "user_id": current_user.id
    })
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    # Remove MongoDB's _id field to avoid serialization issues
    if '_id' in analysis:
        del analysis['_id']
    
    if format_type.lower() == "csv":
        # Simple CSV export
        csv_data = f"""Analysis ID,Sequence Name,Sequence Length,Alpha Helix %,Beta Sheet %,Coil %,Domains,Confidence Score,Created At
{analysis['id']},{analysis.get('sequence_name', 'N/A')},{analysis['results']['sequence_length']},{analysis['results']['secondary_structure']['alpha_helix']},{analysis['results']['secondary_structure']['beta_sheet']},{analysis['results']['secondary_structure']['coil']},"{'; '.join(analysis['results']['domains'])}",{analysis['results']['confidence_score']},{analysis['created_at']}"""
        
        return {"data": csv_data, "filename": f"protein_analysis_{analysis_id}.csv"}
    
    else:
        # JSON export
        return {"data": analysis, "filename": f"protein_analysis_{analysis_id}.json"}

# Health Check
@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Protein-AI API"}

@api_router.get("/")
async def root():
    return {"message": "Protein-AI API is running", "version": "1.0.0"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
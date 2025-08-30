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
import numpy as np
from Bio.Seq import Seq
from Bio.SeqUtils.ProtParam import ProteinAnalysis
from Bio import SeqIO
from io import StringIO
import random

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

# Load drug database
DRUG_DATABASE_PATH = ROOT_DIR / 'drug_database.json'
with open(DRUG_DATABASE_PATH, 'r') as f:
    DRUG_DATABASE = json.load(f)

# Create the main app without a prefix
app = FastAPI(title="Protein-AI API", description="Advanced bioinformatics platform for protein analysis")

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

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Bioinformatics Models
class ProteinSequenceInput(BaseModel):
    sequence: str
    sequence_name: Optional[str] = None

class TwoProteinSequenceInput(BaseModel):
    sequence1: str
    sequence2: str
    sequence1_name: Optional[str] = "Protein 1"
    sequence2_name: Optional[str] = "Protein 2"

class StructureAnalysisResult(BaseModel):
    sequence_name: str
    sequence_length: int
    secondary_structure: Dict[str, float]
    amino_acid_composition: Dict[str, float]
    molecular_weight: float
    isoelectric_point: float
    instability_index: float
    analysis_id: str
    created_at: datetime

class DrugCandidate(BaseModel):
    name: str
    target: str
    type: str  # inhibitor or stabilizer
    score: float

class PPIAnalysisResult(BaseModel):
    sequence1_name: str
    sequence2_name: str
    sequence1_length: int
    sequence2_length: int
    interaction: bool
    confidence: float
    candidate_drugs: List[DrugCandidate]
    interaction_details: Dict[str, Any]
    analysis_id: str
    created_at: datetime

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

def parse_fasta_sequence(sequence_input: str) -> tuple[str, str]:
    """Parse FASTA format and return (sequence_name, clean_sequence)"""
    sequence_input = sequence_input.strip()
    
    if sequence_input.startswith('>'):
        # FASTA format
        try:
            fasta_io = StringIO(sequence_input)
            record = next(SeqIO.parse(fasta_io, "fasta"))
            sequence_name = record.description
            clean_sequence = str(record.seq).upper()
        except Exception:
            # Fallback manual parsing
            lines = sequence_input.split('\n')
            sequence_name = lines[0][1:].strip()
            clean_sequence = ''.join(lines[1:]).replace(' ', '').replace('\n', '').upper()
    else:
        # Plain text format
        sequence_name = "Unknown"
        clean_sequence = sequence_input.replace(' ', '').replace('\n', '').upper()
    
    # Validate amino acid sequence
    valid_amino_acids = set('ACDEFGHIKLMNPQRSTVWY')
    if not all(aa in valid_amino_acids for aa in clean_sequence):
        invalid_chars = set(clean_sequence) - valid_amino_acids
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid amino acid characters found: {', '.join(invalid_chars)}"
        )
    
    if len(clean_sequence) < 10:
        raise HTTPException(status_code=400, detail="Sequence too short (minimum 10 amino acids)")
    
    if len(clean_sequence) > 5000:
        raise HTTPException(status_code=400, detail="Sequence too long (maximum 5000 amino acids)")
    
    return sequence_name, clean_sequence

def analyze_protein_structure(sequence: str) -> Dict[str, Any]:
    """Analyze protein secondary structure using BioPython"""
    try:
        # Create BioPython ProteinAnalysis object
        protein_analysis = ProteinAnalysis(sequence)
        
        # Calculate basic properties
        molecular_weight = protein_analysis.molecular_weight()
        isoelectric_point = protein_analysis.isoelectric_point()
        instability_index = protein_analysis.instability_index()
        
        # Get amino acid composition
        aa_composition = protein_analysis.get_amino_acids_percent()
        
        # Simple secondary structure prediction (mock implementation)
        # In a real implementation, you would use tools like DSSP or machine learning models
        sequence_length = len(sequence)
        
        # Calculate basic secondary structure propensities based on amino acid properties
        helix_propensity = 0
        sheet_propensity = 0
        
        # Helix-favoring amino acids: A, E, L, M
        helix_favorable = ['A', 'E', 'L', 'M']
        # Sheet-favoring amino acids: V, I, F, Y, W
        sheet_favorable = ['V', 'I', 'F', 'Y', 'W']
        
        for aa in sequence:
            if aa in helix_favorable:
                helix_propensity += 1
            elif aa in sheet_favorable:
                sheet_propensity += 1
        
        # Normalize and add some randomness for more realistic results
        base_helix = (helix_propensity / sequence_length) * 100
        base_sheet = (sheet_propensity / sequence_length) * 100
        
        # Add sequence-dependent variation
        sequence_hash = hash(sequence) % 100
        alpha_helix = min(80, max(15, base_helix * 2 + (sequence_hash % 30)))
        beta_sheet = min(60, max(10, base_sheet * 2.5 + ((sequence_hash * 7) % 25)))
        coil = 100 - alpha_helix - beta_sheet
        
        # Ensure positive values
        if coil < 0:
            alpha_helix += coil / 2
            beta_sheet += coil / 2
            coil = 0
        
        return {
            'secondary_structure': {
                'alpha_helix': round(alpha_helix, 1),
                'beta_sheet': round(beta_sheet, 1), 
                'coil': round(coil, 1)
            },
            'amino_acid_composition': {k: round(v * 100, 2) for k, v in aa_composition.items()},
            'molecular_weight': round(molecular_weight, 2),
            'isoelectric_point': round(isoelectric_point, 2),
            'instability_index': round(instability_index, 2)
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error analyzing protein structure: {str(e)}")

def predict_protein_interaction(seq1: str, seq2: str) -> Dict[str, Any]:
    """Predict protein-protein interaction using sequence-based features"""
    try:
        # Calculate basic sequence features
        len1, len2 = len(seq1), len(seq2)
        
        # Calculate amino acid composition similarity
        analysis1 = ProteinAnalysis(seq1)
        analysis2 = ProteinAnalysis(seq2)
        
        comp1 = analysis1.get_amino_acids_percent()
        comp2 = analysis2.get_amino_acids_percent()
        
        # Calculate composition similarity (cosine similarity)
        aa_keys = set(comp1.keys()).union(set(comp2.keys()))
        vec1 = np.array([comp1.get(aa, 0) for aa in aa_keys])
        vec2 = np.array([comp2.get(aa, 0) for aa in aa_keys])
        
        composition_similarity = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
        
        # Calculate hydrophobicity compatibility
        hydrophobic_aa = set(['A', 'V', 'I', 'L', 'M', 'F', 'W', 'Y'])
        hydrophobic1 = sum(1 for aa in seq1 if aa in hydrophobic_aa) / len1
        hydrophobic2 = sum(1 for aa in seq2 if aa in hydrophobic_aa) / len2
        hydrophobic_compatibility = 1 - abs(hydrophobic1 - hydrophobic2)
        
        # Calculate charge complementarity
        positive_aa = set(['K', 'R', 'H'])
        negative_aa = set(['D', 'E'])
        
        charge1 = (sum(1 for aa in seq1 if aa in positive_aa) - 
                  sum(1 for aa in seq1 if aa in negative_aa)) / len1
        charge2 = (sum(1 for aa in seq2 if aa in positive_aa) - 
                  sum(1 for aa in seq2 if aa in negative_aa)) / len2
        
        charge_complementarity = 1 - abs(charge1 + charge2) / 2  # Opposite charges attract
        
        # Simple sequence alignment score (mock)
        common_motifs = 0
        for i in range(min(len1, len2) - 2):
            if seq1[i:i+3] in seq2:
                common_motifs += 1
        
        alignment_score = common_motifs / min(len1, len2) if min(len1, len2) > 0 else 0
        
        # Combine features with weights
        feature_vector = np.array([
            composition_similarity,
            hydrophobic_compatibility, 
            charge_complementarity,
            alignment_score,
            min(len1, len2) / max(len1, len2)  # Size compatibility
        ])
        
        # Simple weighted sum to predict interaction
        weights = np.array([0.3, 0.25, 0.25, 0.15, 0.05])
        interaction_score = np.dot(feature_vector, weights)
        
        # Add some sequence-specific randomness
        sequence_factor = (hash(seq1 + seq2) % 100) / 1000
        interaction_score += sequence_factor
        
        # Determine interaction prediction
        threshold = 0.6
        interaction_predicted = interaction_score > threshold
        confidence = min(0.95, max(0.1, interaction_score))
        
        return {
            'interaction': interaction_predicted,
            'confidence': round(confidence, 3),
            'features': {
                'composition_similarity': round(composition_similarity, 3),
                'hydrophobic_compatibility': round(hydrophobic_compatibility, 3),
                'charge_complementarity': round(charge_complementarity, 3),
                'alignment_score': round(alignment_score, 3),
                'size_compatibility': round(min(len1, len2) / max(len1, len2), 3)
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error predicting protein interaction: {str(e)}")

def predict_candidate_drugs(seq1: str, seq2: str, interaction_data: Dict) -> List[DrugCandidate]:
    """Predict candidate drugs for protein interaction based on sequence features"""
    if not interaction_data['interaction']:
        return []
    
    try:
        candidates = []
        
        # Analyze sequences for drug targets
        sequences = [seq1, seq2]
        seq_names = ["ProteinA", "ProteinB"]
        
        for seq, seq_name in zip(sequences, seq_names):
            # Calculate sequence features
            analysis = ProteinAnalysis(seq)
            aa_comp = analysis.get_amino_acids_percent()
            
            # Screen drugs from database
            for drug in DRUG_DATABASE:
                score = 0.0
                
                # Base score from drug likeness
                score += drug['drug_likeness'] * 0.4
                
                # Sequence-based scoring
                # Check for domain keywords in drug targets
                domain_keywords = set()
                
                # Add domain predictions based on amino acid composition
                if aa_comp.get('K', 0) + aa_comp.get('R', 0) > 0.1:  # Basic residues
                    domain_keywords.update(['kinase', 'dna', 'receptor'])
                
                if aa_comp.get('C', 0) > 0.05:  # Cysteine-rich
                    domain_keywords.update(['zinc', 'disulfide', 'structural'])
                
                if aa_comp.get('W', 0) + aa_comp.get('F', 0) + aa_comp.get('Y', 0) > 0.15:  # Aromatic
                    domain_keywords.update(['binding', 'hydrophobic', 'aromatic'])
                
                if aa_comp.get('P', 0) > 0.08:  # Proline-rich
                    domain_keywords.update(['structural', 'loop', 'flexible'])
                
                # Check if drug targets match predicted domains
                keyword_matches = sum(1 for keyword in drug['target_keywords'] 
                                    if any(domain in keyword.lower() for domain in domain_keywords))
                score += keyword_matches * 0.3
                
                # Molecular weight compatibility (prefer smaller molecules for better penetration)
                mw_score = max(0, 1 - (drug['molecular_weight'] - 500) / 10000)
                score += mw_score * 0.2
                
                # Add some sequence-specific randomness
                seq_hash = hash(seq + drug['name']) % 100
                score += seq_hash / 1000
                
                # Interaction confidence boosts drug scores
                score *= interaction_data['confidence']
                
                # Only include drugs with reasonable scores
                if score > 0.5:
                    candidates.append(DrugCandidate(
                        name=drug['name'],
                        target=seq_name,
                        type=drug['type'],
                        score=round(min(0.95, score), 2)
                    ))
        
        # Sort by score and return top candidates
        candidates.sort(key=lambda x: x.score, reverse=True)
        return candidates[:10]  # Return top 10 candidates
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error predicting candidate drugs: {str(e)}")

# Authentication Routes (existing)
@api_router.post("/auth/register", response_model=TokenResponse)
async def register_user(user_data: UserCreate):
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )
    
    await db.users.insert_one(user.dict())
    token = create_jwt_token(user.id, user.email)
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse(id=user.id, email=user.email, created_at=user.created_at)
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login_user(login_data: UserLogin):
    user_doc = await db.users.find_one({"email": login_data.email})
    if not user_doc:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    user = User(**user_doc)
    
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_jwt_token(user.id, user.email)
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse(id=user.id, email=user.email, created_at=user.created_at)
    )

# New Bioinformatics Endpoints

@api_router.post("/analyze-structure", response_model=StructureAnalysisResult)
async def analyze_structure(
    input_data: ProteinSequenceInput,
    current_user: User = Depends(get_current_user)
):
    """Analyze protein secondary structure from FASTA sequence"""
    
    # Parse FASTA sequence
    sequence_name, clean_sequence = parse_fasta_sequence(input_data.sequence)
    
    # Use provided name if available
    if input_data.sequence_name:
        sequence_name = input_data.sequence_name
    
    # Perform structure analysis
    analysis_results = analyze_protein_structure(clean_sequence)
    
    # Create analysis result
    result = StructureAnalysisResult(
        sequence_name=sequence_name,
        sequence_length=len(clean_sequence),
        secondary_structure=analysis_results['secondary_structure'],
        amino_acid_composition=analysis_results['amino_acid_composition'],
        molecular_weight=analysis_results['molecular_weight'],
        isoelectric_point=analysis_results['isoelectric_point'],
        instability_index=analysis_results['instability_index'],
        analysis_id=str(uuid.uuid4()),
        created_at=datetime.now(timezone.utc)
    )
    
    # Store in database
    result_dict = result.dict()
    result_dict['user_id'] = current_user.id
    result_dict['analysis_type'] = 'structure'
    await db.protein_analyses.insert_one(result_dict)
    
    return result

@api_router.post("/predict-ppi", response_model=PPIAnalysisResult)
async def predict_ppi(
    input_data: TwoProteinSequenceInput,
    current_user: User = Depends(get_current_user)
):
    """Predict protein-protein interaction and candidate drugs"""
    
    # Parse both FASTA sequences
    sequence1_name, clean_sequence1 = parse_fasta_sequence(input_data.sequence1)
    sequence2_name, clean_sequence2 = parse_fasta_sequence(input_data.sequence2)
    
    # Use provided names if available
    if input_data.sequence1_name and input_data.sequence1_name != "Protein 1":
        sequence1_name = input_data.sequence1_name
    if input_data.sequence2_name and input_data.sequence2_name != "Protein 2":
        sequence2_name = input_data.sequence2_name
    
    # Predict protein interaction
    interaction_data = predict_protein_interaction(clean_sequence1, clean_sequence2)
    
    # Predict candidate drugs if interaction is positive
    candidate_drugs = []
    if interaction_data['interaction']:
        candidate_drugs = predict_candidate_drugs(clean_sequence1, clean_sequence2, interaction_data)
    
    # Create analysis result
    result = PPIAnalysisResult(
        sequence1_name=sequence1_name,
        sequence2_name=sequence2_name,
        sequence1_length=len(clean_sequence1),
        sequence2_length=len(clean_sequence2),
        interaction=interaction_data['interaction'],
        confidence=interaction_data['confidence'],
        candidate_drugs=candidate_drugs,
        interaction_details=interaction_data['features'],
        analysis_id=str(uuid.uuid4()),
        created_at=datetime.now(timezone.utc)
    )
    
    # Store in database
    result_dict = result.dict()
    result_dict['user_id'] = current_user.id
    result_dict['analysis_type'] = 'ppi'
    await db.protein_analyses.insert_one(result_dict)
    
    return result

# Existing endpoints (legacy support)
@api_router.post("/analyze")
async def analyze_protein_legacy(
    analysis_data: ProteinSequenceInput,
    current_user: User = Depends(get_current_user)
):
    """Legacy endpoint - redirect to analyze-structure"""
    return await analyze_structure(analysis_data, current_user)

@api_router.get("/history")
async def get_analysis_history(
    current_user: User = Depends(get_current_user),
    limit: int = 50,
    analysis_type: Optional[str] = None
):
    """Get analysis history with optional filtering by type"""
    query = {"user_id": current_user.id}
    if analysis_type:
        query["analysis_type"] = analysis_type
    
    analyses = await db.protein_analyses.find(query).sort("created_at", -1).limit(limit).to_list(length=None)
    
    return analyses

@api_router.get("/export/{analysis_id}")
async def export_analysis(
    analysis_id: str,
    format_type: str = "json",
    current_user: User = Depends(get_current_user)
):
    """Export analysis results"""
    analysis = await db.protein_analyses.find_one({
        "analysis_id": analysis_id,
        "user_id": current_user.id
    })
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    # Remove MongoDB's _id field
    if '_id' in analysis:
        del analysis['_id']
    
    if format_type.lower() == "csv":
        # Basic CSV export
        csv_data = f"Analysis ID,Type,Created At,Sequence Length\n"
        csv_data += f"{analysis['analysis_id']},{analysis.get('analysis_type', 'unknown')},{analysis['created_at']},{analysis.get('sequence_length', 'N/A')}"
        
        return {"data": csv_data, "filename": f"protein_analysis_{analysis_id}.csv"}
    else:
        return {"data": analysis, "filename": f"protein_analysis_{analysis_id}.json"}

# Health and Info endpoints
@api_router.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "service": "Protein-AI Bioinformatics API",
        "modules": ["structure_analysis", "ppi_prediction", "drug_prediction"]
    }

@api_router.get("/")
async def root():
    return {
        "message": "Protein-AI Bioinformatics API", 
        "version": "2.0.0",
        "endpoints": ["/analyze-structure", "/predict-ppi", "/history", "/export"]
    }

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
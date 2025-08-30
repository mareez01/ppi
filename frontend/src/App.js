import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { Badge } from "./components/ui/badge";
import { Progress } from "./components/ui/progress";
import { Textarea } from "./components/ui/textarea";
import { Label } from "./components/ui/label";
import { Separator } from "./components/ui/separator";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./components/ui/select";
import { toast, Toaster } from "sonner";
import { 
  DnaIcon, 
  FlaskConical, 
  History, 
  LogOut, 
  Upload, 
  Download,
  Loader2,
  User,
  Mail,
  Lock,
  BarChart3,
  Microscope,
  Atom,
  ChevronRight,
  Zap,
  Link,
  Pill,
  Filter,
  TrendingUp,
  Activity,
  Cpu
} from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Authentication Context
const AuthContext = React.createContext();

const useAuth = () => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      try {
        const payload = JSON.parse(atob(token.split('.')[1]));
        setUser({ id: payload.user_id, email: payload.email });
      } catch (e) {
        logout();
      }
    }
  }, [token]);

  const login = (token, user) => {
    localStorage.setItem('token', token);
    setToken(token);
    setUser(user);
    axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    delete axios.defaults.headers.common['Authorization'];
  };

  return { user, login, logout, isAuthenticated: !!user };
};

// Navigation Component
const Navigation = ({ user, logout }) => {
  return (
    <nav className="bg-gradient-to-r from-emerald-50 to-cyan-50 border-b border-emerald-100 px-6 py-4">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="flex items-center justify-center w-10 h-10 bg-gradient-to-br from-emerald-500 to-cyan-600 rounded-xl">
            <DnaIcon className="h-6 w-6 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-bold bg-gradient-to-r from-emerald-600 to-cyan-600 bg-clip-text text-transparent">
              Protein-AI
            </h1>
            <p className="text-sm text-emerald-600">Advanced Bioinformatics Platform</p>
          </div>
        </div>
        
        {user && (
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2 text-emerald-700">
              <User className="h-4 w-4" />
              <span className="text-sm font-medium">{user.email}</span>
            </div>
            <Button 
              onClick={logout} 
              variant="outline" 
              size="sm"
              className="border-emerald-200 text-emerald-700 hover:bg-emerald-50"
            >
              <LogOut className="h-4 w-4 mr-2" />
              Logout
            </Button>
          </div>
        )}
      </div>
    </nav>
  );
};

// Login/Register Component
const AuthPage = ({ login }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const endpoint = isLogin ? "/auth/login" : "/auth/register";
      const response = await axios.post(`${API}${endpoint}`, { email, password });
      
      login(response.data.access_token, response.data.user);
      toast.success(isLogin ? "Login successful!" : "Account created successfully!");
      
    } catch (error) {
      toast.error(error.response?.data?.detail || "Authentication failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-cyan-50 to-blue-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md border-0 shadow-2xl bg-white/80 backdrop-blur-sm">
        <CardHeader className="text-center space-y-4">
          <div className="mx-auto w-16 h-16 bg-gradient-to-br from-emerald-500 to-cyan-600 rounded-2xl flex items-center justify-center">
            <DnaIcon className="h-8 w-8 text-white" />
          </div>
          <div>
            <CardTitle className="text-2xl font-bold bg-gradient-to-r from-emerald-600 to-cyan-600 bg-clip-text text-transparent">
              Protein-AI
            </CardTitle>
            <CardDescription className="text-emerald-600">
              {isLogin ? "Sign in to your account" : "Create your account"}
            </CardDescription>
          </div>
        </CardHeader>
        
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="email" className="text-emerald-700">Email</Label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-emerald-500" />
                <Input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Enter your email"
                  className="pl-10 border-emerald-200 focus:border-emerald-400"
                  required
                />
              </div>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="password" className="text-emerald-700">Password</Label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-emerald-500" />
                <Input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className="pl-10 border-emerald-200 focus:border-emerald-400"
                  required
                />
              </div>
            </div>
            
            <Button 
              type="submit" 
              className="w-full bg-gradient-to-r from-emerald-500 to-cyan-600 hover:from-emerald-600 hover:to-cyan-700"
              disabled={loading}
            >
              {loading ? (
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              ) : null}
              {isLogin ? "Sign In" : "Create Account"}
            </Button>
          </form>
          
          <div className="mt-6 text-center">
            <button
              onClick={() => setIsLogin(!isLogin)}
              className="text-emerald-600 hover:text-emerald-700 text-sm font-medium"
            >
              {isLogin ? "Don't have an account? Sign up" : "Already have an account? Sign in"}
            </button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

// Protein Analysis Page Component
const ProteinAnalysisPage = () => {
  const [sequence, setSequence] = useState("");
  const [sequenceName, setSequenceName] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleAnalyze = async () => {
    if (!sequence.trim()) {
      toast.error("Please enter a protein sequence");
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/analyze-structure`, {
        sequence: sequence.trim(),
        sequence_name: sequenceName.trim() || null
      });
      
      setResult(response.data);
      toast.success("Structure analysis completed!");
      
    } catch (error) {
      toast.error(error.response?.data?.detail || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="text-center space-y-2">
        <h2 className="text-3xl font-bold bg-gradient-to-r from-emerald-600 to-cyan-600 bg-clip-text text-transparent">
          Protein Structure Analysis
        </h2>
        <p className="text-emerald-600">
          Analyze secondary structure composition of your protein sequence
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Input Section */}
        <Card className="border-emerald-100 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-emerald-50 to-cyan-50">
            <CardTitle className="flex items-center text-emerald-700">
              <Upload className="h-5 w-5 mr-2" />
              Input Sequence
            </CardTitle>
            <CardDescription className="text-emerald-600">
              Enter your protein sequence in FASTA or plain text format
            </CardDescription>
          </CardHeader>
          
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="sequenceName" className="text-emerald-700">Sequence Name (Optional)</Label>
              <Input
                id="sequenceName"
                value={sequenceName}
                onChange={(e) => setSequenceName(e.target.value)}
                placeholder="e.g., Human Insulin"
                className="border-emerald-200 focus:border-emerald-400"
              />
            </div>
            
            <div>
              <Label htmlFor="sequence" className="text-emerald-700">Protein Sequence</Label>
              <Textarea
                id="sequence"
                value={sequence}
                onChange={(e) => setSequence(e.target.value)}
                placeholder="Paste your protein sequence here...&#10;&#10;Example:&#10;>Human_Insulin&#10;MALWMRLLPLLALLALWGPDPAAAFVNQHLCGSHLVEALYLVCGERGFFYTPKTRREAEDLQVGQVELGGGPGAGSLQPLALEGSLQKRGIVEQCCTSICSLYQLENYCN"
                rows={8}
                className="border-emerald-200 focus:border-emerald-400 font-mono text-sm"
              />
            </div>
            
            <Button 
              onClick={handleAnalyze} 
              disabled={loading || !sequence.trim()}
              className="w-full bg-gradient-to-r from-emerald-500 to-cyan-600 hover:from-emerald-600 hover:to-cyan-700"
            >
              {loading ? (
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <Atom className="h-4 w-4 mr-2" />
              )}
              {loading ? "Analyzing..." : "Analyze Structure"}
            </Button>
          </CardContent>
        </Card>

        {/* Results Section */}
        <Card className="border-emerald-100 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-emerald-50 to-cyan-50">
            <CardTitle className="flex items-center text-emerald-700">
              <BarChart3 className="h-5 w-5 mr-2" />
              Structure Results
            </CardTitle>
          </CardHeader>
          
          <CardContent>
            {!result ? (
              <div className="text-center py-8 text-emerald-500">
                <Microscope className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>Structure analysis results will appear here</p>
              </div>
            ) : (
              <div className="space-y-6">
                {/* Header Info */}
                <div className="bg-emerald-50 p-4 rounded-lg">
                  <h3 className="font-semibold text-emerald-700">
                    {result.sequence_name || "Unnamed Sequence"}
                  </h3>
                  <div className="text-sm text-emerald-600 mt-1 space-y-1">
                    <p>Length: {result.sequence_length} residues</p>
                    <p>Molecular Weight: {result.molecular_weight} Da</p>
                    <p>Isoelectric Point: {result.isoelectric_point}</p>
                    <p>Instability Index: {result.instability_index}</p>
                  </div>
                </div>

                {/* Secondary Structure Chart */}
                <div>
                  <h4 className="font-semibold text-emerald-700 mb-3 flex items-center">
                    <Atom className="h-4 w-4 mr-2" />
                    Secondary Structure Composition
                  </h4>
                  <div className="space-y-3">
                    {Object.entries(result.secondary_structure).map(([type, value]) => (
                      <div key={type}>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="capitalize text-emerald-600">{type.replace('_', ' ')}</span>
                          <span className="text-emerald-700 font-medium">{value}%</span>
                        </div>
                        <Progress 
                          value={value} 
                          className="h-3"
                          style={{
                            background: type === 'alpha_helix' ? '#ef4444' : 
                                      type === 'beta_sheet' ? '#3b82f6' : '#10b981'
                          }}
                        />
                      </div>
                    ))}
                  </div>
                </div>

                <Separator />

                {/* Amino Acid Composition */}
                <div>
                  <h4 className="font-semibold text-emerald-700 mb-3">Top Amino Acids</h4>
                  <div className="grid grid-cols-3 gap-2">
                    {Object.entries(result.amino_acid_composition)
                      .sort((a, b) => b[1] - a[1])
                      .slice(0, 6)
                      .map(([aa, percent]) => (
                        <div key={aa} className="bg-gray-50 p-2 rounded text-center">
                          <div className="font-mono font-bold text-emerald-700">{aa}</div>
                          <div className="text-xs text-gray-600">{percent}%</div>
                        </div>
                      ))
                    }
                  </div>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

// PPI & Drug Prediction Page Component
const PPIAnalysisPage = () => {
  const [sequence1, setSequence1] = useState("");
  const [sequence2, setSequence2] = useState("");
  const [sequence1Name, setSequence1Name] = useState("");
  const [sequence2Name, setSequence2Name] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [drugFilter, setDrugFilter] = useState("all");

  const handleAnalyze = async () => {
    if (!sequence1.trim() || !sequence2.trim()) {
      toast.error("Please enter both protein sequences");
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/predict-ppi`, {
        sequence1: sequence1.trim(),
        sequence2: sequence2.trim(),
        sequence1_name: sequence1Name.trim() || "Protein 1",
        sequence2_name: sequence2Name.trim() || "Protein 2"
      });
      
      setResult(response.data);
      toast.success("PPI analysis completed!");
      
    } catch (error) {
      toast.error(error.response?.data?.detail || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  const filteredDrugs = result?.candidate_drugs?.filter(drug => {
    if (drugFilter === "all") return true;
    return drug.type === drugFilter;
  }) || [];

  return (
    <div className="space-y-6">
      <div className="text-center space-y-2">
        <h2 className="text-3xl font-bold bg-gradient-to-r from-emerald-600 to-cyan-600 bg-clip-text text-transparent">
          Protein-Protein Interaction & Drug Prediction
        </h2>
        <p className="text-emerald-600">
          Predict interactions between two proteins and discover candidate drugs
        </p>
      </div>

      {/* Input Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="border-emerald-100 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-emerald-50 to-cyan-50">
            <CardTitle className="flex items-center text-emerald-700">
              <Link className="h-5 w-5 mr-2" />
              Protein Sequences
            </CardTitle>
            <CardDescription className="text-emerald-600">
              Enter two protein sequences to analyze their interaction
            </CardDescription>
          </CardHeader>
          
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label className="text-emerald-700">Protein 1 Name</Label>
                <Input
                  value={sequence1Name}
                  onChange={(e) => setSequence1Name(e.target.value)}
                  placeholder="e.g., p53"
                  className="border-emerald-200 focus:border-emerald-400"
                />
              </div>
              <div>
                <Label className="text-emerald-700">Protein 2 Name</Label>
                <Input
                  value={sequence2Name}
                  onChange={(e) => setSequence2Name(e.target.value)}
                  placeholder="e.g., MDM2"
                  className="border-emerald-200 focus:border-emerald-400"
                />
              </div>
            </div>
            
            <div>
              <Label className="text-emerald-700">Protein 1 Sequence</Label>
              <Textarea
                value={sequence1}
                onChange={(e) => setSequence1(e.target.value)}
                placeholder="Enter first protein sequence..."
                rows={4}
                className="border-emerald-200 focus:border-emerald-400 font-mono text-sm"
              />
            </div>
            
            <div>
              <Label className="text-emerald-700">Protein 2 Sequence</Label>
              <Textarea
                value={sequence2}
                onChange={(e) => setSequence2(e.target.value)}
                placeholder="Enter second protein sequence..."
                rows={4}
                className="border-emerald-200 focus:border-emerald-400 font-mono text-sm"
              />
            </div>
            
            <Button 
              onClick={handleAnalyze} 
              disabled={loading || !sequence1.trim() || !sequence2.trim()}
              className="w-full bg-gradient-to-r from-emerald-500 to-cyan-600 hover:from-emerald-600 hover:to-cyan-700"
            >
              {loading ? (
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <Zap className="h-4 w-4 mr-2" />
              )}
              {loading ? "Analyzing..." : "Predict Interaction"}
            </Button>
          </CardContent>
        </Card>

        {/* Interaction Results */}
        <Card className="border-emerald-100 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-emerald-50 to-cyan-50">
            <CardTitle className="flex items-center text-emerald-700">
              <Activity className="h-5 w-5 mr-2" />
              Interaction Prediction
            </CardTitle>
          </CardHeader>
          
          <CardContent>
            {!result ? (
              <div className="text-center py-8 text-emerald-500">
                <Link className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>Interaction prediction will appear here</p>
              </div>
            ) : (
              <div className="space-y-6">
                {/* Interaction Status */}
                <div className={`p-4 rounded-lg ${result.interaction ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className={`font-semibold ${result.interaction ? 'text-green-700' : 'text-red-700'}`}>
                        {result.interaction ? 'Interaction Predicted' : 'No Interaction Predicted'}
                      </h3>
                      <p className={`text-sm ${result.interaction ? 'text-green-600' : 'text-red-600'}`}>
                        {result.sequence1_name} ↔ {result.sequence2_name}
                      </p>
                    </div>
                    <div className="text-right">
                      <div className={`text-2xl font-bold ${result.interaction ? 'text-green-700' : 'text-red-700'}`}>
                        {(result.confidence * 100).toFixed(1)}%
                      </div>
                      <div className="text-xs text-gray-600">Confidence</div>
                    </div>
                  </div>
                </div>

                {/* Interaction Features */}
                {result.interaction_details && (
                  <div>
                    <h4 className="font-semibold text-emerald-700 mb-3">Analysis Features</h4>
                    <div className="grid grid-cols-2 gap-3 text-sm">
                      {Object.entries(result.interaction_details).map(([feature, value]) => (
                        <div key={feature} className="bg-gray-50 p-2 rounded">
                          <div className="font-medium text-gray-700 capitalize">
                            {feature.replace('_', ' ')}
                          </div>
                          <div className="text-emerald-600">{value}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Sequence Info */}
                <div className="bg-emerald-50 p-3 rounded-lg text-sm">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <span className="font-medium text-emerald-700">{result.sequence1_name}:</span>
                      <span className="text-emerald-600 ml-2">{result.sequence1_length} residues</span>
                    </div>
                    <div>
                      <span className="font-medium text-emerald-700">{result.sequence2_name}:</span>
                      <span className="text-emerald-600 ml-2">{result.sequence2_length} residues</span>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Drug Candidates Table */}
      {result && result.candidate_drugs && result.candidate_drugs.length > 0 && (
        <Card className="border-emerald-100 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-emerald-50 to-cyan-50">
            <CardTitle className="flex items-center justify-between text-emerald-700">
              <div className="flex items-center">
                <Pill className="h-5 w-5 mr-2" />
                Candidate Drugs ({filteredDrugs.length})
              </div>
              <div className="flex items-center space-x-2">
                <Filter className="h-4 w-4 text-emerald-600" />
                <Select value={drugFilter} onValueChange={setDrugFilter}>
                  <SelectTrigger className="w-32 text-sm">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Types</SelectItem>
                    <SelectItem value="inhibitor">Inhibitor</SelectItem>
                    <SelectItem value="stabilizer">Stabilizer</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </CardTitle>
            <CardDescription className="text-emerald-600">
              Predicted drugs that may modulate the protein interaction
            </CardDescription>
          </CardHeader>
          
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-emerald-100">
                    <th className="text-left p-3 font-semibold text-emerald-700">Drug Name</th>
                    <th className="text-left p-3 font-semibold text-emerald-700">Target</th>
                    <th className="text-left p-3 font-semibold text-emerald-700">Type</th>
                    <th className="text-left p-3 font-semibold text-emerald-700">Score</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredDrugs.map((drug, index) => (
                    <tr key={index} className="border-b border-gray-100 hover:bg-emerald-50">
                      <td className="p-3">
                        <div className="font-medium text-emerald-700">{drug.name}</div>
                      </td>
                      <td className="p-3">
                        <Badge variant="outline" className="border-emerald-200 text-emerald-700">
                          {drug.target}
                        </Badge>
                      </td>
                      <td className="p-3">
                        <Badge 
                          variant={drug.type === 'inhibitor' ? 'destructive' : 'secondary'}
                          className={drug.type === 'inhibitor' ? 'bg-red-100 text-red-700' : 'bg-blue-100 text-blue-700'}
                        >
                          {drug.type}
                        </Badge>
                      </td>
                      <td className="p-3">
                        <div className="flex items-center space-x-2">
                          <div className="flex-1 bg-gray-200 rounded-full h-2">
                            <div 
                              className="bg-gradient-to-r from-emerald-500 to-cyan-600 h-2 rounded-full"
                              style={{ width: `${drug.score * 100}%` }}
                            />
                          </div>
                          <span className="text-sm font-medium text-emerald-700">
                            {(drug.score * 100).toFixed(0)}%
                          </span>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            
            {filteredDrugs.length === 0 && (
              <div className="text-center py-8 text-gray-500">
                <Pill className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>No drugs found matching the selected filter</p>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
};

// Main App Component
function App() {
  const auth = useAuth();

  return (
    <AuthContext.Provider value={auth}>
      <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-white to-cyan-50">
        <Toaster position="top-right" />
        
        <BrowserRouter>
          {auth.isAuthenticated ? (
            <>
              <Navigation user={auth.user} logout={auth.logout} />
              
              <main className="py-8">
                <Tabs defaultValue="protein-analysis" className="max-w-7xl mx-auto px-6">
                  <div className="flex justify-center mb-8">
                    <TabsList className="grid w-full max-w-2xl grid-cols-2 bg-emerald-50 border-emerald-200">
                      <TabsTrigger 
                        value="protein-analysis" 
                        className="data-[state=active]:bg-white data-[state=active]:text-emerald-700"
                      >
                        <Atom className="h-4 w-4 mr-2" />
                        Protein Analysis
                      </TabsTrigger>
                      <TabsTrigger 
                        value="ppi-prediction"
                        className="data-[state=active]:bg-white data-[state=active]:text-emerald-700"
                      >
                        <Zap className="h-4 w-4 mr-2" />
                        PPI & Drug Prediction
                      </TabsTrigger>
                    </TabsList>
                  </div>
                  
                  <TabsContent value="protein-analysis">
                    <ProteinAnalysisPage />
                  </TabsContent>
                  
                  <TabsContent value="ppi-prediction">
                    <PPIAnalysisPage />
                  </TabsContent>
                </Tabs>
              </main>
            </>
          ) : (
            <AuthPage login={auth.login} />
          )}
        </BrowserRouter>
      </div>
    </AuthContext.Provider>
  );
}

export default App;
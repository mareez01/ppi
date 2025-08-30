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
  ChevronRight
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
      // Decode JWT to get user info (simple decode, not verified)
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
            <p className="text-sm text-emerald-600">Advanced Protein Analysis Platform</p>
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

// Analysis Page Component
const AnalysisPage = () => {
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
      const response = await axios.post(`${API}/analyze`, {
        sequence: sequence.trim(),
        sequence_name: sequenceName.trim() || null
      });
      
      setResult(response.data);
      toast.success("Analysis completed successfully!");
      
    } catch (error) {
      toast.error(error.response?.data?.detail || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (format) => {
    if (!result) return;
    
    try {
      const response = await axios.get(`${API}/export/${result.id}?format_type=${format}`);
      
      const blob = new Blob([format === 'csv' ? response.data.data : JSON.stringify(response.data.data, null, 2)], {
        type: format === 'csv' ? 'text/csv' : 'application/json'
      });
      
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = response.data.filename;
      a.click();
      window.URL.revokeObjectURL(url);
      
      toast.success(`Exported as ${format.toUpperCase()}`);
    } catch (error) {
      toast.error("Export failed");
    }
  };

  return (
    <div className="max-w-6xl mx-auto p-6 space-y-6">
      <div className="text-center space-y-2">
        <h2 className="text-3xl font-bold bg-gradient-to-r from-emerald-600 to-cyan-600 bg-clip-text text-transparent">
          Protein Sequence Analysis
        </h2>
        <p className="text-emerald-600">
          Upload or paste your protein sequence to get AI-powered structural insights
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
                placeholder="e.g., Protein X variant 1"
                className="border-emerald-200 focus:border-emerald-400"
              />
            </div>
            
            <div>
              <Label htmlFor="sequence" className="text-emerald-700">Protein Sequence</Label>
              <Textarea
                id="sequence"
                value={sequence}
                onChange={(e) => setSequence(e.target.value)}
                placeholder="Paste your protein sequence here...&#10;&#10;Example:&#10;>Sequence_1&#10;MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG"
                rows={8}
                className="border-emerald-200 focus:border-emerald-400 font-mono text-sm"
              />
              <p className="text-xs text-emerald-500 mt-1">
                Supports FASTA format or plain amino acid sequences (10-5000 residues)
              </p>
            </div>
            
            <Button 
              onClick={handleAnalyze} 
              disabled={loading || !sequence.trim()}
              className="w-full bg-gradient-to-r from-emerald-500 to-cyan-600 hover:from-emerald-600 hover:to-cyan-700"
            >
              {loading ? (
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <FlaskConical className="h-4 w-4 mr-2" />
              )}
              {loading ? "Analyzing..." : "Analyze Sequence"}
            </Button>
          </CardContent>
        </Card>

        {/* Results Section */}
        <Card className="border-emerald-100 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-emerald-50 to-cyan-50">
            <CardTitle className="flex items-center text-emerald-700">
              <BarChart3 className="h-5 w-5 mr-2" />
              Analysis Results
            </CardTitle>
            {result && (
              <div className="flex space-x-2">
                <Button 
                  onClick={() => handleExport('json')}
                  size="sm" 
                  variant="outline"
                  className="border-emerald-200 text-emerald-700"
                >
                  <Download className="h-3 w-3 mr-1" />
                  JSON
                </Button>
                <Button 
                  onClick={() => handleExport('csv')}
                  size="sm" 
                  variant="outline"
                  className="border-emerald-200 text-emerald-700"
                >
                  <Download className="h-3 w-3 mr-1" />
                  CSV
                </Button>
              </div>
            )}
          </CardHeader>
          
          <CardContent>
            {!result ? (
              <div className="text-center py-8 text-emerald-500">
                <Microscope className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>Analysis results will appear here</p>
              </div>
            ) : (
              <div className="space-y-6">
                {/* Header Info */}
                <div className="bg-emerald-50 p-4 rounded-lg">
                  <h3 className="font-semibold text-emerald-700">
                    {result.sequence_name || "Unnamed Sequence"}
                  </h3>
                  <p className="text-sm text-emerald-600">
                    Length: {result.results.sequence_length} residues | 
                    Confidence: {(result.results.confidence_score * 100).toFixed(1)}%
                  </p>
                </div>

                {/* Secondary Structure */}
                <div>
                  <h4 className="font-semibold text-emerald-700 mb-3 flex items-center">
                    <Atom className="h-4 w-4 mr-2" />
                    Secondary Structure
                  </h4>
                  <div className="space-y-3">
                    {Object.entries(result.results.secondary_structure).map(([type, value]) => (
                      <div key={type}>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="capitalize text-emerald-600">{type.replace('_', ' ')}</span>
                          <span className="text-emerald-700 font-medium">{value}%</span>
                        </div>
                        <Progress value={value} className="h-2" />
                      </div>
                    ))}
                  </div>
                </div>

                <Separator />

                {/* Domains */}
                <div>
                  <h4 className="font-semibold text-emerald-700 mb-3">Predicted Domains</h4>
                  <div className="flex flex-wrap gap-2">
                    {result.results.domains.map((domain, idx) => (
                      <Badge key={idx} variant="secondary" className="bg-emerald-100 text-emerald-700">
                        {domain}
                      </Badge>
                    ))}
                  </div>
                </div>

                {/* Motifs */}
                <div>
                  <h4 className="font-semibold text-emerald-700 mb-3">Sequence Motifs</h4>
                  <div className="flex flex-wrap gap-2">
                    {result.results.motifs.map((motif, idx) => (
                      <Badge key={idx} variant="outline" className="border-cyan-200 text-cyan-700">
                        {motif}
                      </Badge>
                    ))}
                  </div>
                </div>

                {/* Mutation Effects */}
                <div>
                  <h4 className="font-semibold text-emerald-700 mb-3">Mutation Impact Prediction</h4>
                  <div className="bg-gray-50 p-3 rounded-lg space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Stability Impact:</span>
                      <span className="font-medium">{result.results.mutation_effects.stability_impact}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Function Impact:</span>
                      <span className="font-medium">{result.results.mutation_effects.function_impact}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Pathogenicity Score:</span>
                      <span className="font-medium">{result.results.mutation_effects.pathogenicity_score}</span>
                    </div>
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

// History Page Component
const HistoryPage = () => {
  const [analyses, setAnalyses] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const response = await axios.get(`${API}/history`);
      setAnalyses(response.data);
    } catch (error) {
      toast.error("Failed to load analysis history");
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (analysisId, format) => {
    try {
      const response = await axios.get(`${API}/export/${analysisId}?format_type=${format}`);
      
      const blob = new Blob([format === 'csv' ? response.data.data : JSON.stringify(response.data.data, null, 2)], {
        type: format === 'csv' ? 'text/csv' : 'application/json'
      });
      
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = response.data.filename;
      a.click();
      window.URL.revokeObjectURL(url);
      
      toast.success(`Exported as ${format.toUpperCase()}`);
    } catch (error) {
      toast.error("Export failed");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loader2 className="h-8 w-8 animate-spin text-emerald-500" />
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="mb-6">
        <h2 className="text-3xl font-bold bg-gradient-to-r from-emerald-600 to-cyan-600 bg-clip-text text-transparent">
          Analysis History
        </h2>
        <p className="text-emerald-600 mt-2">
          View and export your previous protein sequence analyses
        </p>
      </div>

      {analyses.length === 0 ? (
        <Card className="text-center py-12">
          <CardContent>
            <History className="h-12 w-12 mx-auto mb-4 text-emerald-400" />
            <h3 className="text-lg font-semibold text-emerald-700 mb-2">No analyses yet</h3>
            <p className="text-emerald-600">Start by analyzing your first protein sequence!</p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          {analyses.map((analysis) => (
            <Card key={analysis.id} className="border-emerald-100 shadow-md hover:shadow-lg transition-shadow">
              <CardContent className="p-6">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <h3 className="font-semibold text-emerald-700 text-lg">
                      {analysis.sequence_name || "Unnamed Sequence"}
                    </h3>
                    <p className="text-emerald-600 text-sm mb-2">
                      {new Date(analysis.created_at).toLocaleDateString()} • 
                      {analysis.results.sequence_length} residues
                    </p>
                    
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
                      <div className="bg-emerald-50 p-3 rounded-lg">
                        <div className="text-xs text-emerald-600 uppercase tracking-wide">Structure</div>
                        <div className="text-sm font-medium text-emerald-700">
                          α: {analysis.results.secondary_structure.alpha_helix}% |
                          β: {analysis.results.secondary_structure.beta_sheet}% |
                          coil: {analysis.results.secondary_structure.coil}%
                        </div>
                      </div>
                      
                      <div className="bg-cyan-50 p-3 rounded-lg">
                        <div className="text-xs text-cyan-600 uppercase tracking-wide">Domains</div>
                        <div className="text-sm font-medium text-cyan-700">
                          {analysis.results.domains.slice(0, 2).join(", ")}
                          {analysis.results.domains.length > 2 && "..."}
                        </div>
                      </div>
                      
                      <div className="bg-blue-50 p-3 rounded-lg">
                        <div className="text-xs text-blue-600 uppercase tracking-wide">Confidence</div>
                        <div className="text-sm font-medium text-blue-700">
                          {(analysis.results.confidence_score * 100).toFixed(1)}%
                        </div>
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex space-x-2 ml-4">
                    <Button 
                      onClick={() => handleExport(analysis.id, 'json')}
                      size="sm" 
                      variant="outline"
                      className="border-emerald-200 text-emerald-700"
                    >
                      <Download className="h-3 w-3 mr-1" />
                      JSON
                    </Button>
                    <Button 
                      onClick={() => handleExport(analysis.id, 'csv')}
                      size="sm" 
                      variant="outline"
                      className="border-emerald-200 text-emerald-700"
                    >
                      <Download className="h-3 w-3 mr-1" />
                      CSV
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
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
                <Tabs defaultValue="analyze" className="max-w-6xl mx-auto px-6">
                  <div className="flex justify-center mb-8">
                    <TabsList className="grid w-full max-w-md grid-cols-2 bg-emerald-50 border-emerald-200">
                      <TabsTrigger 
                        value="analyze" 
                        className="data-[state=active]:bg-white data-[state=active]:text-emerald-700"
                      >
                        <FlaskConical className="h-4 w-4 mr-2" />
                        Analyze
                      </TabsTrigger>
                      <TabsTrigger 
                        value="history"
                        className="data-[state=active]:bg-white data-[state=active]:text-emerald-700"
                      >
                        <History className="h-4 w-4 mr-2" />
                        History
                      </TabsTrigger>
                    </TabsList>
                  </div>
                  
                  <TabsContent value="analyze">
                    <AnalysisPage />
                  </TabsContent>
                  
                  <TabsContent value="history">
                    <HistoryPage />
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
import requests
import sys
import json
from datetime import datetime
import time

class ProteinAITester:
    def __init__(self, base_url="https://seqanalyzer-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.structure_analysis_id = None
        self.ppi_analysis_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if not endpoint.startswith('http') else endpoint
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=30)

            print(f"   Status Code: {response.status_code}")
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                    return False, error_data
                except:
                    print(f"   Error: {response.text}")
                    return False, response.text

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, str(e)

    def test_health_check(self):
        """Test API health endpoint"""
        return self.run_test("Health Check", "GET", "health", 200)

    def test_root_endpoint(self):
        """Test API root endpoint"""
        return self.run_test("Root Endpoint", "GET", "", 200)

    def test_register_user(self):
        """Test user registration"""
        timestamp = int(time.time())
        test_email = f"test_{timestamp}@example.com"
        test_password = "testpass123"
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data={"email": test_email, "password": test_password}
        )
        
        if success and isinstance(response, dict):
            self.token = response.get('access_token')
            if 'user' in response:
                self.user_id = response['user'].get('id')
            print(f"   Token received: {self.token[:20]}..." if self.token else "   No token received")
            return True, {"email": test_email, "password": test_password}
        
        return False, {}

    def test_login_user(self, credentials):
        """Test user login"""
        if not credentials:
            return False, {}
            
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data=credentials
        )
        
        if success and isinstance(response, dict):
            self.token = response.get('access_token')
            if 'user' in response:
                self.user_id = response['user'].get('id')
            print(f"   Login token: {self.token[:20]}..." if self.token else "   No token received")
            return True, response
        
        return False, {}

    def test_structure_analysis_fasta(self):
        """Test protein structure analysis with FASTA format"""
        # Human Insulin sequence from the request
        fasta_sequence = """>Human_Insulin
MALWMRLLPLLALLALWGPDPAAAFVNQHLCGSHLVEALYLVCGERGFFYTPKTRREAEDLQVGQVELGGGPGAGSLQPLALEGSLQKRGIVEQCCTSICSLYQLENYCN"""
        
        success, response = self.run_test(
            "Structure Analysis (FASTA)",
            "POST",
            "analyze-structure",
            200,
            data={
                "sequence": fasta_sequence,
                "sequence_name": "Human Insulin"
            }
        )
        
        if success and isinstance(response, dict):
            self.structure_analysis_id = response.get('analysis_id')
            print(f"   Analysis ID: {self.structure_analysis_id}")
            
            # Validate response structure for new bioinformatics API
            required_fields = ['sequence_name', 'sequence_length', 'secondary_structure', 
                             'amino_acid_composition', 'molecular_weight', 'isoelectric_point', 
                             'instability_index', 'analysis_id', 'created_at']
            missing_fields = [field for field in required_fields if field not in response]
            if missing_fields:
                print(f"   ⚠️  Missing fields: {missing_fields}")
                return False, response
            
            # Validate secondary structure
            if 'secondary_structure' in response:
                ss = response['secondary_structure']
                required_ss_fields = ['alpha_helix', 'beta_sheet', 'coil']
                missing_ss_fields = [field for field in required_ss_fields if field not in ss]
                if missing_ss_fields:
                    print(f"   ⚠️  Missing secondary structure fields: {missing_ss_fields}")
                else:
                    print(f"   ✅ Secondary structure complete")
                    print(f"   Alpha helix: {ss.get('alpha_helix')}%")
                    print(f"   Beta sheet: {ss.get('beta_sheet')}%")
                    print(f"   Coil: {ss.get('coil')}%")
            
            # Validate biochemical properties
            print(f"   Sequence length: {response.get('sequence_length')}")
            print(f"   Molecular weight: {response.get('molecular_weight')} Da")
            print(f"   Isoelectric point: {response.get('isoelectric_point')}")
            print(f"   Instability index: {response.get('instability_index')}")
            
            return True, response
        
        return False, {}

    def test_structure_analysis_plain(self):
        """Test protein structure analysis with plain text"""
        plain_sequence = "ACDEFGHIKLMNPQRSTVWYACDEFGHIKLMNPQRSTVWYACDEFGHIKLMNPQRSTVWY"
        
        success, response = self.run_test(
            "Structure Analysis (Plain)",
            "POST",
            "analyze-structure",
            200,
            data={
                "sequence": plain_sequence,
                "sequence_name": "Test Plain Protein"
            }
        )
        
        return success, response

    def test_ppi_prediction(self):
        """Test protein-protein interaction prediction"""
        # p53 and MDM2 sequences from the request
        p53_sequence = "MEEPQSDPSVEPPLSQETFSDLWKLLPENNVLSPLPSQAMDDLMLSPDDIEQWFTEDPGPDEAPRMPEAAPPVAPAPAAPTPAAPAPAPSWPLSSSVPSQKTYQGSYGFRLGFLHSGTAKSVTCTYSPALNKMFCQLAKTCPVQLWVDSTPPPGTRVRAMAIYKQSQHMTEVVRRCPHHERCSDSDGLAPPQHLIRVEGNLRVEYLDDRNTFRHSVVVPYEPPEVGSDCTTIHYNYMCNSSCMGGMNRRPILTIITLEDSSGNLLGRNSFEVRVCACPGRDRRTEEENLRKKGEPHHELPPGSTKRALPNNTSSSPQPKKKPLDGEYFTLQIRGRERFEMFRELNEALELKDAQAGKEPGGSRAHSSHLKSKKGQSTSRHKKLMFKTEGPDSD"
        mdm2_sequence = "MCNTNMSVPTDGAVTTSQIPASEQETLVRPKPLLLKLLKSVGAQKDTYTMKEVLFYLGQYIMTKRLYDEKQQHIVYCSNDLLGDLFGVPSFSVKEHRKIYTMIYRNLVVVNQQESSDSGTSVSEN"
        
        success, response = self.run_test(
            "PPI Prediction (p53-MDM2)",
            "POST",
            "predict-ppi",
            200,
            data={
                "sequence1": p53_sequence,
                "sequence2": mdm2_sequence,
                "sequence1_name": "p53",
                "sequence2_name": "MDM2"
            }
        )
        
        if success and isinstance(response, dict):
            self.ppi_analysis_id = response.get('analysis_id')
            print(f"   Analysis ID: {self.ppi_analysis_id}")
            
            # Validate response structure for PPI prediction
            required_fields = ['sequence1_name', 'sequence2_name', 'sequence1_length', 
                             'sequence2_length', 'interaction', 'confidence', 
                             'candidate_drugs', 'interaction_details', 'analysis_id', 'created_at']
            missing_fields = [field for field in required_fields if field not in response]
            if missing_fields:
                print(f"   ⚠️  Missing fields: {missing_fields}")
                return False, response
            
            # Validate interaction prediction
            print(f"   Interaction predicted: {response.get('interaction')}")
            print(f"   Confidence: {response.get('confidence')}")
            print(f"   Sequence 1 ({response.get('sequence1_name')}): {response.get('sequence1_length')} residues")
            print(f"   Sequence 2 ({response.get('sequence2_name')}): {response.get('sequence2_length')} residues")
            
            # Validate interaction details
            if 'interaction_details' in response:
                details = response['interaction_details']
                print(f"   Interaction features: {list(details.keys())}")
            
            # Validate candidate drugs
            if 'candidate_drugs' in response:
                drugs = response['candidate_drugs']
                print(f"   Candidate drugs found: {len(drugs)}")
                if drugs:
                    print(f"   Top drug: {drugs[0].get('name')} (score: {drugs[0].get('score')})")
                    # Check drug types
                    inhibitors = [d for d in drugs if d.get('type') == 'inhibitor']
                    stabilizers = [d for d in drugs if d.get('type') == 'stabilizer']
                    print(f"   Inhibitors: {len(inhibitors)}, Stabilizers: {len(stabilizers)}")
            
            return True, response
        
        return False, {}

    def test_analyze_edge_cases(self):
        """Test protein analysis edge cases"""
        print("\n📋 Testing Edge Cases:")
        
        # Test short sequence (should fail)
        short_success, _ = self.run_test(
            "Short Sequence (should fail)",
            "POST",
            "analyze-structure",
            400,
            data={"sequence": "ACDEFG"}  # Only 6 amino acids
        )
        
        # Test very long sequence (should fail)
        long_sequence = "A" * 6000  # 6000 amino acids
        long_success, _ = self.run_test(
            "Long Sequence (should fail)",
            "POST",
            "analyze-structure",
            400,
            data={"sequence": long_sequence}
        )
        
        # Test invalid amino acids (should fail)
        invalid_success, _ = self.run_test(
            "Invalid Amino Acids (should fail)",
            "POST",
            "analyze-structure",
            400,
            data={"sequence": "ACDEFGHIKLMNPQRSTVWYXZB"}  # Contains X, Z, B
        )
        
        # Test PPI with missing sequence
        ppi_missing_success, _ = self.run_test(
            "PPI Missing Sequence (should fail)",
            "POST",
            "predict-ppi",
            422,  # Validation error
            data={"sequence1": "ACDEFGHIKLMNPQRSTVWY"}  # Missing sequence2
        )
        
        return short_success and long_success and invalid_success and ppi_missing_success

    def test_get_history(self):
        """Test getting analysis history"""
        success, response = self.run_test(
            "Get Analysis History",
            "GET",
            "history",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} analyses in history")
            
            # Test filtering by analysis type
            structure_success, structure_response = self.run_test(
                "Get Structure Analysis History",
                "GET",
                "history?analysis_type=structure",
                200
            )
            
            ppi_success, ppi_response = self.run_test(
                "Get PPI Analysis History", 
                "GET",
                "history?analysis_type=ppi",
                200
            )
            
            if structure_success and isinstance(structure_response, list):
                print(f"   Structure analyses: {len(structure_response)}")
            
            if ppi_success and isinstance(ppi_response, list):
                print(f"   PPI analyses: {len(ppi_response)}")
            
            return True, response
        
        return False, {}

    def test_get_specific_analysis(self):
        """Test getting specific analysis by ID"""
        if not self.analysis_id:
            print("   ⚠️  No analysis ID available, skipping test")
            return False, {}
            
        success, response = self.run_test(
            "Get Specific Analysis",
            "GET",
            f"analysis/{self.analysis_id}",
            200
        )
        
        return success, response

    def test_export_json(self):
        """Test JSON export"""
        analysis_id = self.structure_analysis_id or self.ppi_analysis_id
        if not analysis_id:
            print("   ⚠️  No analysis ID available, skipping test")
            return False, {}
            
        success, response = self.run_test(
            "Export Analysis (JSON)",
            "GET",
            f"export/{analysis_id}?format_type=json",
            200
        )
        
        if success and isinstance(response, dict):
            if 'data' in response and 'filename' in response:
                print(f"   ✅ Export structure valid")
                print(f"   Filename: {response.get('filename')}")
                return True, response
        
        return False, {}

    def test_export_csv(self):
        """Test CSV export"""
        analysis_id = self.structure_analysis_id or self.ppi_analysis_id
        if not analysis_id:
            print("   ⚠️  No analysis ID available, skipping test")
            return False, {}
            
        success, response = self.run_test(
            "Export Analysis (CSV)",
            "GET",
            f"export/{analysis_id}?format_type=csv",
            200
        )
        
        if success and isinstance(response, dict):
            if 'data' in response and 'filename' in response:
                print(f"   ✅ CSV export structure valid")
                csv_data = response.get('data', '')
                if 'Analysis ID' in csv_data and 'Sequence Length' in csv_data:
                    print(f"   ✅ CSV headers present")
                    return True, response
        
        return False, {}

    def test_unauthorized_access(self):
        """Test unauthorized access (without token)"""
        print("\n🔒 Testing Unauthorized Access:")
        
        # Temporarily remove token
        original_token = self.token
        self.token = None
        
        # Test protected endpoints
        structure_success, _ = self.run_test(
            "Structure Analysis without auth (should fail)",
            "POST",
            "analyze-structure",
            401,
            data={"sequence": "ACDEFGHIKLMNPQRSTVWY"}
        )
        
        ppi_success, _ = self.run_test(
            "PPI Prediction without auth (should fail)",
            "POST",
            "predict-ppi",
            401,
            data={"sequence1": "ACDEFGHIKLMNPQRSTVWY", "sequence2": "ACDEFGHIKLMNPQRSTVWY"}
        )
        
        history_success, _ = self.run_test(
            "History without auth (should fail)",
            "GET",
            "history",
            401
        )
        
        # Restore token
        self.token = original_token
        
        return structure_success and ppi_success and history_success

def main():
    print("🧬 Starting Protein-AI Bioinformatics Backend API Tests")
    print("=" * 60)
    
    tester = ProteinAITester()
    
    # Test sequence
    tests = [
        ("Health Check", tester.test_health_check),
        ("Root Endpoint", tester.test_root_endpoint),
        ("User Registration", tester.test_register_user),
        ("Structure Analysis (FASTA)", tester.test_structure_analysis_fasta),
        ("Structure Analysis (Plain)", tester.test_structure_analysis_plain),
        ("PPI Prediction", tester.test_ppi_prediction),
        ("Edge Cases", tester.test_analyze_edge_cases),
        ("Analysis History", tester.test_get_history),
        ("JSON Export", tester.test_export_json),
        ("CSV Export", tester.test_export_csv),
        ("Unauthorized Access", tester.test_unauthorized_access),
    ]
    
    # Store credentials for login test
    credentials = None
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        
        try:
            if test_name == "User Registration":
                success, result = test_func()
                if success:
                    credentials = result
            elif test_name == "User Login" and credentials:
                success, result = tester.test_login_user(credentials)
            else:
                success, result = test_func()
                
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
            success = False
    
    # Test login separately if we have credentials
    if credentials:
        print(f"\n{'='*20} User Login {'='*20}")
        try:
            success, result = tester.test_login_user(credentials)
        except Exception as e:
            print(f"❌ Login test failed with exception: {str(e)}")
    
    # Print final results
    print(f"\n{'='*50}")
    print(f"📊 FINAL RESULTS")
    print(f"{'='*50}")
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed / tester.tests_run * 100):.1f}%" if tester.tests_run > 0 else "0%")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
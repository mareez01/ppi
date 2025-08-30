#!/usr/bin/env python3
"""
Focused test for export functionality bug fix.
Tests both JSON and CSV export endpoints after the MongoDB ObjectId serialization fix.
"""

import requests
import sys
import json
import time

class ExportFunctionalityTester:
    def __init__(self, base_url="https://seqanalyzer-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.analysis_id = None
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)

            print(f"   Status Code: {response.status_code}")
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return True, response.json()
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

    def setup_test_user(self):
        """Register and login a test user"""
        print("🔧 Setting up test user...")
        
        # Use the specific test credentials from the request
        test_email = "test2@example.com"
        test_password = "testpass123"
        
        # Try to register (might fail if user exists, that's ok)
        print("   Attempting registration...")
        reg_success, reg_response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data={"email": test_email, "password": test_password}
        )
        
        if reg_success:
            self.token = reg_response.get('access_token')
            print(f"   ✅ Registration successful, token received")
            return True
        else:
            # Registration failed, try login instead
            print("   Registration failed (user might exist), trying login...")
            login_success, login_response = self.run_test(
                "User Login",
                "POST", 
                "auth/login",
                200,
                data={"email": test_email, "password": test_password}
            )
            
            if login_success:
                self.token = login_response.get('access_token')
                print(f"   ✅ Login successful, token received")
                return True
            else:
                print(f"   ❌ Both registration and login failed")
                return False

    def create_test_analysis(self):
        """Create a protein analysis for testing exports"""
        print("🧬 Creating test protein analysis...")
        
        # Use the specific sequence from the request
        test_sequence = "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG"
        
        success, response = self.run_test(
            "Protein Analysis Creation",
            "POST",
            "analyze",
            200,
            data={
                "sequence": test_sequence,
                "sequence_name": "Export Test Protein"
            }
        )
        
        if success and isinstance(response, dict):
            self.analysis_id = response.get('id')
            print(f"   ✅ Analysis created with ID: {self.analysis_id}")
            
            # Validate the analysis structure
            required_fields = ['id', 'user_id', 'sequence', 'results', 'created_at']
            missing_fields = [field for field in required_fields if field not in response]
            if missing_fields:
                print(f"   ⚠️  Missing fields in analysis: {missing_fields}")
            else:
                print(f"   ✅ Analysis structure is valid")
            
            return True, response
        else:
            print(f"   ❌ Failed to create analysis")
            return False, {}

    def test_json_export(self):
        """Test JSON export functionality"""
        if not self.analysis_id:
            print("   ❌ No analysis ID available for JSON export test")
            return False, {}
            
        print("📄 Testing JSON Export...")
        
        success, response = self.run_test(
            "JSON Export",
            "GET",
            f"export/{self.analysis_id}?format_type=json",
            200
        )
        
        if success and isinstance(response, dict):
            # Validate JSON export structure
            if 'data' in response and 'filename' in response:
                print(f"   ✅ JSON export structure is valid")
                print(f"   Filename: {response.get('filename')}")
                
                # Validate the data structure
                data = response.get('data')
                if isinstance(data, dict):
                    print(f"   ✅ Export data is a valid dictionary")
                    
                    # Check for MongoDB ObjectId field (should be removed)
                    if '_id' in data:
                        print(f"   ❌ MongoDB _id field still present in export data!")
                        return False, response
                    else:
                        print(f"   ✅ MongoDB _id field properly removed")
                    
                    # Validate expected fields
                    expected_fields = ['id', 'user_id', 'sequence', 'results']
                    missing_fields = [field for field in expected_fields if field not in data]
                    if missing_fields:
                        print(f"   ⚠️  Missing expected fields: {missing_fields}")
                    else:
                        print(f"   ✅ All expected fields present in JSON export")
                    
                    return True, response
                else:
                    print(f"   ❌ Export data is not a dictionary: {type(data)}")
                    return False, response
            else:
                print(f"   ❌ Invalid JSON export structure - missing 'data' or 'filename'")
                return False, response
        else:
            print(f"   ❌ JSON export failed or returned invalid response")
            return False, response

    def test_csv_export(self):
        """Test CSV export functionality"""
        if not self.analysis_id:
            print("   ❌ No analysis ID available for CSV export test")
            return False, {}
            
        print("📊 Testing CSV Export...")
        
        success, response = self.run_test(
            "CSV Export",
            "GET",
            f"export/{self.analysis_id}?format_type=csv",
            200
        )
        
        if success and isinstance(response, dict):
            # Validate CSV export structure
            if 'data' in response and 'filename' in response:
                print(f"   ✅ CSV export structure is valid")
                print(f"   Filename: {response.get('filename')}")
                
                # Validate CSV data
                csv_data = response.get('data')
                if isinstance(csv_data, str):
                    print(f"   ✅ CSV data is a string")
                    
                    # Check for expected CSV headers
                    expected_headers = ['Analysis ID', 'Sequence Name', 'Sequence Length', 'Alpha Helix %', 'Beta Sheet %']
                    headers_present = all(header in csv_data for header in expected_headers)
                    
                    if headers_present:
                        print(f"   ✅ All expected CSV headers present")
                    else:
                        missing_headers = [header for header in expected_headers if header not in csv_data]
                        print(f"   ⚠️  Missing CSV headers: {missing_headers}")
                    
                    # Check if analysis ID is in the CSV data
                    if self.analysis_id in csv_data:
                        print(f"   ✅ Analysis ID found in CSV data")
                    else:
                        print(f"   ⚠️  Analysis ID not found in CSV data")
                    
                    return True, response
                else:
                    print(f"   ❌ CSV data is not a string: {type(csv_data)}")
                    return False, response
            else:
                print(f"   ❌ Invalid CSV export structure - missing 'data' or 'filename'")
                return False, response
        else:
            print(f"   ❌ CSV export failed or returned invalid response")
            return False, response

    def run_focused_export_test(self):
        """Run the focused export functionality test"""
        print("🎯 FOCUSED EXPORT FUNCTIONALITY TEST")
        print("=" * 60)
        print("Testing the fix for MongoDB ObjectId serialization issue")
        print("=" * 60)
        
        # Step 1: Setup test user
        if not self.setup_test_user():
            print("❌ Failed to setup test user, cannot continue")
            return False
        
        # Step 2: Create test analysis
        if not self.create_test_analysis()[0]:
            print("❌ Failed to create test analysis, cannot continue")
            return False
        
        # Step 3: Test JSON export
        json_success, json_response = self.test_json_export()
        
        # Step 4: Test CSV export  
        csv_success, csv_response = self.test_csv_export()
        
        # Print results
        print(f"\n{'='*60}")
        print(f"📊 EXPORT TEST RESULTS")
        print(f"{'='*60}")
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        
        print(f"\n🔍 SPECIFIC EXPORT RESULTS:")
        print(f"   JSON Export: {'✅ PASSED' if json_success else '❌ FAILED'}")
        print(f"   CSV Export: {'✅ PASSED' if csv_success else '❌ FAILED'}")
        
        if json_success and csv_success:
            print(f"\n🎉 EXPORT BUG FIX VERIFICATION: SUCCESS!")
            print(f"   Both JSON and CSV exports are working correctly")
            print(f"   MongoDB ObjectId serialization issue has been resolved")
            return True
        else:
            print(f"\n❌ EXPORT BUG FIX VERIFICATION: FAILED!")
            if not json_success:
                print(f"   JSON export is still failing")
            if not csv_success:
                print(f"   CSV export is still failing")
            return False

def main():
    """Main test execution"""
    tester = ExportFunctionalityTester()
    
    success = tester.run_focused_export_test()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
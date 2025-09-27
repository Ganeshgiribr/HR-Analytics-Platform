import requests
import sys
import json
from datetime import datetime

class HRAnalyticsAPITester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, timeout=30):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if not endpoint.startswith('http') else endpoint
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(str(response_data)) < 500:
                        print(f"   Response preview: {json.dumps(response_data, indent=2)[:200]}...")
                except:
                    print(f"   Response length: {len(response.text)} characters")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                self.failed_tests.append({
                    'name': name,
                    'expected': expected_status,
                    'actual': response.status_code,
                    'response': response.text[:200]
                })

            return success, response.json() if success and response.text else {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timed out after {timeout} seconds")
            self.failed_tests.append({'name': name, 'error': 'Timeout'})
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({'name': name, 'error': str(e)})
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_analytics_endpoint(self):
        """Test analytics endpoint"""
        return self.run_test("Analytics Endpoint", "GET", "analytics", 200)

    def test_employees_endpoint(self):
        """Test employees endpoint"""
        return self.run_test("Employees Endpoint", "GET", "employees?limit=10", 200)

    def test_prediction_endpoint(self):
        """Test prediction endpoint with sample data"""
        sample_data = {
            "age": 30,
            "business_travel": "Travel_Rarely",
            "daily_rate": 500,
            "department": "Sales",
            "distance_from_home": 10,
            "education": 3,
            "education_field": "Life Sciences",
            "environment_satisfaction": 3,
            "gender": "Male",
            "hourly_rate": 50,
            "job_involvement": 3,
            "job_level": 2,
            "job_role": "Sales Executive",
            "job_satisfaction": 2,
            "marital_status": "Single",
            "monthly_income": 8000,
            "monthly_rate": 15000,
            "num_companies_worked": 2,
            "over_time": "Yes",
            "percent_salary_hike": 15,
            "performance_rating": 3,
            "relationship_satisfaction": 3,
            "stock_option_level": 1,
            "total_working_years": 5,
            "training_times_last_year": 2,
            "work_life_balance": 3,
            "years_at_company": 3,
            "years_in_current_role": 2,
            "years_since_last_promotion": 1,
            "years_with_curr_manager": 2
        }
        return self.run_test("Prediction Endpoint", "POST", "predict", 200, sample_data)

    def test_ai_insights_endpoint(self):
        """Test AI insights endpoint (may take longer)"""
        return self.run_test("AI Insights Endpoint", "POST", "ai-insights", 200, timeout=60)

    def test_export_endpoint(self):
        """Test export endpoint"""
        return self.run_test("Export Employees Endpoint", "GET", "export/employees", 200)

    def validate_analytics_response(self, response_data):
        """Validate analytics response structure"""
        required_fields = ['total_employees', 'attrition_rate', 'department_stats', 
                          'age_group_stats', 'salary_band_stats', 'risk_distribution']
        
        print("\n🔍 Validating Analytics Response Structure...")
        for field in required_fields:
            if field in response_data:
                print(f"✅ Found required field: {field}")
            else:
                print(f"❌ Missing required field: {field}")
                return False
        
        # Check if we have reasonable data
        if response_data.get('total_employees', 0) > 0:
            print(f"✅ Total employees: {response_data['total_employees']}")
        else:
            print("❌ No employees found in database")
            return False
            
        return True

    def validate_prediction_response(self, response_data):
        """Validate prediction response structure"""
        required_fields = ['prediction', 'probability', 'risk_level']
        
        print("\n🔍 Validating Prediction Response Structure...")
        for field in required_fields:
            if field in response_data:
                print(f"✅ Found required field: {field}")
            else:
                print(f"❌ Missing required field: {field}")
                return False
        
        # Validate prediction values
        if response_data.get('prediction') in ['Yes', 'No']:
            print(f"✅ Valid prediction: {response_data['prediction']}")
        else:
            print(f"❌ Invalid prediction value: {response_data.get('prediction')}")
            return False
            
        if 0 <= response_data.get('probability', -1) <= 1:
            print(f"✅ Valid probability: {response_data['probability']}")
        else:
            print(f"❌ Invalid probability: {response_data.get('probability')}")
            return False
            
        if response_data.get('risk_level') in ['Low', 'Medium', 'High']:
            print(f"✅ Valid risk level: {response_data['risk_level']}")
        else:
            print(f"❌ Invalid risk level: {response_data.get('risk_level')}")
            return False
            
        return True

def main():
    print("🚀 Starting HR Analytics API Testing...")
    print("=" * 60)
    
    tester = HRAnalyticsAPITester()
    
    # Test basic endpoints
    print("\n📋 BASIC API TESTS")
    print("-" * 30)
    
    # Test root endpoint
    success, _ = tester.test_root_endpoint()
    
    # Test analytics endpoint
    success, analytics_data = tester.test_analytics_endpoint()
    if success and analytics_data:
        tester.validate_analytics_response(analytics_data)
    
    # Test employees endpoint
    success, employees_data = tester.test_employees_endpoint()
    if success and employees_data:
        print(f"✅ Retrieved {len(employees_data)} employees")
    
    # Test prediction endpoint
    print("\n🤖 ML PREDICTION TESTS")
    print("-" * 30)
    success, prediction_data = tester.test_prediction_endpoint()
    if success and prediction_data:
        tester.validate_prediction_response(prediction_data)
    
    # Test AI insights endpoint
    print("\n🧠 AI INSIGHTS TESTS")
    print("-" * 30)
    success, ai_data = tester.test_ai_insights_endpoint()
    if success and ai_data:
        if 'insights' in ai_data:
            print(f"✅ AI insights generated successfully")
            print(f"   Insights preview: {str(ai_data['insights'])[:100]}...")
        else:
            print("❌ AI insights response missing 'insights' field")
    
    # Test export endpoint
    print("\n📊 DATA EXPORT TESTS")
    print("-" * 30)
    success, export_data = tester.test_export_endpoint()
    if success and export_data:
        if 'csv_data' in export_data:
            csv_lines = export_data['csv_data'].split('\n')
            print(f"✅ CSV export successful - {len(csv_lines)} lines")
        else:
            print("❌ Export response missing 'csv_data' field")
    
    # Print final results
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)
    print(f"Tests run: {tester.tests_run}")
    print(f"Tests passed: {tester.tests_passed}")
    print(f"Tests failed: {len(tester.failed_tests)}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.failed_tests:
        print("\n❌ FAILED TESTS:")
        for i, test in enumerate(tester.failed_tests, 1):
            print(f"{i}. {test['name']}")
            if 'expected' in test:
                print(f"   Expected: {test['expected']}, Got: {test['actual']}")
            if 'error' in test:
                print(f"   Error: {test['error']}")
            if 'response' in test:
                print(f"   Response: {test['response']}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())
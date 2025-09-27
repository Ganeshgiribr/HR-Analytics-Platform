import requests
import json

def quick_test():
    base_url = "http://localhost:8000/api"
    
    print("🚀 Quick Backend API Test")
    print("=" * 40)
    
    # Test 1: Root endpoint
    try:
        response = requests.get(f"{base_url}/", timeout=10)
        print(f"✅ Root endpoint: {response.status_code}")
    except Exception as e:
        print(f"❌ Root endpoint failed: {e}")
    
    # Test 2: Analytics endpoint
    try:
        response = requests.get(f"{base_url}/analytics", timeout=15)
        print(f"✅ Analytics endpoint: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Total employees: {data.get('total_employees', 'N/A')}")
            print(f"   Attrition rate: {data.get('attrition_rate', 'N/A'):.1f}%")
    except Exception as e:
        print(f"❌ Analytics endpoint failed: {e}")
    
    # Test 3: Employees endpoint
    try:
        response = requests.get(f"{base_url}/employees?limit=5", timeout=10)
        print(f"✅ Employees endpoint: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Retrieved {len(data)} employees")
    except Exception as e:
        print(f"❌ Employees endpoint failed: {e}")
    
    # Test 4: Prediction endpoint (with corrected data)
    try:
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
        
        response = requests.post(f"{base_url}/predict", json=sample_data, timeout=15)
        print(f"✅ Prediction endpoint: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Prediction: {data.get('prediction', 'N/A')}")
            print(f"   Risk level: {data.get('risk_level', 'N/A')}")
        else:
            print(f"   Error: {response.text[:100]}")
    except Exception as e:
        print(f"❌ Prediction endpoint failed: {e}")
    
    # Test 5: Export endpoint
    try:
        response = requests.get(f"{base_url}/export/employees", timeout=10)
        print(f"✅ Export endpoint: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            if 'csv_data' in data:
                lines = data['csv_data'].split('\n')
                print(f"   CSV has {len(lines)} lines")
    except Exception as e:
        print(f"❌ Export endpoint failed: {e}")

if __name__ == "__main__":
    quick_test()
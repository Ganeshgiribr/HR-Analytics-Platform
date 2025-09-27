import json
import logging
import os
import uuid
from datetime import datetime
from pathlib import Path
from random import choice, randint
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from fastapi import APIRouter, FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from starlette.middleware.cors import CORSMiddleware

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# In-memory storage to replace MongoDB
EMPLOYEES: List[Dict[str, Any]] = []
PREDICTIONS: List[Dict[str, Any]] = []
model_performance: Dict[str, Any] = {}
current_model: Optional[object] = None
label_encoders: Dict[str, LabelEncoder] = {}

# Create the main app without a prefix
app = FastAPI(title="HR Analytics API", description="Employee Attrition & Retention Analytics")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Global variables for models
model_performance = {}
current_model = None
label_encoders = {}

# Data Models
class Employee(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    age: int
    attrition: str  # Yes/No
    business_travel: str
    daily_rate: int
    department: str
    distance_from_home: int
    education: int
    education_field: str
    employee_number: int
    environment_satisfaction: int
    gender: str
    hourly_rate: int
    job_involvement: int
    job_level: int
    job_role: str
    job_satisfaction: int
    marital_status: str
    monthly_income: int
    monthly_rate: int
    num_companies_worked: int
    over_time: str
    percent_salary_hike: int
    performance_rating: int
    relationship_satisfaction: int
    stock_option_level: int
    total_working_years: int
    training_times_last_year: int
    work_life_balance: int
    years_at_company: int
    years_in_current_role: int
    years_since_last_promotion: int
    years_with_curr_manager: int

class EmployeeCreate(BaseModel):
    age: int
    business_travel: str
    daily_rate: int
    department: str
    distance_from_home: int
    education: int
    education_field: str
    employee_number: int
    environment_satisfaction: int
    gender: str
    hourly_rate: int
    job_involvement: int
    job_level: int
    job_role: str
    job_satisfaction: int
    marital_status: str
    monthly_income: int
    monthly_rate: int
    num_companies_worked: int
    over_time: str
    percent_salary_hike: int
    performance_rating: int
    relationship_satisfaction: int
    stock_option_level: int
    total_working_years: int
    training_times_last_year: int
    work_life_balance: int
    years_at_company: int
    years_in_current_role: int
    years_since_last_promotion: int
    years_with_curr_manager: int
    attrition: str = "No"

class AttritionPrediction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    employee_id: str
    prediction: str  # Yes/No
    probability: float
    risk_level: str  # Low/Medium/High
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PredictionRequest(BaseModel):
    age: int
    business_travel: str
    daily_rate: int
    department: str
    distance_from_home: int
    education: int
    education_field: str
    environment_satisfaction: int
    gender: str
    hourly_rate: int
    job_involvement: int
    job_level: int
    job_role: str
    job_satisfaction: int
    marital_status: str
    monthly_income: int
    monthly_rate: int
    num_companies_worked: int
    over_time: str
    percent_salary_hike: int
    performance_rating: int
    relationship_satisfaction: int
    stock_option_level: int
    total_working_years: int
    training_times_last_year: int
    work_life_balance: int
    years_at_company: int
    years_in_current_role: int
    years_since_last_promotion: int
    years_with_curr_manager: int

class Analytics(BaseModel):
    total_employees: int
    attrition_rate: float
    department_stats: Dict[str, Any]
    age_group_stats: Dict[str, Any]
    salary_band_stats: Dict[str, Any]
    risk_distribution: Dict[str, int]

# Initialize sample data
async def initialize_sample_data():
    """Populate in-memory employees list with sample HR data."""
    if EMPLOYEES:
        return  # Data already initialized

    np.random.seed(42)
    n_samples = 250

    departments = ['Sales', 'Research & Development', 'Human Resources']
    job_roles = {
        'Sales': ['Sales Executive', 'Sales Representative', 'Manager'],
        'Research & Development': ['Laboratory Technician', 'Research Scientist', 'Manufacturing Director'],
        'Human Resources': ['Human Resources', 'Manager']
    }

    for i in range(n_samples):
        age = randint(20, 64)
        years_at_company = min(randint(0, 20), max(0, age - 20))
        years_in_current_role = min(randint(0, years_at_company), years_at_company)
        total_working_years = max(years_at_company, randint(1, max(1, age - 20)))

        attrition_prob = 0.1
        attrition_prob += 0.1 if age < 25 else 0
        attrition_prob += 0.15 if years_at_company < 2 else 0
        attrition_prob += 0.2 if choice(['Yes', 'No']) == 'Yes' else 0

        department = choice(departments)
        job_role = choice(job_roles[department])

        employee = {
            "id": str(uuid.uuid4()),
            "employee_number": i + 1,
            "age": age,
            "attrition": "Yes" if np.random.random() < attrition_prob else "No",
            "business_travel": choice(['Travel_Rarely', 'Travel_Frequently', 'Non-Travel']),
            "daily_rate": randint(100, 1500),
            "department": department,
            "distance_from_home": randint(1, 30),
            "education": randint(1, 5),
            "education_field": choice(['Life Sciences', 'Medical', 'Marketing', 'Technical Degree', 'Human Resources', 'Other']),
            "environment_satisfaction": randint(1, 4),
            "gender": choice(['Male', 'Female']),
            "hourly_rate": randint(30, 100),
            "job_involvement": randint(1, 4),
            "job_level": randint(1, 5),
            "job_role": job_role,
            "job_satisfaction": randint(1, 4),
            "marital_status": choice(['Single', 'Married', 'Divorced']),
            "monthly_income": randint(1000, 20000),
            "monthly_rate": randint(2000, 27000),
            "num_companies_worked": randint(0, 9),
            "over_time": choice(['Yes', 'No']),
            "percent_salary_hike": randint(10, 25),
            "performance_rating": randint(3, 4),
            "relationship_satisfaction": randint(1, 4),
            "stock_option_level": randint(0, 3),
            "total_working_years": total_working_years,
            "training_times_last_year": randint(0, 6),
            "work_life_balance": randint(1, 4),
            "years_at_company": years_at_company,
            "years_in_current_role": years_in_current_role,
            "years_since_last_promotion": randint(0, 10),
            "years_with_curr_manager": randint(0, years_at_company if years_at_company else 1)
        }
        EMPLOYEES.append(employee)

    logging.info("Initialized %s sample employees", len(EMPLOYEES))

# ML Model functions
def prepare_data_for_training():
    """Prepare data for ML training"""
    # This would normally load from database, for now use sample data
    df = pd.read_json(json.dumps([{
        "age": 25, "business_travel": "Travel_Rarely", "department": "Sales",
        "distance_from_home": 5, "education": 3, "education_field": "Life Sciences",
        "environment_satisfaction": 3, "gender": "Male", "job_involvement": 3,
        "job_level": 2, "job_role": "Sales Executive", "job_satisfaction": 3,
        "marital_status": "Single", "monthly_income": 5000, "num_companies_worked": 1,
        "over_time": "Yes", "percent_salary_hike": 15, "performance_rating": 3,
        "relationship_satisfaction": 3, "stock_option_level": 1, "total_working_years": 5,
        "training_times_last_year": 2, "work_life_balance": 3, "years_at_company": 2,
        "years_in_current_role": 1, "years_since_last_promotion": 1,
        "years_with_curr_manager": 1, "attrition": "Yes"
    }]))
    return df

async def train_models():
    """Train and compare ML models using in-memory data."""
    global current_model, model_performance, label_encoders

    if not EMPLOYEES:
        await initialize_sample_data()

    df = pd.DataFrame(EMPLOYEES)

    categorical_columns = ['business_travel', 'department', 'education_field', 'gender',
                           'job_role', 'marital_status', 'over_time']

    label_encoders = {}
    for col in categorical_columns:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col])
        label_encoders[col] = le

    exclude_columns = ['attrition', 'id', 'employee_number']
    feature_columns = [col for col in df.columns if col not in exclude_columns]
    X = df[feature_columns]
    y = df['attrition'].map({'Yes': 1, 'No': 0})

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    lr_model = LogisticRegression(max_iter=1000, random_state=42)
    lr_model.fit(X_train, y_train)
    lr_accuracy = accuracy_score(y_test, lr_model.predict(X_test))

    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_model.fit(X_train, y_train)
    rf_accuracy = accuracy_score(y_test, rf_model.predict(X_test))

    if rf_accuracy >= lr_accuracy:
        current_model = rf_model
        model_type = "RandomForest"
        accuracy = rf_accuracy
    else:
        current_model = lr_model
        model_type = "LogisticRegression"
        accuracy = lr_accuracy

    model_performance = {
        "model_type": model_type,
        "accuracy": float(accuracy),
        "feature_columns": feature_columns,
    }

    logging.info("Model trained: %s (accuracy=%.4f)", model_type, accuracy)

# API Routes
@api_router.get("/")
async def root():
    return {"message": "HR Analytics API", "status": "running"}

@api_router.post("/employees", response_model=Employee)
async def create_employee(employee: EmployeeCreate):
    employee_obj = Employee(**employee.dict())
    EMPLOYEES.append(employee_obj.dict())
    return employee_obj

@api_router.get("/employees", response_model=List[Employee])
async def get_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    department: Optional[str] = None
):
    filtered = [emp for emp in EMPLOYEES if (not department or emp["department"] == department)]
    sliced = filtered[skip: skip + limit]
    return [Employee(**emp) for emp in sliced]

@api_router.get("/employees/{employee_id}", response_model=Employee)
async def get_employee(employee_id: str):
    for employee in EMPLOYEES:
        if employee["id"] == employee_id:
            return Employee(**employee)
    raise HTTPException(status_code=404, detail="Employee not found")

@api_router.delete("/employees/{employee_id}")
async def delete_employee(employee_id: str):
    for idx, employee in enumerate(EMPLOYEES):
        if employee["id"] == employee_id:
            EMPLOYEES.pop(idx)
            return {"message": "Employee deleted successfully"}
    raise HTTPException(status_code=404, detail="Employee not found")

@api_router.post("/train-model")
async def train_model_endpoint():
    """Train the ML model"""
    await train_models()
    return {"message": "Model trained successfully", "performance": model_performance}

@api_router.post("/predict", response_model=AttritionPrediction)
async def predict_attrition(request: PredictionRequest):
    """Predict attrition for a single employee"""
    global current_model, label_encoders
    
    if current_model is None:
        await train_models()
    
    # Prepare data for prediction
    data_dict = request.dict()
    
    # Encode categorical variables
    categorical_columns = ['business_travel', 'department', 'education_field', 'gender', 
                          'job_role', 'marital_status', 'over_time']
    
    for col in categorical_columns:
        if col in data_dict and col in label_encoders:
            try:
                data_dict[col] = label_encoders[col].transform([data_dict[col]])[0]
            except ValueError:
                # Handle unseen categories
                data_dict[col] = 0
    
    # Create feature vector
    feature_vector = [data_dict[col] for col in model_performance['feature_columns']]
    
    # Make prediction
    prediction = current_model.predict([feature_vector])[0]
    probability = current_model.predict_proba([feature_vector])[0][1]
    
    # Determine risk level
    if probability < 0.3:
        risk_level = "Low"
    elif probability < 0.7:
        risk_level = "Medium"
    else:
        risk_level = "High"
    
    prediction_obj = AttritionPrediction(
        employee_id=str(uuid.uuid4()),
        prediction="Yes" if prediction == 1 else "No",
        probability=float(probability),
        risk_level=risk_level
    )
    
    # Save prediction in-memory
    PREDICTIONS.append(prediction_obj.dict())
    
    return prediction_obj

@api_router.get("/analytics", response_model=Analytics)
async def get_analytics():
    """Get HR analytics data"""
    if not EMPLOYEES:
        await initialize_sample_data()
    
    df = pd.DataFrame(EMPLOYEES)
    
    # Calculate basic stats
    total_employees = len(df)
    attrition_count = len(df[df['attrition'] == 'Yes'])
    attrition_rate = (attrition_count / total_employees) * 100
    
    # Department stats
    dept_stats = df.groupby('department').agg({
        'attrition': lambda x: (x == 'Yes').sum(),
        'id': 'count'
    }).to_dict()
    
    department_stats = {}
    for dept in dept_stats['id'].keys():
        department_stats[dept] = {
            'total': dept_stats['id'][dept],
            'attrition': dept_stats['attrition'][dept],
            'attrition_rate': (dept_stats['attrition'][dept] / dept_stats['id'][dept]) * 100
        }
    
    # Age group stats
    df['age_group'] = pd.cut(df['age'], bins=[0, 25, 35, 45, 55, 100], 
                            labels=['<25', '25-35', '35-45', '45-55', '55+'])
    age_stats = df.groupby('age_group').agg({
        'attrition': lambda x: (x == 'Yes').sum(),
        'id': 'count'
    }).to_dict()
    
    age_group_stats = {}
    for age_group in age_stats['id'].keys():
        age_group_stats[str(age_group)] = {
            'total': age_stats['id'][age_group],
            'attrition': age_stats['attrition'][age_group],
            'attrition_rate': (age_stats['attrition'][age_group] / age_stats['id'][age_group]) * 100
        }
    
    # Salary band stats
    df['salary_band'] = pd.cut(df['monthly_income'], bins=[0, 5000, 10000, 15000, 100000],
                              labels=['<5K', '5K-10K', '10K-15K', '15K+'])
    salary_stats = df.groupby('salary_band').agg({
        'attrition': lambda x: (x == 'Yes').sum(),
        'id': 'count'
    }).to_dict()
    
    salary_band_stats = {}
    for salary_band in salary_stats['id'].keys():
        salary_band_stats[str(salary_band)] = {
            'total': salary_stats['id'][salary_band],
            'attrition': salary_stats['attrition'][salary_band],
            'attrition_rate': (salary_stats['attrition'][salary_band] / salary_stats['id'][salary_band]) * 100
        }
    
    # Risk distribution (mock data for now)
    risk_distribution = {"Low": 60, "Medium": 30, "High": 10}
    
    return Analytics(
        total_employees=total_employees,
        attrition_rate=attrition_rate,
        department_stats=department_stats,
        age_group_stats=age_group_stats,
        salary_band_stats=salary_band_stats,
        risk_distribution=risk_distribution
    )

@api_router.post("/ai-insights")
async def get_ai_insights():
    """Get AI-powered insights using OpenAI GPT-5"""
    try:
        analytics = await get_analytics()

        # AI integrations removed. Stub response:
        return {
            "insights": "AI insights are not available in this HR Analytics deployment.",
            "generated_at": datetime.utcnow().isoformat(),
            "data_summary": analytics.dict()
        }

    except Exception as e:
        return {
            "error": str(e),
            "insights": "Unable to generate AI insights at this time. Please check your API configuration.",
            "generated_at": datetime.utcnow().isoformat()
        }

@api_router.get("/export/employees")
async def export_employees_csv():
    """Export employees data as CSV"""
    if not EMPLOYEES:
        await initialize_sample_data()

    df = pd.DataFrame(EMPLOYEES)

    csv_data = df.to_csv(index=False)
    return {"csv_data": csv_data}

# Initialize data on startup
@app.on_event("startup")
async def startup_event():
    await initialize_sample_data()
    await train_models()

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


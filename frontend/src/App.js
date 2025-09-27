import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import axios from 'axios';
import './App.css';

// Chart components
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  PieChart, Pie, Cell, LineChart, Line, AreaChart, Area
} from 'recharts';

// UI Components
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Label } from './components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Badge } from './components/ui/badge';
import { Alert, AlertDescription } from './components/ui/alert';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';

// Icons
import { 
  Users, TrendingUp, TrendingDown, AlertTriangle, 
  Download, Brain, FileText, PieChart as PieChartIcon,
  BarChart3, Target, Award, Shield
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Color scheme for charts
const COLORS = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57', '#ff9ff3'];

const Dashboard = () => {
  const [analytics, setAnalytics] = useState(null);
  const [employees, setEmployees] = useState([]);
  const [aiInsights, setAiInsights] = useState(null);
  const [predictionResult, setPredictionResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [predictionLoading, setPredictionLoading] = useState(false);
  const [insightsLoading, setInsightsLoading] = useState(false);

  // Filter states
  const [departmentFilter, setDepartmentFilter] = useState('');
  const [riskFilter, setRiskFilter] = useState('');

  // Prediction form state
  const [predictionForm, setPredictionForm] = useState({
    age: '',
    business_travel: '',
    daily_rate: '',
    department: '',
    distance_from_home: '',
    education: '',
    education_field: '',
    environment_satisfaction: '',
    gender: '',
    hourly_rate: '',
    job_involvement: '',
    job_level: '',
    job_role: '',
    job_satisfaction: '',
    marital_status: '',
    monthly_income: '',
    monthly_rate: '',
    num_companies_worked: '',
    over_time: '',
    percent_salary_hike: '',
    performance_rating: '',
    relationship_satisfaction: '',
    stock_option_level: '',
    total_working_years: '',
    training_times_last_year: '',
    work_life_balance: '',
    years_at_company: '',
    years_in_current_role: '',
    years_since_last_promotion: '',
    years_with_curr_manager: ''
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [analyticsRes, employeesRes] = await Promise.all([
        axios.get(`${API}/analytics`),
        axios.get(`${API}/employees?limit=50`)
      ]);
      
      setAnalytics(analyticsRes.data);
      setEmployees(employeesRes.data);
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAIInsights = async () => {
    try {
      setInsightsLoading(true);
      const response = await axios.post(`${API}/ai-insights`);
      setAiInsights(response.data);
    } catch (error) {
      console.error('Error fetching AI insights:', error);
      setAiInsights({
        error: 'Failed to generate insights',
        insights: 'Unable to generate AI insights at this time.'
      });
    } finally {
      setInsightsLoading(false);
    }
  };

  const handlePrediction = async (e) => {
    e.preventDefault();
    try {
      setPredictionLoading(true);
      const response = await axios.post(`${API}/predict`, predictionForm);
      setPredictionResult(response.data);
    } catch (error) {
      console.error('Error making prediction:', error);
    } finally {
      setPredictionLoading(false);
    }
  };

  const exportData = async () => {
    try {
      const response = await axios.get(`${API}/export/employees`);
      const blob = new Blob([response.data.csv_data], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'employees_data.csv';
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error exporting data:', error);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-lg font-medium text-gray-700">Loading HR Analytics...</p>
        </div>
      </div>
    );
  }

  // Transform data for charts
  const departmentData = analytics ? Object.entries(analytics.department_stats).map(([dept, stats]) => ({
    name: dept,
    total: stats.total,
    attrition: stats.attrition,
    attrition_rate: stats.attrition_rate
  })) : [];

  const ageGroupData = analytics ? Object.entries(analytics.age_group_stats).map(([age, stats]) => ({
    name: age,
    total: stats.total,
    attrition: stats.attrition,
    attrition_rate: stats.attrition_rate
  })) : [];

  const salaryBandData = analytics ? Object.entries(analytics.salary_band_stats).map(([salary, stats]) => ({
    name: salary,
    total: stats.total,
    attrition: stats.attrition,
    attrition_rate: stats.attrition_rate
  })) : [];

  const riskData = analytics ? Object.entries(analytics.risk_distribution).map(([risk, count]) => ({
    name: risk,
    value: count
  })) : [];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50/30 to-indigo-50">
      <BrowserRouter>
        <div className="container mx-auto px-4 py-8">
          {/* Header */}
          <div className="mb-8">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-4xl font-bold text-gray-900 mb-2">
                  HR Analytics Dashboard
                </h1>
                <p className="text-lg text-gray-600">
                  Employee Attrition & Retention Intelligence
                </p>
              </div>
              <div className="flex gap-3">
                <Button 
                  onClick={fetchAIInsights} 
                  disabled={insightsLoading}
                  className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
                >
                  <Brain className="mr-2 h-4 w-4" />
                  {insightsLoading ? 'Generating...' : 'AI Insights'}
                </Button>
                <Button onClick={exportData} variant="outline">
                  <Download className="mr-2 h-4 w-4" />
                  Export Data
                </Button>
              </div>
            </div>
          </div>

          {/* Key Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <Card className="bg-gradient-to-br from-blue-500 to-blue-600 text-white border-0">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-blue-100 text-sm font-medium">Total Employees</p>
                    <p className="text-3xl font-bold">{analytics?.total_employees || 0}</p>
                  </div>
                  <Users className="h-8 w-8 text-blue-200" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-gradient-to-br from-red-500 to-red-600 text-white border-0">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-red-100 text-sm font-medium">Attrition Rate</p>
                    <p className="text-3xl font-bold">{analytics?.attrition_rate.toFixed(1) || 0}%</p>
                  </div>
                  <TrendingDown className="h-8 w-8 text-red-200" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-gradient-to-br from-green-500 to-green-600 text-white border-0">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-green-100 text-sm font-medium">Retention Rate</p>
                    <p className="text-3xl font-bold">{analytics ? (100 - analytics.attrition_rate).toFixed(1) : 0}%</p>
                  </div>
                  <Shield className="h-8 w-8 text-green-200" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-gradient-to-br from-orange-500 to-orange-600 text-white border-0">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-orange-100 text-sm font-medium">High Risk</p>
                    <p className="text-3xl font-bold">{analytics?.risk_distribution.High || 0}%</p>
                  </div>
                  <AlertTriangle className="h-8 w-8 text-orange-200" />
                </div>
              </CardContent>
            </Card>
          </div>

          {/* AI Insights */}
          {aiInsights && (
            <Card className="mb-8 border-2 border-purple-200 bg-gradient-to-br from-purple-50 to-blue-50">
              <CardHeader>
                <CardTitle className="flex items-center text-purple-800">
                  <Brain className="mr-2 h-5 w-5" />
                  AI-Powered Insights
                </CardTitle>
                <CardDescription>Generated recommendations based on your HR data</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="prose max-w-none">
                  <div className="bg-white rounded-lg p-4 shadow-sm border">
                    <pre className="whitespace-pre-wrap text-sm text-gray-700 font-sans">
                      {aiInsights.insights}
                    </pre>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Main Content Tabs */}
          <Tabs defaultValue="overview" className="space-y-6">
            <TabsList className="grid w-full grid-cols-4 bg-white border">
              <TabsTrigger value="overview">Overview</TabsTrigger>
              <TabsTrigger value="analytics">Analytics</TabsTrigger>
              <TabsTrigger value="prediction">Prediction</TabsTrigger>
              <TabsTrigger value="employees">Employees</TabsTrigger>
            </TabsList>

            {/* Overview Tab */}
            <TabsContent value="overview" className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Department Analysis */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <BarChart3 className="mr-2 h-5 w-5" />
                      Department Attrition
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={departmentData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="name" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Bar dataKey="total" fill="#4ecdc4" name="Total Employees" />
                        <Bar dataKey="attrition" fill="#ff6b6b" name="Left Company" />
                      </BarChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>

                {/* Risk Distribution */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <PieChartIcon className="mr-2 h-5 w-5" />
                      Risk Distribution
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={300}>
                      <PieChart>
                        <Pie
                          data={riskData}
                          cx="50%"
                          cy="50%"
                          innerRadius={60}
                          outerRadius={120}
                          paddingAngle={5}
                          dataKey="value"
                        >
                          {riskData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip />
                        <Legend />
                      </PieChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              </div>

              {/* Age and Salary Analysis */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Age Group Analysis</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={300}>
                      <AreaChart data={ageGroupData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="name" />
                        <YAxis />
                        <Tooltip />
                        <Area type="monotone" dataKey="attrition_rate" stroke="#ff6b6b" fill="#ff6b6b" fillOpacity={0.6} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Salary Band Analysis</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ResponsiveContainer width="100%" height={300}>
                      <LineChart data={salaryBandData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="name" />
                        <YAxis />
                        <Tooltip />
                        <Line type="monotone" dataKey="attrition_rate" stroke="#4ecdc4" strokeWidth={3} />
                      </LineChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            {/* Analytics Tab */}
            <TabsContent value="analytics" className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {Object.entries(analytics?.department_stats || {}).map(([dept, stats]) => (
                  <Card key={dept}>
                    <CardHeader>
                      <CardTitle className="text-lg">{dept}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-600">Total Employees</span>
                          <span className="font-semibold">{stats.total}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-600">Attrition Count</span>
                          <span className="font-semibold text-red-600">{stats.attrition}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-600">Attrition Rate</span>
                          <Badge variant={stats.attrition_rate > 15 ? 'destructive' : 'secondary'}>
                            {stats.attrition_rate.toFixed(1)}%
                          </Badge>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </TabsContent>

            {/* Prediction Tab */}
            <TabsContent value="prediction" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Target className="mr-2 h-5 w-5" />
                    Employee Attrition Prediction
                  </CardTitle>
                  <CardDescription>
                    Enter employee details to predict attrition risk
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <form onSubmit={handlePrediction} className="space-y-4">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <div>
                        <Label htmlFor="age">Age</Label>
                        <Input
                          id="age"
                          type="number"
                          value={predictionForm.age}
                          onChange={(e) => setPredictionForm({...predictionForm, age: e.target.value})}
                          required
                        />
                      </div>
                      
                      <div>
                        <Label htmlFor="department">Department</Label>
                        <Select value={predictionForm.department} onValueChange={(value) => setPredictionForm({...predictionForm, department: value})}>
                          <SelectTrigger>
                            <SelectValue placeholder="Select department" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="Sales">Sales</SelectItem>
                            <SelectItem value="Research & Development">Research & Development</SelectItem>
                            <SelectItem value="Human Resources">Human Resources</SelectItem>
                          </SelectContent>
                        </Select>
                      </div>

                      <div>
                        <Label htmlFor="monthly_income">Monthly Income</Label>
                        <Input
                          id="monthly_income"
                          type="number"
                          value={predictionForm.monthly_income}
                          onChange={(e) => setPredictionForm({...predictionForm, monthly_income: e.target.value})}
                          required
                        />
                      </div>

                      <div>
                        <Label htmlFor="years_at_company">Years at Company</Label>
                        <Input
                          id="years_at_company"
                          type="number"
                          value={predictionForm.years_at_company}
                          onChange={(e) => setPredictionForm({...predictionForm, years_at_company: e.target.value})}
                          required
                        />
                      </div>

                      <div>
                        <Label htmlFor="job_satisfaction">Job Satisfaction (1-4)</Label>
                        <Input
                          id="job_satisfaction"
                          type="number"
                          min="1"
                          max="4"
                          value={predictionForm.job_satisfaction}
                          onChange={(e) => setPredictionForm({...predictionForm, job_satisfaction: e.target.value})}
                          required
                        />
                      </div>

                      <div>
                        <Label htmlFor="over_time">Over Time</Label>
                        <Select value={predictionForm.over_time} onValueChange={(value) => setPredictionForm({...predictionForm, over_time: value})}>
                          <SelectTrigger>
                            <SelectValue placeholder="Select overtime" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="Yes">Yes</SelectItem>
                            <SelectItem value="No">No</SelectItem>
                          </SelectContent>
                        </Select>
                      </div>
                    </div>

                    {/* Additional simplified fields */}
                    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                      {[
                        { key: 'business_travel', label: 'Business Travel', options: ['Travel_Rarely', 'Travel_Frequently', 'Non-Travel'] },
                        { key: 'gender', label: 'Gender', options: ['Male', 'Female'] },
                        { key: 'marital_status', label: 'Marital Status', options: ['Single', 'Married', 'Divorced'] },
                        { key: 'education_field', label: 'Education Field', options: ['Life Sciences', 'Medical', 'Marketing', 'Technical Degree', 'Human Resources', 'Other'] },
                        { key: 'job_role', label: 'Job Role', options: ['Sales Executive', 'Sales Representative', 'Manager', 'Laboratory Technician', 'Research Scientist', 'Manufacturing Director', 'Human Resources'] }
                      ].map(({ key, label, options }) => (
                        <div key={key}>
                          <Label htmlFor={key}>{label}</Label>
                          <Select value={predictionForm[key]} onValueChange={(value) => setPredictionForm({...predictionForm, [key]: value})}>
                            <SelectTrigger>
                              <SelectValue placeholder={`Select ${label.toLowerCase()}`} />
                            </SelectTrigger>
                            <SelectContent>
                              {options.map(option => (
                                <SelectItem key={option} value={option}>{option}</SelectItem>
                              ))}
                            </SelectContent>
                          </Select>
                        </div>
                      ))}
                    </div>

                    {/* Numeric fields with defaults */}
                    <div className="grid grid-cols-1 md:grid-cols-6 gap-4">
                      {[
                        { key: 'daily_rate', label: 'Daily Rate', default: '500' },
                        { key: 'distance_from_home', label: 'Distance from Home', default: '10' },
                        { key: 'education', label: 'Education (1-5)', default: '3' },
                        { key: 'environment_satisfaction', label: 'Environment Satisfaction (1-4)', default: '3' },
                        { key: 'hourly_rate', label: 'Hourly Rate', default: '50' },
                        { key: 'job_involvement', label: 'Job Involvement (1-4)', default: '3' },
                        { key: 'job_level', label: 'Job Level (1-5)', default: '2' },
                        { key: 'monthly_rate', label: 'Monthly Rate', default: '15000' },
                        { key: 'num_companies_worked', label: 'Companies Worked', default: '2' },
                        { key: 'percent_salary_hike', label: 'Salary Hike %', default: '15' },
                        { key: 'performance_rating', label: 'Performance Rating (3-4)', default: '3' },
                        { key: 'relationship_satisfaction', label: 'Relationship Satisfaction (1-4)', default: '3' },
                        { key: 'stock_option_level', label: 'Stock Option Level (0-3)', default: '1' },
                        { key: 'total_working_years', label: 'Total Working Years', default: '5' },
                        { key: 'training_times_last_year', label: 'Training Times', default: '2' },
                        { key: 'work_life_balance', label: 'Work Life Balance (1-4)', default: '3' },
                        { key: 'years_in_current_role', label: 'Years in Current Role', default: '2' },
                        { key: 'years_since_last_promotion', label: 'Years Since Promotion', default: '1' },
                        { key: 'years_with_curr_manager', label: 'Years with Manager', default: '2' }
                      ].map(({ key, label, default: defaultValue }) => (
                        <div key={key}>
                          <Label htmlFor={key} className="text-xs">{label}</Label>
                          <Input
                            id={key}
                            type="number"
                            value={predictionForm[key] || defaultValue}
                            onChange={(e) => setPredictionForm({...predictionForm, [key]: e.target.value})}
                            className="text-xs"
                          />
                        </div>
                      ))}
                    </div>

                    <Button type="submit" disabled={predictionLoading} className="w-full">
                      {predictionLoading ? 'Predicting...' : 'Predict Attrition Risk'}
                    </Button>
                  </form>

                  {predictionResult && (
                    <Alert className="mt-6">
                      <AlertTriangle className="h-4 w-4" />
                      <AlertDescription>
                        <div className="space-y-2">
                          <p><strong>Prediction:</strong> {predictionResult.prediction}</p>
                          <p><strong>Probability:</strong> {(predictionResult.probability * 100).toFixed(1)}%</p>
                          <p><strong>Risk Level:</strong> 
                            <Badge variant={
                              predictionResult.risk_level === 'High' ? 'destructive' : 
                              predictionResult.risk_level === 'Medium' ? 'default' : 'secondary'
                            } className="ml-2">
                              {predictionResult.risk_level}
                            </Badge>
                          </p>
                        </div>
                      </AlertDescription>
                    </Alert>
                  )}
                </CardContent>
              </Card>
            </TabsContent>

            {/* Employees Tab */}
            <TabsContent value="employees" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Users className="mr-2 h-5 w-5" />
                    Employee Directory
                  </CardTitle>
                  <CardDescription>
                    Browse and manage employee records
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {employees.slice(0, 10).map((employee) => (
                      <div key={employee.id} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex items-center space-x-4">
                          <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                            <span className="text-blue-600 font-semibold">
                              {employee.gender === 'Male' ? 'M' : 'F'}
                            </span>
                          </div>
                          <div>
                            <p className="font-medium">Employee #{employee.employee_number}</p>
                            <p className="text-sm text-gray-600">
                              {employee.job_role} • {employee.department}
                            </p>
                          </div>
                        </div>
                        <div className="flex items-center space-x-4">
                          <div className="text-right">
                            <p className="text-sm font-medium">${employee.monthly_income.toLocaleString()}/mo</p>
                            <p className="text-sm text-gray-600">{employee.years_at_company} years</p>
                          </div>
                          <Badge variant={employee.attrition === 'Yes' ? 'destructive' : 'secondary'}>
                            {employee.attrition === 'Yes' ? 'Left' : 'Active'}
                          </Badge>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </BrowserRouter>
    </div>
  );
};

function App() {
  return <Dashboard />;
}

export default App;
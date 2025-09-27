# Project Setup and Running Instructions

## Backend (FastAPI)
1. **Change to the project root directory:**
   ```powershell
   Set-Location "c:\Users\Swati\Downloads\app1-main\app1-main"
   ```
2. **Create or refresh the virtual environment** (first-time setup, safe to rerun):
   ```powershell
   python -m venv .venv
   ```
3. **Activate the virtual environment** (run in every new terminal session):
   ```powershell
   .\.venv\Scripts\Activate
   ```
4. **Upgrade pip and install backend dependencies:**
   ```powershell
   pip install --upgrade pip
   pip install -r backend\requirements.txt
   ```
5. **Configure environment variables** in `backend\.env` as needed.
6. **Run the FastAPI server** on port 8000:
   ```powershell
   Set-Location "c:\Users\Swati\Downloads\app1-main\app1-main\backend"
   ..\.venv\Scripts\uvicorn.exe server:app --reload --host 127.0.0.1 --port 8000
   ```

## Frontend (React + TailwindCSS)
1. **Open a new PowerShell window and return to the project root:**
   ```powershell
   Set-Location "c:\Users\Swati\Downloads\app1-main\app1-main"
   ```
2. **Install or refresh frontend dependencies:**
   ```powershell
   npm install --prefix "c:\Users\Swati\Downloads\app1-main\app1-main\frontend"
   ```
3. **Confirm `frontend\.env` points to the backend** (defaults: `http://127.0.0.1:8000` and `PORT=3002`).
4. **Start the development server** on port 3002:
   ```powershell
   Set-Location "c:\Users\Swati\Downloads\app1-main\app1-main\frontend"
   npm start
   ```
5. Visit `http://localhost:3002` to access the UI. The app is pre-configured to communicate with the backend at `http://127.0.0.1:8000`.

## Architecture & Data Flow

### High-Level System Diagram
```text
+-----------------------------+
|         Frontend            |
| React + Tailwind (CRA)      |
| Port: 3002                  |
| └─ src/components, hooks    |
+-------------┬---------------+
              |
   HTTP (REST JSON over Axios/fetch)
              |
+-------------▼---------------+
|          Backend            |
|     FastAPI (Python 3.12)   |
| Port: 8000 (127.0.0.1)      |
| ├─ server.py                |
| ├─ ML pipeline (sklearn)    |
| └─ In-memory data stores    |
+-------------┬---------------+
              |
              | (future: persistent DB)
              ▼
        Analytics & ML models
```

### Typical User Journey
1. **User opens the UI** at `http://localhost:3002`.
2. **Frontend loads employee data** via `GET /api/employees` to populate dashboards.
3. **Model training is triggered** through `POST /api/train-model`; backend trains RandomForest/LogisticRegression and stores the best model in memory.
4. **Attrition predictions** use `POST /api/predict`, encoding features with the saved `LabelEncoder` before returning probability and risk level.
5. **Analytics views** rely on `GET /api/analytics` for attrition rates, department breakdowns, and salary insights.
6. **CSV export** workflows call `GET /api/export/employees` so users can download current data snapshots.

## Notes
- Ensure **Python 3.12+** and **Node.js 18+** are installed.
- Reactivate the virtual environment with `.\.venv\Scripts\Activate` in each new backend terminal session before running commands.
- Run the backend and frontend in separate PowerShell windows so both services stay active.
- If you need the latest code before starting, run `git pull` from the project root.

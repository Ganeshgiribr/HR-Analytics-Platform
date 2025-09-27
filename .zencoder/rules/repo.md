# Repository Quick Facts

- **Primary Stack**: FastAPI backend (Python 3.12) + React frontend (CRA with CRACO, TailwindCSS)
- **Root Structure**:
  - **backend/**: FastAPI app (`server.py`), ML assets (`model.pkl`, `encoders.pkl`)
  - **frontend/**: React app with TailwindCSS and websocket-driven live reload
  - **tests/**: Python tests targeting backend
- **Environments**:
  - Backend virtual environment stored in `.venv/`
  - Frontend managed with npm (Node 18+ recommended)
- **Runtime Ports**:
  - Backend: `http://127.0.0.1:8000`
  - Frontend: `http://localhost:3002` (configured via `.env`)
- **Key Commands**:
  - Backend: `Set-Location "c:\Users\Swati\Downloads\app1-main\app1-main\backend"; ..\.venv\Scripts\uvicorn.exe server:app --reload --host 127.0.0.1 --port 8000`
  - Frontend: `npm start --prefix "c:\Users\Swati\Downloads\app1-main\app1-main\frontend"`
- **Hot Reload/Websockets**: CRA dev server uses `ws://localhost:3002` for HMR; keep backend and frontend in sync on ports above.
- **Known Warnings**: LogisticRegression may emit convergence warning; RandomForest is selected by default and operates normally.
- **Documentation**: Additional frontend-specific notes in `frontend/.zencoder-repo-rules.md`.
# SignalDecay — Global Socioeconomic Early Warning Intelligence

A research-grade socioeconomic monitoring, statistical anomaly detection, change-point analysis, and early warning intelligence platform.

## Quick Start

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000.

## Architecture
- `backend/`: FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, Pandas, NumPy, SciPy, Scikit-learn, Statsmodels, NetworkX
- `frontend/`: Next.js 14 (App Router), TypeScript, Tailwind CSS, Framer Motion, Recharts, Lucide React
- Glassmorphism UI with animated SVG background waves, subtle grain overlay, and custom cursor.

## Epistemic Policy
SignalDecay distinguishes observed facts, statistical anomalies, model signals, and hypotheses. It **never** presents correlation or co-occurrence as causation.

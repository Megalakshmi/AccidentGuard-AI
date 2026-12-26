# AccidentGuard AI — Deployment Guide

## 1. Local Windows Execution

### Backend (FastAPI)
```powershell
cd "d:\accident guard\AccidentGuard-AI\backend"
..\.venv\Scripts\uvicorn.exe main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (React + Vite)
```powershell
cd "d:\accident guard\AccidentGuard-AI\frontend"
npm run dev
```
Open `http://localhost:5173`.

---

## 2. Cloud Deployment Options

### Frontend (Vercel / Netlify)
- **Root Directory:** `frontend`
- **Build Command:** `npm run build`
- **Output Directory:** `dist`
- **Environment Variable:** `VITE_API_BASE_URL=https://<your-backend-domain>`

### Backend (Render / Railway / Fly.io)
- **Root Directory:** `backend`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Environment Variables:** `CORS_ORIGINS=https://<your-frontend-domain>`, `DATABASE_URL=...`

### Database Persistence Note
- SQLite (`backend/accidentguard.db`) works for local development and single-instance demos, but ephemeral container filesystems (e.g., Render free tier) reset on redeploy.
- For production persistence, set `DATABASE_URL` to a managed **PostgreSQL** instance (e.g., Neon, Supabase, or Render PostgreSQL).

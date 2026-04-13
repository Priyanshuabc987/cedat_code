# Start Both Backend and Frontend - Quick Guide

## 🚀 Quick Start (2 Terminals)

### Terminal 1: Backend

```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\backend"
.\run_backend_local.ps1
```

**Or manually:**
```powershell
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

**Wait for:** `INFO: Application startup complete.`

### Terminal 2: Frontend

```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\frontend"
npm run dev
```

**Wait for:** `Local: http://localhost:3000/`

## ✅ Verify Both Are Running:

1. **Backend:** http://localhost:8000/docs (should show API docs)
2. **Frontend:** http://localhost:3000 (should show your app)

## 🐛 If Backend Error Persists:

The `pydantic_core` error means venv isn't being used. Fix:

```powershell
cd backend

# Make sure venv is activated (you'll see (venv) in prompt)
.\venv\Scripts\activate

# Reinstall pydantic_core
pip install --force-reinstall pydantic-core

# Try again
uvicorn app.main:app --reload --port 8000
```

## 🐛 If Frontend Shows ECONNREFUSED:

This means backend isn't running. Fix:

1. **Start backend first** (Terminal 1)
2. **Wait for it to start** (see "Application startup complete")
3. **Then start frontend** (Terminal 2)

## 📋 Complete Checklist:

- [ ] Terminal 1: Backend running on port 8000
- [ ] Terminal 2: Frontend running on port 3000
- [ ] Backend accessible: http://localhost:8000/docs
- [ ] Frontend accessible: http://localhost:3000
- [ ] No errors in either terminal
- [ ] Frontend can load data from backend

## ✅ Success Indicators:

**Backend:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

**Frontend:**
```
VITE v7.x.x  ready in xxx ms
➜  Local:   http://localhost:3000/
```

**Browser:**
- Frontend loads without errors
- Can see events/data
- No CORS errors in console

## 🎯 Summary:

**The key:** 
1. **Backend MUST use venv** (activate it first!)
2. **Backend must start BEFORE frontend**
3. **Then frontend will connect automatically**

**Quick commands:**
```powershell
# Terminal 1
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload --port 8000

# Terminal 2 (after backend is running)
cd frontend
npm run dev
```

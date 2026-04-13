# Fix Both Backend and Frontend Errors

## ❌ Errors You're Seeing:

### Error 1: Backend
```
ModuleNotFoundError: No module named 'pydantic_core._pydantic_core'
```

### Error 2: Frontend
```
ECONNREFUSED - Cannot connect to http://localhost:8000
```

## ✅ Solution: Use Virtual Environment for Backend

The backend error happens because you're running from the backend folder where dependencies were installed with `-t .` (for Lambda). These have import issues.

### Step 1: Fix Backend (Terminal 1)

```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\backend"

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies in venv (if not already)
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload --port 8000
```

**You should see:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### Step 2: Start Frontend (Terminal 2)

Once backend is running, start frontend:

```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\frontend"
npm run dev
```

**You should see:**
```
VITE v7.x.x  ready in xxx ms
➜  Local:   http://localhost:3000/
```

### Step 3: Test

1. **Backend:** http://localhost:8000/docs
2. **Frontend:** http://localhost:3000

## 🔍 Why This Happens:

- **Backend folder** has dependencies installed with `-t .` (for Lambda packaging)
- These dependencies have **compiled extensions** that don't work correctly when installed this way
- **Solution:** Use `venv/` for local development - dependencies install correctly there

## ✅ Complete Workflow:

### Terminal 1 - Backend:
```powershell
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

### Terminal 2 - Frontend:
```powershell
cd frontend
npm run dev
```

### Browser:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

## 🚨 If Backend Still Fails:

Try reinstalling pydantic_core in venv:

```powershell
.\venv\Scripts\activate
pip install --force-reinstall --no-cache-dir pydantic-core
uvicorn app.main:app --reload --port 8000
```

## 📋 Quick Checklist:

- [ ] Backend: Activate venv first
- [ ] Backend: Install dependencies in venv
- [ ] Backend: Run uvicorn (should work now)
- [ ] Frontend: Backend must be running first
- [ ] Frontend: Run npm run dev
- [ ] Test: Both should work together

## ✅ Summary:

**The fix:**
1. **Backend:** Use `venv\Scripts\activate` before running uvicorn
2. **Frontend:** Will work once backend is running

**The key:** Always activate venv for local backend development!

# Test Both Frontend and Backend Locally

## 🎯 Complete Local Testing Setup

### Prerequisites:

1. **Backend dependencies** installed in venv
2. **Frontend dependencies** installed (`npm install`)
3. **Database** running (MySQL on port 3308 or Docker)

## 🚀 Quick Start (2 Terminals)

### Terminal 1: Backend

```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\backend"
.\venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

**Backend runs at:** http://localhost:8000
**API Docs:** http://localhost:8000/docs

### Terminal 2: Frontend

```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\frontend"
npm run dev
```

**Frontend runs at:** http://localhost:3000

## ✅ What to Test:

### 1. Backend API
- Health check: http://localhost:8000/api/health
- API docs: http://localhost:8000/docs
- Events: http://localhost:8000/api/events

### 2. Frontend Application
- Home page: http://localhost:3000
- Events page: http://localhost:3000/events
- Login: http://localhost:3000/login
- Register: http://localhost:3000/register

### 3. Integration
- Frontend should load events from backend
- Login should work
- API calls should succeed (check browser Network tab)

## 🔧 Configuration Check:

### Backend `.env`:
```env
# If password contains @, use %40 (e.g. Ditto@9497 -> Ditto%409497)
DATABASE_URL=mysql+pymysql://root:Ditto%409497@127.0.0.1:3306/cedat
USE_S3=false  # Use local storage
FRONTEND_URL=http://localhost:3000
CORS_ORIGINS_STR=http://localhost:3000,http://localhost:5000
```

### Frontend Proxy (Already Set):
- `/api/*` → `http://localhost:8000/api/*`
- `/uploads/*` → `http://localhost:8000/uploads/*`

## 📋 Complete Test Checklist:

### Backend:
- [ ] Virtual environment activated
- [ ] Dependencies installed in venv
- [ ] Server running on port 8000
- [ ] Health check works: http://localhost:8000/api/health
- [ ] API docs accessible: http://localhost:8000/docs

### Frontend:
- [ ] Dependencies installed (`npm install`)
- [ ] Dev server running on port 3000
- [ ] Can access http://localhost:3000
- [ ] No console errors
- [ ] API calls work (check Network tab)

### Integration:
- [ ] Frontend can fetch events from backend
- [ ] Images load correctly
- [ ] Login/Register works
- [ ] No CORS errors

## 🐛 Common Issues:

### Issue: "Backend not responding"
**Fix:** 
- Check backend is running on port 8000
- Check `.env` has correct `DATABASE_URL`
- Check database is running

### Issue: "Frontend can't connect to backend"
**Fix:**
- Verify backend is running
- Check proxy in `vite.config.ts`
- Check browser console for errors

### Issue: "CORS error"
**Fix:**
- Backend CORS should include `http://localhost:3000`
- Check `CORS_ORIGINS_STR` in backend `.env`

### Issue: "Port already in use"
**Fix:**
- Backend: Change port in uvicorn command
- Frontend: Vite will auto-try next port

## 🎯 Quick Commands Summary:

### Start Backend:
```powershell
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

### Start Frontend:
```powershell
cd frontend
npm run dev
```

### Or Use Scripts:
```powershell
# Backend
cd backend
.\run_local_test.ps1

# Frontend
cd frontend
.\start-frontend.ps1
```

## ✅ After Local Testing:

Once everything works locally:

1. ✅ **Backend:** Create zip package for Lambda
2. ✅ **Frontend:** Build for production (`npm run build`)
3. ✅ **Deploy:** Upload to hosting (Vercel, Netlify, etc.)
4. ✅ **Update:** Frontend API URL to Lambda/API Gateway URL

## 📝 Summary:

**To test both locally:**

1. **Backend:** Run in venv on port 8000
2. **Frontend:** Run `npm run dev` on port 3000
3. **Test:** Open http://localhost:3000

**Everything is already configured - just start both servers!**

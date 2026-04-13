# Test Frontend Locally

## 🎯 Quick Start

### Step 1: Install Dependencies

```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\frontend"
npm install
```

### Step 2: Make Sure Backend is Running

**Terminal 1 - Backend:**
```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\backend"
.\venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

Backend should be running at: http://localhost:8000

### Step 3: Start Frontend

**Terminal 2 - Frontend:**
```powershell
cd "c:\Users\User\Downloads\cedat code\cedat code\Hero-Gallery\frontend"
npm run dev
```

Frontend will start at: http://localhost:3000

## ✅ What Happens:

1. **Frontend runs on:** http://localhost:3000
2. **Backend runs on:** http://localhost:8000
3. **Vite proxy forwards:**
   - `/api/*` → `http://localhost:8000/api/*`
   - `/uploads/*` → `http://localhost:8000/uploads/*`

## 🧪 Test the Frontend:

1. **Open browser:** http://localhost:3000
2. **Test features:**
   - Home page
   - Events list
   - Event details
   - Login/Register
   - Admin dashboard (if logged in)

## 🔧 Configuration:

### Frontend Proxy (Already Configured):

The `vite.config.ts` already has proxy setup:
```typescript
proxy: {
  "/api": {
    target: "http://localhost:8000",
    changeOrigin: true,
  },
  "/uploads": {
    target: "http://localhost:8000",
    changeOrigin: true,
  },
}
```

This means:
- Frontend calls: `http://localhost:3000/api/events`
- Vite proxies to: `http://localhost:8000/api/events`
- No CORS issues!

## 📋 Complete Test Workflow:

### Terminal 1: Backend
```powershell
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

### Terminal 2: Frontend
```powershell
cd frontend
npm run dev
```

### Browser:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

## 🐛 Troubleshooting:

### Issue: "Cannot connect to backend"
**Fix:** Make sure backend is running on port 8000

### Issue: "CORS error"
**Fix:** Backend CORS is already configured for `http://localhost:3000`

### Issue: "npm install fails"
**Fix:**
```powershell
# Clear cache and reinstall
npm cache clean --force
npm install
```

### Issue: "Port 3000 already in use"
**Fix:**
- Vite will automatically try next port (3001, 3002, etc.)
- Or change port in `vite.config.ts`

### Issue: "Module not found"
**Fix:**
```powershell
# Reinstall dependencies
rm -rf node_modules
npm install
```

## ✅ Test Checklist:

- [ ] Backend running on port 8000
- [ ] Frontend dependencies installed (`npm install`)
- [ ] Frontend running (`npm run dev`)
- [ ] Can access http://localhost:3000
- [ ] API calls work (check browser Network tab)
- [ ] No CORS errors
- [ ] Pages load correctly

## 🎯 Quick Commands:

```powershell
# Install dependencies
cd frontend
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Check TypeScript
npm run check
```

## 📝 Summary:

**To test frontend locally:**

1. **Backend:** `uvicorn app.main:app --reload --port 8000` (in venv)
2. **Frontend:** `npm run dev` (in frontend folder)
3. **Open:** http://localhost:3000

**The proxy is already configured - no extra setup needed!**

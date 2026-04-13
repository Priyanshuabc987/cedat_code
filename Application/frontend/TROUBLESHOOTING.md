# Frontend Troubleshooting Guide

## ERR_CONNECTION_REFUSED on localhost:5000

### Symptoms
- Vite reports "ready" but browser shows `ERR_CONNECTION_REFUSED`
- No errors in terminal
- Server appears to start successfully

### Common Causes & Solutions

#### 1. React 19 Compatibility Issue (FIXED)
**Problem**: `react-helmet-async@2.0.5` doesn't support React 19, causing module loading to fail silently.

**Fix Applied**:
- Temporarily disabled `HelmetProvider` and `Helmet` components
- Created no-op fallbacks that don't break the app
- SEO features will be limited but app will load

**Future Fix**: Update to `react-helmet-async@^2.1.0` when React 19 support is added, or downgrade React to 18.x.

#### 2. Port Already in Use
**Check**: Another process might be using port 5000

**Solution**:
```powershell
# Check what's using port 5000
netstat -ano | findstr :5000

# Kill the process if needed (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or use a different port
npm run dev -- --port 5001
```

#### 3. Windows Firewall Blocking
**Check**: Windows Firewall might be blocking port 5000

**Solution**:
1. Open Windows Defender Firewall
2. Allow Node.js/Vite through firewall
3. Or temporarily disable firewall to test

#### 4. Server Crashed After Startup
**Check**: Look for errors in terminal after "ready" message

**Solution**:
- Check browser console (F12) for runtime errors
- Check terminal for any error messages after server starts
- Try accessing `http://127.0.0.1:5000` instead of `http://localhost:5000`

#### 5. Vite Configuration Issue
**Check**: Verify `vite.config.ts` server settings

**Current Config**:
- `host: "0.0.0.0"` - Should listen on all interfaces
- `port: 5000` - Explicit port configuration
- `strictPort: false` - Will try next port if 5000 is busy

### Quick Diagnostic Steps

1. **Verify Server is Running**:
   ```powershell
   # Should show Node.js process listening on port 5000
   netstat -ano | findstr :5000
   ```

2. **Check for Errors**:
   - Look at terminal output after "ready" message
   - Check for any import errors or runtime exceptions
   - Open browser console (F12) and check for errors

3. **Try Alternative URLs**:
   - `http://127.0.0.1:5000`
   - `http://localhost:5000`
   - `http://0.0.0.0:5000` (won't work, but worth trying)

4. **Restart Everything**:
   ```powershell
   # Stop Vite server (Ctrl+C)
   # Then restart
   cd frontend
   npm run dev
   ```

5. **Check Node.js Version**:
   ```powershell
   node --version
   # Should be v18+ or v20+
   ```

### Current Fixes Applied

✅ **React 19 Compatibility**: Disabled `react-helmet-async` temporarily
✅ **Vite Config**: Added explicit port and HMR configuration
✅ **Error Handling**: Added fallbacks for Helmet components

### Next Steps

1. **Restart the frontend server**:
   ```powershell
   # Stop current server (Ctrl+C in terminal)
   cd frontend
   npm run dev
   ```

2. **Check if server actually starts**:
   - Look for "ready" message
   - Check if there are any errors after "ready"
   - Try accessing the URL immediately after "ready"

3. **If still not working**:
   - Check Windows Firewall settings
   - Try a different port: `npm run dev -- --port 5001`
   - Check if antivirus is blocking Node.js

### Expected Behavior After Fix

- ✅ Vite server starts without errors
- ✅ Browser can connect to `http://localhost:5000`
- ✅ Page loads (even if SEO features are limited)
- ✅ No `ERR_CONNECTION_REFUSED` error

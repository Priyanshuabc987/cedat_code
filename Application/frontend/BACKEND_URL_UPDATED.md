# Backend URL Updated to 127.0.0.1:8000

## ✅ Changes Made:

Updated all backend URL references from `http://localhost:8000` to `http://127.0.0.1:8000`.

### Files Updated:

1. **`vite.config.ts`**
   - Updated proxy target for `/api` and `/uploads` to `http://127.0.0.1:8000`

2. **`src/lib/queryClient.ts`**
   - Updated default `API_BASE_URL` to `http://127.0.0.1:8000`
   - Updated comments to reflect new URL

3. **`src/lib/api.ts`**
   - Updated check to handle both `localhost:8000` and `127.0.0.1:8000` for backward compatibility

4. **`src/lib/images.ts`**
   - Updated check to handle both `localhost:8000` and `127.0.0.1:8000` for backward compatibility

5. **`src/components/events/EventDetailView.tsx`**
   - Updated check to handle both `localhost:8000` and `127.0.0.1:8000` for backward compatibility

## 🧪 Test:

1. **Restart frontend dev server:**
   ```powershell
   # Stop current server (Ctrl+C)
   npm run dev
   ```

2. **Verify backend connection:**
   - Open browser console
   - Check Network tab
   - API calls should go to `http://127.0.0.1:8000/api/*`

3. **Test API calls:**
   - Events should load
   - Images should display
   - Login/Register should work

## ✅ Summary:

**Backend URL is now:** `http://127.0.0.1:8000`

All API calls will be proxied to this URL in development mode.

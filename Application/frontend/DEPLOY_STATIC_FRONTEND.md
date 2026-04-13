# Deploy Static Frontend (No Express)

## ✅ Express.js Removed!

Your frontend is now a **pure TypeScript/React SPA** with no server-side code.

## 📦 Build Output:

After `npm run build`, you'll get:
```
dist/
├── index.html
├── assets/
│   ├── react-vendor-*.js
│   ├── vendor-*.js
│   └── ...
└── ...
```

**No `index.cjs` file!** ✅

## 🚀 Deployment Options:

### Option 1: Vercel (Easiest)

1. **Install Vercel CLI:**
   ```powershell
   npm i -g vercel
   ```

2. **Deploy:**
   ```powershell
   cd frontend
   vercel
   ```

3. **Set Environment Variable:**
   - In Vercel dashboard → Settings → Environment Variables
   - Add: `VITE_API_URL` = `https://your-api-gateway-url.com`

### Option 2: Netlify

1. **Install Netlify CLI:**
   ```powershell
   npm i -g netlify-cli
   ```

2. **Deploy:**
   ```powershell
   cd frontend
   netlify deploy --prod --dir=dist
   ```

3. **Set Environment Variable:**
   - In Netlify dashboard → Site settings → Environment variables
   - Add: `VITE_API_URL` = `https://your-api-gateway-url.com`

### Option 3: AWS S3 + CloudFront

1. **Upload to S3:**
   ```powershell
   aws s3 sync dist/ s3://your-bucket-name --delete
   ```

2. **Configure CloudFront:**
   - Point to S3 bucket
   - Set default root object: `index.html`
   - Add error page: `index.html` (for SPA routing)

3. **Set Environment Variable:**
   - Build with: `VITE_API_URL=https://your-api-gateway-url.com npm run build`

### Option 4: GitHub Pages

1. **Build:**
   ```powershell
   npm run build
   ```

2. **Deploy `dist/` folder:**
   - Use GitHub Actions or manual upload

## ⚙️ Production API Configuration:

### Set Backend URL:

**Option A: Environment Variable (Recommended)**
```powershell
# Build with API URL
$env:VITE_API_URL="https://your-api-gateway-url.com"
npm run build
```

**Option B: Update vite.config.ts**
```typescript
define: {
  'process.env.VITE_API_URL': JSON.stringify('https://your-api-gateway-url.com'),
}
```

**Option C: Hosting Platform Environment Variables**
- Vercel/Netlify: Set `VITE_API_URL` in dashboard
- Rebuild after setting

## 🧪 Test Production Build Locally:

```powershell
# Build
npm run build

# Preview
npm run preview
# Opens at http://localhost:4173
```

## 📋 Complete Workflow:

### 1. Build:
```powershell
cd frontend
npm run build
```

### 2. Test Locally:
```powershell
npm run preview
```

### 3. Deploy `dist/` folder:
- Upload to your hosting platform
- Or use CLI (Vercel/Netlify)

## ✅ Summary:

**Express.js removed!** ✅

- ✅ Pure TypeScript/React frontend
- ✅ Static files in `dist/` folder
- ✅ Deploy to any static hosting
- ✅ Set `VITE_API_URL` for production backend

**Your frontend is now a pure SPA!** 🎉

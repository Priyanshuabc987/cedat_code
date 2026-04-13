# How to Set DATABASE_URL in Lambda Environment Variables

## Step-by-Step Guide

### Step 1: Open AWS Lambda Console
1. Go to [AWS Console](https://console.aws.amazon.com/)
2. Search for **"Lambda"** in the search bar
3. Click on **Lambda** service

### Step 2: Select Your Function
1. In the Lambda dashboard, find and click on your function name
   - Look for something like `cedatsk-lambda` or your function name

### Step 3: Navigate to Environment Variables
1. In your Lambda function page, click on the **Configuration** tab (top menu)
2. In the left sidebar, click on **Environment variables**

### Step 4: Add DATABASE_URL
1. Click the **Edit** button (top right)
2. Click **Add environment variable** button
3. Fill in:
   - **Key:** `DATABASE_URL`
   - **Value:** `mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat`
   
   ⚠️ **CRITICAL - Copy exactly this value (no spaces, no prefix):**
   ```
   mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat
   ```
   
   **DO NOT include:**
   - ❌ `DATABASE_URL=` prefix
   - ❌ Leading/trailing spaces
   - ❌ Quotes around the value

4. Click **Save** (bottom right)

### Step 5: Verify
After saving, you should see:
- **Key:** `DATABASE_URL`
- **Value:** `mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat`

### Step 6: Test
1. Go to **Test** tab
2. Create a test event or use existing
3. Click **Test**
4. Check **CloudWatch Logs** - you should see:
   - ✅ `DATABASE_URL from env: mysql+pymysql://...`
   - ✅ `Connecting to database: mysql+pymysql://admin@cedat.cd8au4g2yetr...`
   - ❌ If you see `127.0.0.1`, the env var wasn't set correctly

---

## Alternative: Using AWS CLI

If you prefer command line:

```bash
aws lambda update-function-configuration \
  --function-name YOUR_FUNCTION_NAME \
  --environment "Variables={DATABASE_URL=mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat}"
```

Replace `YOUR_FUNCTION_NAME` with your actual Lambda function name.

---

## Visual Guide (What You'll See)

### Before (Missing DATABASE_URL):
```
Environment variables
┌─────────────────────────────────────┐
│ No environment variables            │
└─────────────────────────────────────┘
```

### After (With DATABASE_URL):
```
Environment variables
┌─────────────────────────────────────────────────────────────┐
│ Key              │ Value                                    │
├──────────────────┼──────────────────────────────────────────┤
│ DATABASE_URL     │ mysql+pymysql://admin:Cedat%232025@... │
└──────────────────┴──────────────────────────────────────────┘
```

---

## Common Mistakes to Avoid

### ❌ Wrong Way 1: Including Key Name
```
Key: DATABASE_URL
Value: DATABASE_URL=mysql+pymysql://...
```
**Problem:** Includes `DATABASE_URL=` prefix

### ❌ Wrong Way 2: Extra Spaces
```
Key: DATABASE_URL
Value:  mysql+pymysql://...  (spaces before/after)
```
**Problem:** Leading/trailing spaces

### ❌ Wrong Way 3: Wrong Password Encoding
```
Value: mysql+pymysql://admin:Cedat#2025@...
```
**Problem:** `#` should be `%23`

### ✅ Correct Way
```
Key: DATABASE_URL
Value: mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat
```
**Perfect:** No prefix, no spaces, password encoded correctly

---

## Additional Environment Variables (Optional but Recommended)

While you're there, you can also add:

1. **SECRET_KEY** (for JWT):
   ```
   Key: SECRET_KEY
   Value: your-super-secret-jwt-key-change-this-in-production-123456789
   ```
   ⚠️ Generate a strong random string (32+ characters) for production!

2. **CORS_ORIGINS_STR** (optional):
   ```
   Key: CORS_ORIGINS_STR
   Value: http://localhost:3000,http://localhost:4173,https://staging.diqtrfbgmuulv.amplifyapp.com
   ```

3. **FRONTEND_URL** (optional):
   ```
   Key: FRONTEND_URL
   Value: https://staging.diqtrfbgmuulv.amplifyapp.com
   ```

---

## Troubleshooting

### Still Getting 127.0.0.1 Error?
1. **Check CloudWatch Logs:**
   - Look for: `DATABASE_URL not set in Lambda environment variables!`
   - If you see this, the env var wasn't saved correctly

2. **Verify Environment Variable:**
   - Go back to Configuration → Environment variables
   - Make sure `DATABASE_URL` is listed
   - Click on it to see the value

3. **Check for Typos:**
   - Make sure there are no spaces
   - Make sure password has `%23` not `#`
   - Make sure hostname is correct

4. **Redeploy:**
   - After setting env vars, you may need to trigger a new invocation
   - The env vars are available immediately, but test again

---

## Need Help?

If you're still having issues:
1. Check CloudWatch Logs for the exact error
2. Verify the environment variable is set correctly
3. Make sure you're editing the correct Lambda function
4. Try the AWS CLI method as an alternative

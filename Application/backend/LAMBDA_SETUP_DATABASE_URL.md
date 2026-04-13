# Lambda DATABASE_URL Setup Guide

## Problem
Lambda is connecting to `127.0.0.1` (localhost) instead of your RDS database. This means `DATABASE_URL` is not set correctly in Lambda.

## Solution: Set DATABASE_URL in Lambda Environment Variables

### Step 1: Get Your DATABASE_URL Value
From your local `.env` file:
```
DATABASE_URL=mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat
```

### Step 2: Set in Lambda Console
1. Go to **AWS Lambda Console**
2. Select your Lambda function
3. Go to **Configuration** → **Environment variables**
4. Click **Edit**
5. Click **Add environment variable**
6. Set:
   - **Key:** `DATABASE_URL`
   - **Value:** `mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat`
   - ⚠️ **IMPORTANT:** 
     - Do NOT include `DATABASE_URL=` in the value
     - No leading/trailing spaces
     - Password `#` must be encoded as `%23`
7. Click **Save**

### Step 3: Verify
After setting, check CloudWatch logs. You should see:
- `Loaded .env file from: ...` OR
- `DATABASE_URL from env: mysql+pymysql://...`

If you see `DATABASE_URL not set in Lambda environment variables!`, the env var wasn't set correctly.

## Alternative: Include .env File in Lambda Package

If you want to use `.env` file instead:

### For Docker-based Lambda:
Add to your `Dockerfile.lambda`:
```dockerfile
COPY backend/.env /app/backend/.env
# OR
COPY backend/.env /app/.env
```

### For ZIP-based Lambda:
Include `.env` file in your deployment package at:
- `/backend/.env` OR
- `/.env` (root)

## Troubleshooting

### Check CloudWatch Logs
Look for these log messages:
- ✅ `Loaded .env file from: /var/task/.env` → `.env` file found
- ✅ `DATABASE_URL from env: mysql+pymysql://...` → Environment variable found
- ❌ `DATABASE_URL not set in Lambda environment variables!` → Need to set env var
- ❌ `Connecting to database: mysql+pymysql://root:Nature123@127.0.0.1...` → Using default (wrong!)

### Common Mistakes
1. ❌ Value: `DATABASE_URL=mysql+pymysql://...` (includes key name)
   ✅ Value: `mysql+pymysql://...` (just the connection string)

2. ❌ Value: ` mysql+pymysql://...` (leading space)
   ✅ Value: `mysql+pymysql://...` (no spaces)

3. ❌ Password: `Cedat#2025` (not encoded)
   ✅ Password: `Cedat%232025` (`#` → `%23`)

## Quick Fix Command (AWS CLI)
```bash
aws lambda update-function-configuration \
  --function-name YOUR_FUNCTION_NAME \
  --environment "Variables={DATABASE_URL=mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat}"
```

Replace `YOUR_FUNCTION_NAME` with your actual Lambda function name.

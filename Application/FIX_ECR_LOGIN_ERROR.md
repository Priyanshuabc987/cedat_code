# Fix AWS ECR Login Error

## ❌ Error:
```
An error occurred (AccessDeniedException) when calling the GetAuthorizationToken operation: 
User: arn:aws:iam::333723060785:user/Biogred-Admin is not authorized to perform: 
ecr:GetAuthorizationToken on resource: * because no identity-based policy allows the 
ecr:GetAuthorizationToken action

Error: Cannot perform an interactive login from a non TTY device
```

## 🔍 Root Cause:

1. **IAM Permission Issue:** The IAM user `Biogred-Admin` doesn't have permission to perform `ecr:GetAuthorizationToken`
2. **Non-TTY Device:** The command is being run in a non-interactive environment (script/automation)

## ✅ Solutions:

### Solution 1: Add IAM Permission (Recommended)

Add ECR permissions to the IAM user `Biogred-Admin`:

1. **Go to AWS Console:**
   - IAM → Users → `Biogred-Admin` → Permissions

2. **Add Policy:**
   - Click "Add permissions" → "Attach policies directly"
   - Search for: `AmazonEC2ContainerRegistryPowerUser` or `AmazonEC2ContainerRegistryReadOnly`
   - Or create custom policy with:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "ecr:GetAuthorizationToken"
         ],
         "Resource": "*"
       }
     ]
   }
   ```

3. **For Full ECR Access (if pushing images):**
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "ecr:GetAuthorizationToken",
           "ecr:BatchCheckLayerAvailability",
           "ecr:GetDownloadUrlForLayer",
           "ecr:BatchGetImage",
           "ecr:PutImage",
           "ecr:InitiateLayerUpload",
           "ecr:UploadLayerPart",
           "ecr:CompleteLayerUpload"
         ],
         "Resource": "*"
       }
     ]
   }
   ```

### Solution 2: Use AWS CLI Profile

If you have multiple AWS profiles, specify the correct one:

```powershell
# Set AWS profile
$env:AWS_PROFILE = "your-profile-name"

# Or use --profile flag
aws ecr get-login-password --region ap-south-1 --profile your-profile-name | docker login --username AWS --password-stdin <account-id>.dkr.ecr.ap-south-1.amazonaws.com
```

### Solution 3: Use AWS Credentials Directly

If you have access keys:

```powershell
# Set credentials
$env:AWS_ACCESS_KEY_ID = "your-access-key"
$env:AWS_SECRET_ACCESS_KEY = "your-secret-key"
$env:AWS_DEFAULT_REGION = "ap-south-1"

# Login to ECR
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.ap-south-1.amazonaws.com
```

### Solution 4: Skip ECR (For Local Development)

If you're just building locally and not pushing to ECR:

```powershell
# Build locally without ECR
docker build -t your-image-name .

# Run locally
docker run -p 8000:8000 your-image-name
```

## 🧪 Test After Fix:

### 1. Verify AWS CLI Access:
```powershell
aws sts get-caller-identity
```

Should return your user ARN without errors.

### 2. Test ECR Access:
```powershell
aws ecr describe-repositories --region ap-south-1
```

Should list your ECR repositories.

### 3. Login to ECR:
```powershell
# Get your account ID
$accountId = (aws sts get-caller-identity --query Account --output text)

# Login
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin ${accountId}.dkr.ecr.ap-south-1.amazonaws.com
```

Should return: `Login Succeeded`

## 📋 Quick Fix Steps:

1. **Add IAM Permission:**
   - AWS Console → IAM → Users → `Biogred-Admin`
   - Add policy: `AmazonEC2ContainerRegistryPowerUser`

2. **Wait a few seconds** for permissions to propagate

3. **Try login again:**
   ```powershell
   aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin 333723060785.dkr.ecr.ap-south-1.amazonaws.com
   ```

## ✅ Summary:

**The issue:** IAM user doesn't have `ecr:GetAuthorizationToken` permission

**The fix:** Add ECR permissions to the IAM user in AWS Console

**Quick fix:** Attach `AmazonEC2ContainerRegistryPowerUser` policy to `Biogred-Admin` user

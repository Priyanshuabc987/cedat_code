# Lambda Environment Variables

Set these environment variables in your AWS Lambda function configuration.

## Required Variables

### Database
```
DATABASE_URL=mysql+pymysql://admin:Cedat%232025@cedat.cd8au4g2yetr.ap-south-1.rds.amazonaws.com:3306/cedat
```
**Important:** 
- Password contains `#` which must be URL-encoded as `%23`.
- **No leading/trailing spaces** - The code automatically strips whitespace, but avoid spaces when setting in Lambda console.

### JWT Secret
```
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production-123456789
```
**Important:** Generate a strong random string (at least 32 characters) for production. Do not use the default.

### CORS Origins (optional but recommended)
```
CORS_ORIGINS_STR=http://localhost:3000,http://localhost:4173,http://127.0.0.1:3000,http://127.0.0.1:4173,https://staging.diqtrfbgmuulv.amplifyapp.com
```

## Optional Variables

### Frontend URL
```
FRONTEND_URL=https://staging.diqtrfbgmuulv.amplifyapp.com
```

### S3 (if using S3 for uploads)
```
USE_S3=false
AWS_S3_BUCKET=
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=ap-south-1
AWS_CLOUDFRONT_URL=
```

### Email (SMTP)
```
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
FROM_EMAIL=noreply@cedat.org
```

## How to Set in AWS Lambda

1. Go to **AWS Lambda Console** → Your function
2. **Configuration** → **Environment variables**
3. Click **Edit**
4. Add each variable above (name and value)
5. Click **Save**

## VPC Configuration (if RDS is in private subnet)

If your RDS is in a **private subnet** (not publicly accessible), Lambda must be in the **same VPC**:

1. **Lambda** → **Configuration** → **VPC**
2. Select the **same VPC** as your RDS
3. Select **subnets** (at least 2 in different AZs)
4. Select a **security group** that allows outbound to RDS on port 3306
5. Ensure RDS security group allows inbound from Lambda's security group on port 3306

## Testing

After setting env vars, test the Lambda:
- Use the `/health/db` endpoint to verify database connection
- Check CloudWatch logs for any connection errors

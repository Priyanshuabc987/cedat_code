# RDS connectivity for local backend

Use this checklist when the local backend cannot connect to AWS RDS (e.g. `getaddrinfo failed` or "Can't connect to MySQL server").

## 1. Check DNS / internet from your PC

```powershell
ping -n 2 database-1.cd8au4g2yetr.ap-south-1.amazonaws.com
```

- If the host is **not found**: DNS or network issue, or RDS is not publicly reachable. Continue with step 2.
- If ping times out but host resolves: security group or firewall is blocking. Continue with step 2.

## 2. AWS Console – make RDS reachable from your PC

1. **RDS instance**
   - Open **RDS → Databases** and select your instance (e.g. `database-1`).
   - **Modify** → set **Publicly accessible** to **Yes** → Apply.

2. **Security group**
   - Open the **VPC security group** attached to the RDS instance.
   - **Edit inbound rules** → **Add rule**:
     - Type: **MySQL/Aurora (3306)**
     - Source: **My IP** (or your office/home CIDR, e.g. `YOUR_IP/32`).
   - Save.

3. **VPC / subnet**
   - Ensure the DB subnet allows public access if you use a public subnet, or use a VPN/bastion if the DB is in a private subnet.

## 3. Run the backend again

From the backend folder (with venv activated):

```powershell
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

If connection still fails, check **CloudWatch** for the RDS instance and your **firewall / antivirus** for outbound port 3306.

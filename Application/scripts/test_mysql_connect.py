"""
Test MySQL connection using the same DATABASE_URL as the app.
Run from Gallery with venv activated:
  python scripts/test_mysql_connect.py

Or with explicit credentials (override .env for testing):
  python scripts/test_mysql_connect.py --user root --password "YourPassword" --host 127.0.0.1 --port 3306 --database cedat
"""
import argparse
import re
import sys
from urllib.parse import unquote

def redact(url: str) -> str:
    """Hide password in URL for safe printing."""
    # mysql+pymysql://user:password@host:port/db
    m = re.match(r"(mysql\+pymysql://[^:]+:)([^@]+)(@.+)", url)
    if m:
        return m.group(1) + "****" + m.group(3)
    return "mysql+pymysql://****@..."

def test_connect(url: str) -> bool:
    import pymysql
    # Parse: mysql+pymysql://user:pass@host:port/db
    # pymysql needs: host, user, password, database, port
    m = re.match(r"mysql\+pymysql://([^:]+):([^@]*)@([^:]+):(\d+)/([^?]*)", url)
    if not m:
        print("Could not parse DATABASE_URL")
        return False
    user, password, host, port, database = m.groups()
    password = unquote(password)  # e.g. Ditto%409497 -> Ditto@9497
    port = int(port)
    print(f"Connecting: user={user}, host={host}, port={port}, database={database}")
    try:
        conn = pymysql.connect(
            host=host,
            user=user,
            password=password,
            database=database,
            port=port,
            charset="utf8mb4",
            connect_timeout=10,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        conn.close()
        print("OK: Connection successful.")
        return True
    except Exception as e:
        print(f"FAIL: {e}")
        return False

def main():
    ap = argparse.ArgumentParser(description="Test MySQL connection")
    ap.add_argument("--user", help="MySQL user (default: from DATABASE_URL)")
    ap.add_argument("--password", help="MySQL password")
    ap.add_argument("--host", default="127.0.0.1", help="Host (default: 127.0.0.1)")
    ap.add_argument("--port", type=int, default=3306, help="Port (default: 3306)")
    ap.add_argument("--database", default="cedat", help="Database (default: cedat)")
    args = ap.parse_args()

    if args.password is not None:
        # Build URL from args (password must not contain @ or use %40)
        url = f"mysql+pymysql://{args.user or 'root'}:{args.password}@{args.host}:{args.port}/{args.database}"
        print("Using command-line credentials (URL with password redacted):", redact(url))
    else:
        # Load from app config (.env)
        try:
            from app.config import settings
            url = settings.DATABASE_URL
        except Exception as e:
            print("Could not load app.config:", e)
            print("Run from Gallery directory with venv activated, or use --password etc.")
            sys.exit(2)
        print("Using DATABASE_URL from app/.env:", redact(url))
        if "@" in url and "%40" not in url:
            # Heuristic: if there's an @ in the middle that's not %40, it may be wrong
            pre = url.split("@")[0]
            if ":" in pre and pre.count("@") == 0:
                pass  # user:pass@host is OK
            else:
                print()
                print("WARNING: Your password may contain '@'. In DATABASE_URL it must be encoded as %40.")
                print('  Example: mysql+pymysql://root:MyPass%409497@127.0.0.1:3306/cedat')
                print()

    ok = test_connect(url)
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()

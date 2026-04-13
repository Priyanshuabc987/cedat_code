# Backend Dockerfile - Long-running server (uvicorn) for Docker Compose / ECS / Fargate
FROM python:3.11-slim

WORKDIR /app

# Optional: install gcc if you add mysqlclient later; pymysql is pure Python
RUN apt-get update && apt-get install -y --no-install-recommends gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code (app package lives under /app/app)
COPY . .

# Create uploads dir for local storage when not using S3
RUN mkdir -p /app/uploads/events /app/uploads/qr_codes

EXPOSE 8000

# Health check (urlopen raises on failure → non-zero exit)
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

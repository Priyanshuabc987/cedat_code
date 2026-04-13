# CEDAT Application – Deployment (Docker)

## Project structure

```
Application/
├── backend/          # FastAPI Python API (app package)
│   ├── app/           # Python package: main.py, api/, core/, models/, etc.
│   ├── Dockerfile     # Long-running server (uvicorn) for Docker / ECS
│   ├── Dockerfile.lambda   # AWS Lambda container image (optional)
│   ├── .env.example  # Copy to .env and set secrets
│   ├── .dockerignore
│   └── requirements.txt
├── frontend/         # React + Vite + Node server (proxies /api to backend)
│   ├── src/
│   ├── server/
│   ├── Dockerfile
│   └── ...
├── docker-compose.yml   # Run from this directory
└── DEPLOYMENT.md        # This file
```

## Run with Docker Compose (local or VM)

1. **From `Application/`:**

   ```bash
   cd Application
   docker compose up -d
   ```

2. **Optional – use your own secrets:**  
   Copy `backend/.env.example` to `backend/.env` and set `DATABASE_URL`, `SECRET_KEY`, etc.  
   For Compose, you can also set env vars in a root `.env` (e.g. `MYSQL_ROOT_PASSWORD`, `SECRET_KEY`).

3. **URLs:**
   - Frontend: http://localhost:5000  
   - Backend API: http://localhost:8000  
   - API docs: http://localhost:8000/docs  

4. **First run:**  
   Backend runs migrations on startup. MySQL is created with database `cedat` and user from env (defaults: `cedat_user` / `cedat_password`).

## Deploy to AWS (ECS / Fargate)

- Use **`backend/Dockerfile`** (uvicorn) for the API service, not `Dockerfile.lambda`.
- Use **`frontend/Dockerfile`** for the frontend service.
- Set env in the task definition (or use Secrets Manager / Parameter Store):
  - `DATABASE_URL` (e.g. RDS MySQL)
  - `SECRET_KEY`, `FRONTEND_URL`, `CORS_ORIGINS_STR`
  - Optional: S3 and SMTP vars from `backend/.env.example`
- Frontend build with **`VITE_API_URL=""`** (default in Compose) so the app uses same-origin; put frontend behind ALB and proxy `/api` and `/uploads` to the backend service, or use the built-in Node proxy (frontend container proxies to backend).

## Old `app/` folder

The previous backend lived under `Application/app/`. The canonical backend is now **`Application/backend/`**. You can remove `Application/app/` after confirming everything works with `backend/` and `docker-compose.yml`.

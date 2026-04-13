# CEDAT Startup Ecosystem & Community Platform

A world-class, production-ready platform for managing startup ecosystem events, community members, and event registrations. Built with privacy-first design, SEO optimization, and scalable admin workflows.

## 🚀 Features

- **Public Marketing Website** - Modern, SEO-optimized homepage with event highlights
- **Event Gallery** - Beautiful masonry layout showcasing community moments
- **Event Registration** - Account-gated, free event registration with QR codes
- **Member System** - Free CEDAT membership with public SEO-optimized profiles
- **Admin Dashboard** - Complete event and member management with CSV exports
- **Privacy-First** - No public directory, search engine discoverable profiles only
- **Zero Monetization** - All events are free, no payment gateway

## 🛠️ Tech Stack

### Frontend
- **React** with TypeScript
- **Vite** for build tooling
- **Wouter** for routing
- **Tailwind CSS** for styling
- **Radix UI** for components
- **Framer Motion** for animations
- **React Query** for data fetching
- **React Hook Form** for forms
- **React Helmet Async** for SEO

### Backend
- **FastAPI** (Python)
- **SQLAlchemy** (ORM)
- **SQLite** (default, can use MySQL/PostgreSQL)
- **JWT** authentication
- **PassLib** (bcrypt) for password hashing
- **QRCode** generation
- **Pillow** for image processing
- **SlowAPI** for rate limiting

## 📋 Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.9+
- **pip** (Python package manager)

## 🔧 Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Hero-Gallery
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (optional, defaults provided)
# Copy .env.example to .env and configure:
# - DATABASE_URL (default: sqlite:///./cedat.db)
# - SECRET_KEY (change in production!)
# - SMTP settings for email (optional)
```

### 3. Frontend Setup

```bash
# Navigate to root directory
cd ..

# Install dependencies
npm install

# Create .env file (optional)
# VITE_API_URL=http://localhost:8000
```

## 🚀 Running the Application

### Development Mode

#### Option 1: Run Both Servers Separately

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
npm run dev
```

#### Option 2: Use Start Scripts

**Windows:**
```bash
.\start.bat
```

**PowerShell:**
```bash
.\start.ps1
```

The application will be available at:
- **Frontend:** http://localhost:5000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## 📁 Project Structure

```
Hero-Gallery/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/        # API route handlers
│   │   │   └── deps.py        # Dependencies (auth, db)
│   │   ├── core/              # Core utilities
│   │   │   ├── security.py    # JWT & password hashing
│   │   │   ├── upload.py      # File upload handling
│   │   │   ├── qr_code.py    # QR code generation
│   │   │   └── email.py       # Email service
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── utils/             # Utility functions
│   │   ├── config.py          # Configuration
│   │   ├── database.py        # Database setup
│   │   └── main.py            # FastAPI app entry
│   ├── requirements.txt
│   └── upload_sample_data.py # Script to upload sample events
├── client/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/            # Page components
│   │   ├── hooks/            # Custom React hooks
│   │   ├── lib/              # Utilities (API, SEO, etc.)
│   │   └── App.tsx           # Main app component
│   ├── index.html
│   └── package.json
├── attached_assets/          # Event images and assets
└── README.md
```

## 🔐 Default Credentials

**Admin Account:**
- Email: `admin@cedat.org`
- Password: `admin123`

**Sample Member Accounts:**
- Email: `john.doe@techflow.com` / Password: `password123`
- Email: `sarah.investor@capital.com` / Password: `password123`

⚠️ **Change these in production!**

## 🌐 Environment Variables

### Backend (.env in backend/)

```env
# Database
DATABASE_URL=sqlite:///./cedat.db
# For MySQL: mysql+pymysql://user:password@localhost/cedat
# If password contains @, encode as %40 (e.g. Ditto@9497 -> Ditto%409497)

# JWT
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# File Uploads
UPLOAD_DIR=./uploads

# Email (Optional - for registration emails)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=noreply@cedat.org

# Frontend URL
FRONTEND_URL=http://localhost:5000

# CORS Origins (comma-separated)
CORS_ORIGINS_STR=http://localhost:5000,http://localhost:3000
```

### Frontend (.env in client/)

```env
VITE_API_URL=http://localhost:8000
```

## 📡 API Endpoints

### Public Endpoints (No Auth Required)
- `GET /api/public/member/{slug}` - Get public member profile
- `GET /api/events` - List published events
- `GET /api/events/{id}` - Get event details

### Authentication
- `POST /api/auth/register` - Register new member (Rate limited: 5/min)
- `POST /api/auth/login` - Login (Rate limited: 5/min)
- `GET /api/auth/me` - Get current user profile

### Member Endpoints (Auth Required)
- `GET /api/members/me` - Get own profile
- `PUT /api/members/me` - Update own profile
- `GET /api/registrations/me` - Get own registrations
- `POST /api/events/{id}/register` - Register for event

### Admin Endpoints (Admin Only)
- `GET /api/admin/members` - List all members (with filters, CSV export)
- `GET /api/admin/events/{id}/registrations` - Get event registrations (CSV export)
- `POST /api/admin/registrations/{id}/checkin` - Check in attendee
- `POST /api/admin/registrations/verify-qr` - Verify QR code
- `GET /api/admin/stats` - Platform statistics

## 🔒 Security Features

- **JWT Authentication** - Secure token-based auth
- **Password Hashing** - bcrypt/pbkdf2_sha256
- **Rate Limiting** - 5 requests/minute for auth endpoints
- **CORS Protection** - Configurable origins
- **Input Validation** - Pydantic schemas
- **SQL Injection Protection** - SQLAlchemy ORM

## 📊 Database

### Default: SQLite
- Database file: `backend/cedat.db`
- Created automatically on first run
- Sample data seeded automatically

### Production: MySQL/PostgreSQL
Update `DATABASE_URL` in `.env`:
```env
DATABASE_URL=mysql+pymysql://user:password@localhost/cedat
# If MySQL password contains @, use %40 (e.g. Ditto@9497 -> Ditto%409497)
# or
DATABASE_URL=postgresql://user:password@localhost/cedat
```

## 📧 Email Configuration

Email service is optional. If not configured, registration emails won't send, but QR codes are still generated and available in the dashboard.

**Gmail Setup:**
1. Enable 2-factor authentication
2. Generate App Password
3. Use App Password in `SMTP_PASSWORD`

**Other SMTP Providers:**
- Update `SMTP_HOST` and `SMTP_PORT` accordingly
- Most providers use port 587 (TLS) or 465 (SSL)

## 🚢 Deployment

### Backend Deployment

1. Set production environment variables
2. Use production database (MySQL/PostgreSQL)
3. Configure reverse proxy (Nginx)
4. Use process manager (PM2, Supervisor, systemd)
5. Enable HTTPS

**Example with Uvicorn:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend Deployment

1. Build for production:
```bash
npm run build
```

2. Deploy `dist/public` to static hosting (Vercel, Netlify, AWS S3, etc.)

3. Configure environment variables in hosting platform

## 🧪 Testing

### Upload Sample Data

```bash
cd backend
python upload_sample_data.py
```

This creates sample events with images from `attached_assets/`.

## 📝 Development Notes

- **Hot Reload:** Both frontend (Vite) and backend (Uvicorn --reload) support hot reload
- **API Proxy:** Vite proxy configured to forward `/api/*` to backend
- **CORS:** Configured for localhost development ports
- **Rate Limiting:** Applied to `/api/auth/login` and `/api/auth/register`

## 🐛 Troubleshooting

### Backend won't start
- Check Python version (3.9+)
- Verify all dependencies installed
- Check database connection
- Review error logs

### Frontend shows 404 errors
- Ensure backend is running on port 8000
- Check `VITE_API_URL` in `.env`
- Verify Vite proxy configuration

### Email not sending
- Check SMTP credentials in `.env`
- Verify SMTP server allows connections
- Check firewall/network settings
- Review email service logs

### Rate limiting errors
- Default: 5 requests/minute for auth endpoints
- Wait 1 minute before retrying
- Check if IP is blocked

## 📄 License

[Your License Here]

## 👥 Contributing

[Contributing Guidelines]

## 📞 Support

For issues and questions, please contact the development team.

---

**Built with ❤️ for the CEDAT Startup Ecosystem**


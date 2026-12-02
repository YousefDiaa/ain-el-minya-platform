# 🏙️ Ain El Minya (عين المنيا)
> **Smart Civic Reporting Platform for El Minya Governorate, Egypt**  
> *"عين المنيا... تكنولوجيا أقرب للمواطن، ومجتمع أكثر مشاركة"*  
> *"Ain El Minya... Technology closer to the citizen, a more engaged community."*

> **Repository:** [github.com/YousefDiaa/ain-el-minya-platform](https://github.com/YousefDiaa/ain-el-minya-platform)  
> **New PC?** Follow the complete step-by-step guide in **[SETUP.md](SETUP.md)**.

---

## ⚡ Quick Start (Docker)

```bash
git clone https://github.com/YousefDiaa/ain-el-minya-platform.git
cd ain-el-minya-platform

# Create local environment files (never committed)
cp .env.example .env
cp backend/.env.example backend/.env
cp admin-dashboard/.env.local.example admin-dashboard/.env.local

# Build and start all services
docker compose up -d --build
```

Then open:

| Service | URL |
|---|---|
| Admin dashboard | http://localhost |
| API docs (Swagger) | http://localhost:8000/api/v1/docs |
| MinIO console | http://localhost:9001 |

> On Windows PowerShell, use `Copy-Item .env.example .env` instead of `cp`.
> See **[SETUP.md](SETUP.md)** for native execution, mobile setup, test commands,
> default credentials, and troubleshooting.

---

## 1. Project Overview & Mission

**Ain El Minya** is a digital civic reporting platform designed specifically for the El Minya Governorate in Egypt (aligned with **Egypt Vision 2030**). It bridges citizens and local government authorities by enabling citizens to photograph and geo-tag public infrastructure problems—such as garbage accumulation, road potholes, broken street lights, and potable water or sewage leaks—with AI-assisted automated classification and intelligent routing to responsible municipal bodies.

### Key Pillars
- **Anti-Fraud Security**: Camera-only capture (no gallery uploads) with hardware GPS coordinates and an HMAC-SHA256 digital watermark timestamped and verified on the server within a strict 10-minute window.
- **Geographic Bounds Enforcement**: Submissions restricted strictly to the geographic perimeter of El Minya Governorate (Latitude: `27.5°N - 29.0°N`, Longitude: `30.0°E - 31.5°E`).
- **PostGIS Geospatial Deduplication**: Detection of duplicate reports within 100 meters, identical category, and a 72-hour rolling window.
- **AI-Powered Analysis**: Google Gemini Vision API integration (with built-in offline mock fallback) for categorization, urgency evaluation, and bilingual descriptions.
- **SLA & Escalation Engine**: Automated 30-minute background cron managing SLA countdowns, 75% elapsed warnings, Level 1 supervisor escalation, and Level 2 official complaint tracking.
- **Bilingual Interface**: Full Arabic (RTL default) and English (LTR) localization across both the Next.js admin dashboard and Flutter mobile app.

---

## 2. System Architecture

```
                          +-------------------------+
                          |   Citizen Mobile App    |
                          | (Flutter - iOS/Android) |
                          +------------+------------+
                                       |
                                       | HTTPS (Port 443 / 80)
                                       v
                     +-----------------------------------+
                     |       Nginx Reverse Proxy         |
                     |   (Port 80 HTTP / 443 HTTPS)      |
                     +---------+-----------------+-------+
                               |                 |
                  /api/*       |                 |  /*
                               v                 v
           +-----------------------+     +-----------------------+
           |    FastAPI Backend    |     |  Admin Web Dashboard  |
           |      (Port 8000)      |     |  (Next.js 14 / :3000) |
           +---+-------+-------+---+     +-----------------------+
               |       |       |
      +--------+       |       +---------------+
      |                |                       |
      v                v                       v
+-----------+    +-----------+           +-----------+
|  PostGIS  |    |   Redis   |           |   MinIO   |
| Database  |    |  Queue &  |           | S3 Object |
|  (:5432)  |    |  Cache    |           |  Storage  |
+-----------+    +-----+-----+           | (:9000)   |
                       |                 +-----------+
                       v
                 +-----------+
                 |    arq    |
                 | Background|
                 |  Worker   |
                 +-----------+
```

---

## 3. Container Services & Port Map

The system is fully containerized using Docker Compose:

| Container Name | Service Key | Base Image / Build | Port Mapping | Healthcheck / Dependency | Description |
|---|---|---|---|---|---|
| `ain_el_minya_db` | `db` | `postgis/postgis:15-3.3` | `5432:5432` | `pg_isready` | PostgreSQL 15 database with PostGIS geospatial extension |
| `ain_el_minya_redis` | `redis` | `redis:7-alpine` | `6379:6379` | `redis-cli ping` | In-memory cache & background job queue for `arq` |
| `ain_el_minya_minio` | `minio` | `minio/minio:RELEASE.2024-01-18T22-51-28Z` | `9000:9000`<br>`9001:9001` | HTTP `/minio/health/live` | S3-compatible object storage for photo uploads & web console |
| `ain_el_minya_minio_init` | `minio-init` | `minio/mc:RELEASE.2024-01-16T16-06-34Z` | — | Depends on `minio` healthy | Bootstraps `ain-el-minya-reports` bucket and download policy |
| `ain_el_minya_backend` | `backend` | `./backend` (`Dockerfile`) | `8000:8000` | HTTP `/health`<br>Depends on `db`, `redis`, `minio` | FastAPI async REST API server running under Uvicorn |
| `ain_el_minya_worker` | `worker` | `./backend` (`Dockerfile`) | — | Depends on `db`, `redis`, `backend` | `arq` worker running AI analysis, 30-min SLA checks, & crons |
| `ain_el_minya_dashboard` | `dashboard` | `./admin-dashboard` (`Dockerfile`) | `3000:3000` | HTTP `/`<br>Depends on `backend` | Next.js 14 App Router bilingual administrative portal |
| `ain_el_minya_nginx` | `nginx` | `nginx:alpine` | `80:80`<br>`443:443` | Depends on `backend`, `dashboard` | Reverse proxy routing `/api/` to backend and `/` to frontend |

### Persistent Docker Volumes
- `pgdata`: Preserves PostgreSQL/PostGIS database tables, spatial indexes, and audit logs.
- `redisdata`: Preserves Redis appendonly persistence and task queues.
- `miniodata`: Preserves uploaded civic report photos and watermark overlays.

---

## 4. Environment Configuration Guide

The project provides modular, production-ready environment templates:

```
ain-el-minya/
├── .env.example                     # Master root template
├── backend/.env.example             # FastAPI & worker configuration
└── admin-dashboard/.env.local.example # Next.js dashboard configuration
```

### Initial Setup
To initialize environment files for local execution:
```bash
# 1. Copy backend environment configuration
cp backend/.env.example backend/.env

# 2. Copy admin dashboard environment configuration
cp admin-dashboard/.env.local.example admin-dashboard/.env.local

# 3. Copy master environment for docker-compose overrides
cp .env.example .env
```

On Windows PowerShell:
```powershell
Copy-Item backend\.env.example backend\.env
Copy-Item admin-dashboard\.env.local.example admin-dashboard\.env.local
Copy-Item .env.example .env
```

> All real `.env` files are excluded by `.gitignore`. Only the `.example` templates
> are committed. Never commit real API keys, passwords, or tokens.

### Key Environment Variables
- `DATABASE_URL`: Async database connection string. Docker Compose uses PostgreSQL/PostGIS (`postgresql+asyncpg://...@db:5432/...`). For native execution without PostgreSQL, use `sqlite+aiosqlite:///./ain_el_minya.db`.
- `WATERMARK_SECRET`: 32-character secret shared between mobile client and backend for HMAC-SHA256 signature verification.
- `GEMINI_API_KEY`: Google Gemini API key. If set to `mock-gemini-key`, backend automatically uses the built-in offline mock classifier for testing.
- `SMS_PROVIDER`: SMS delivery provider (`mock`, `africastalking`, or `vonage`). In `mock` mode, OTP codes are logged to console and fixed test OTP `123456` is accepted in development.
- `MIN_LAT`, `MAX_LAT`, `MIN_LNG`, `MAX_LNG`: Coordinates defining the bounding box of El Minya Governorate (`27.5°N - 29.0°N`, `30.0°E - 31.5°E`).

### Default Development Seed Data
When running with the native SQLite database, startup automatically seeds:
- Report categories: water, garbage, road, lighting, other.
- Five El Minya government authorities.
- Super-admin account: phone `01000000000`, email `admin@elminya.gov.eg`.

Development OTP login: request a code, read it from the backend console, or use
the fixed development code `123456`.

---

## 5. Docker Compose Startup & Management

### Quick Start
To build and start all 8 services in the background:
```bash
docker compose up -d --build
```

### Verify Service Status
```bash
docker compose ps
```
All healthy services will indicate `(healthy)` status.

### Inspect Logs
```bash
# View all container logs
docker compose logs -f

# Follow backend logs
docker compose logs -f backend

# Follow arq worker logs
docker compose logs -f worker
```

### Stopping the Services
```bash
# Stop containers without losing data
docker compose down

# Stop containers and destroy persistent volumes
docker compose down -v
```

---

## 6. Local Developer Workflow (Native Execution without Docker)

For environments without Docker or for high-speed local development:

### 1. Backend API & arq Worker (Python 3.11 / 3.12)
```bash
cd backend

# Create virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt

# Create the environment file
cp .env.example .env      # Windows: Copy-Item .env.example .env

# For a native SQLite database (no PostgreSQL required), edit backend/.env:
# DATABASE_URL=sqlite+aiosqlite:///./ain_el_minya.db

# Run database migrations
alembic upgrade head

# Start FastAPI development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# In a separate terminal, start arq worker (requires Redis)
python -m app.worker.worker_settings
```
- API Docs: `http://localhost:8000/api/v1/docs`
- Healthcheck: `http://localhost:8000/health`

### 2. Admin Web Dashboard (Node.js 20+ / 24)
```bash
cd admin-dashboard

# Install dependencies
npm install

# Start development server
npm run dev
```
- Dashboard URL: `http://localhost:3000`

### 3. Mobile App (Flutter 3.x / Dart 3.x)
```bash
cd mobile

# Fetch Flutter packages
flutter pub get

# Run on connected device / emulator
flutter run
```

---

## 7. Testing & Quality Verification

### Run Backend Unit & Integration Tests
```bash
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing
```

### Run End-to-End Tests (238 tests)
```bash
python -m pytest e2e_tests/ -v
# or
python e2e_tests/run_e2e.py
```

### Build & Validate Admin Dashboard
```bash
cd admin-dashboard
npm run lint
npm run build
npm test
```

### Run Dart Static Analysis & Tests
```bash
cd mobile
flutter analyze
flutter test
```

---

## 8. Documentation

- **[SETUP.md](SETUP.md)** — Complete new-PC installation guide (Docker, native, mobile, troubleshooting).
- **[TEST_READY.md](TEST_READY.md)** — End-to-end test coverage summary.
- **[defense_guide.html](defense_guide.html)** — Project defense and presentation guide.
- **عين_المنيا_دليل_الأسئلة_والأجوبة_الشامل.pdf** — Comprehensive Arabic Q&A guide.

---

## 9. License & Governance
Developed for El Minya Governorate, Egypt. Distributed under the [MIT License](LICENSE).

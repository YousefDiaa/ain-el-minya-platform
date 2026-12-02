# 🚀 Ain El Minya — Complete Setup Guide (New PC)

This guide lets you clone the project on a fresh computer and run the **same** stack:
FastAPI backend, PostGIS database, Redis, MinIO storage, arq worker, Next.js admin
dashboard, Nginx reverse proxy, and the Flutter mobile app.

> Repository: **https://github.com/YousefDiaa/ain-el-minya-platform**
>
> The real `.env` files are **not** committed. You create them from the provided
> `.example` templates. Never commit real API keys or passwords.

---

## 1. Prerequisites

| Tool | Recommended version | Needed for |
|---|---|---|
| Git | 2.40+ | Cloning the repository |
| Docker Desktop | 4.x+ (Docker Engine 24+) | One-command full stack |
| Python | 3.11 or 3.12 | Native backend / tests |
| Node.js | 20 LTS or 24 | Native admin dashboard |
| Flutter SDK | 3.16+ (Dart 3.2+) | Mobile app |
| Android Studio / Xcode | Current | Android / iOS emulator |

Docker is the easiest path. Native execution is useful for development and debugging.

---

## 2. Clone the repository

```bash
git clone https://github.com/YousefDiaa/ain-el-minya-platform.git
cd ain-el-minya-platform
```

Windows PowerShell:

```powershell
git clone https://github.com/YousefDiaa/ain-el-minya-platform.git
Set-Location ain-el-minya-platform
```

---

## 3. Option A — Run everything with Docker (recommended)

### 3.1 Create the environment files

The Compose stack reads three files. They are intentionally ignored by Git.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
Copy-Item backend\.env.example backend\.env
Copy-Item admin-dashboard\.env.local.example admin-dashboard\.env.local
```

**Linux / macOS**

```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp admin-dashboard/.env.local.example admin-dashboard/.env.local
```

The defaults are safe for local development. To use real AI/SMS services, edit
`backend/.env` and set `GEMINI_API_KEY`, `SMS_PROVIDER`, and `SMS_API_KEY`.
Leaving `GEMINI_API_KEY=mock-gemini-key` uses the built-in offline mock classifier.

### 3.2 Build and start

```bash
docker compose up -d --build
```

First build takes a few minutes. Check status:

```bash
docker compose ps
```

Wait until `ain_el_minya_db`, `ain_el_minya_redis`, `ain_el_minya_minio`, and
`ain_el_minya_backend` report `(healthy)`.

### 3.3 Open the services

| Service | URL |
|---|---|
| Admin dashboard (through Nginx) | http://localhost |
| Admin dashboard (direct) | http://localhost:3000 |
| API health | http://localhost:8000/health |
| API docs (Swagger) | http://localhost:8000/api/v1/docs |
| ReDoc | http://localhost:8000/api/v1/redoc |
| MinIO console | http://localhost:9001 |
| PostgreSQL | `localhost:5432` |
| Redis | `localhost:6379` |

MinIO default login: `minioadmin` / `minioadmin_secure_password_dev`.

### 3.4 Useful Docker commands

```bash
# Follow all logs
docker compose logs -f

# Follow backend / worker logs
docker compose logs -f backend
docker compose logs -f worker

# Restart one service after a code change
docker compose restart backend

# Rebuild after dependency or Dockerfile changes
docker compose up -d --build

# Stop without deleting data
docker compose down

# Stop and delete database/storage volumes (destructive)
docker compose down -v
```

Persistent volumes: `pgdata`, `redisdata`, `miniodata`.

### 3.5 Accessing the dashboard from another device on your LAN

`localhost` only works on the PC running the stack. To open the dashboard from
a phone, tablet, or another computer on the same Wi-Fi/LAN:

1. Find the server PC's LAN IP address:
   - Windows: `ipconfig` → IPv4 Address (for example `192.168.1.20`)
   - Linux/macOS: `ip addr` or `ifconfig`
2. Edit `admin-dashboard/.env.local`:

   ```dotenv
   NEXT_PUBLIC_API_URL=http://192.168.1.20:8000/api/v1
   ```

3. Add the dashboard origin to `CORS_ORIGINS` in `backend/.env`:

   ```dotenv
   CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000","http://192.168.1.20","http://192.168.1.20:3000"]
   ```

4. Rebuild the dashboard (Next.js public variables are baked in at build time):

   ```bash
   docker compose up -d --build dashboard
   ```

5. From the other device, open `http://192.168.1.20`.
6. Allow inbound TCP ports `80`, `3000`, and `8000` in the server firewall.

For native execution, restart `npm run dev` after changing `.env.local`.

---

## 4. Option B — Run natively (without Docker)

### 4.1 Backend API

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source .venv/bin/activate
```

Install dependencies and create the environment file:

```bash
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env        # Windows: Copy-Item .env.example .env
```

For a **zero-dependency local database**, edit `backend/.env` and set:

```dotenv
DATABASE_URL=sqlite+aiosqlite:///./ain_el_minya.db
```

> The example file points to PostgreSQL (`db:5432`) because that is what Docker
> Compose uses. For native execution without PostgreSQL, the SQLite URL above is
> the simplest option. The app creates and seeds the SQLite tables automatically.

If you are using PostgreSQL natively, change the host from `db` to `localhost`
in both `DATABASE_URL` and `DATABASE_URL_SYNC`, then run:

```bash
alembic upgrade head
```

Start the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- Health: http://localhost:8000/health
- Docs: http://localhost:8000/api/v1/docs

The background worker is optional for basic use. It needs Redis:

```bash
python -m app.worker.worker_settings
```

### 4.2 Admin dashboard

```bash
cd admin-dashboard
cp .env.local.example .env.local   # Windows: Copy-Item .env.local.example .env.local
npm install
npm run dev
```

Open http://localhost:3000.

The dashboard includes built-in demo fallback data, so it still renders if the
backend is offline or no admin JWT is stored in the browser.

### 4.3 Flutter mobile app

```bash
cd mobile
flutter pub get
flutter run
```

Default API URLs used by the app:

| Target | API base URL |
|---|---|
| Web / Windows | `http://localhost:8000/api/v1` |
| Android emulator | `http://10.0.2.2:8000/api/v1` |
| Physical phone | Your PC's LAN IP, for example `http://192.168.1.20:8000/api/v1` |

For a physical phone, start the backend on `0.0.0.0` and pass the URL explicitly:

```bash
flutter run --dart-define=API_BASE_URL=http://192.168.1.20:8000/api/v1
```

The phone and PC must be on the same Wi-Fi network, and Windows Firewall must
allow inbound TCP port `8000`.

---

## 5. Development login & seeded data

### Native SQLite mode

The backend automatically seeds:

- Report categories: water, garbage, road, lighting, other
- Five El Minya government authorities
- Super-admin account:
  - Phone: `01000000000`
  - Email: `admin@elminya.gov.eg`

OTP login flow:

1. `POST /api/v1/auth/request-otp` with `{"phone": "01000000000"}`
2. In development, the generated code is printed in the backend console.
3. The fixed development OTP `123456` is also accepted when `APP_ENV=development`.
4. `POST /api/v1/auth/verify-otp` with `{"phone": "01000000000", "code": "123456"}`.

The response contains `access_token` and `refresh_token`. To use the dashboard
with live API data, store the access token in the browser:

```js
localStorage.setItem("access_token", "<paste-access-token-here>");
```

### Docker / PostgreSQL mode

The Alembic migration seeds categories and authorities. The dashboard's demo
fallback keeps the UI populated even before an admin token is configured.

---

## 6. Running the tests

### Backend unit & integration tests

```bash
cd backend
pytest tests/ -v --cov=app --cov-report=term-missing
```

### End-to-end test suite (238 tests)

```bash
python -m pytest e2e_tests/ -v
# or
python e2e_tests/run_e2e.py
```

### Admin dashboard

```bash
cd admin-dashboard
npm run lint
npm run build
npm test
```

### Flutter

```bash
cd mobile
flutter analyze
flutter test
```

---

## 7. Project structure

```text
ain-el-minya-platform/
├── backend/                 FastAPI app, SQLAlchemy models, Alembic, arq worker, tests
├── admin-dashboard/         Next.js 14 App Router dashboard (Arabic RTL + English)
├── mobile/                  Flutter citizen app (Android, iOS, Web, Windows)
├── nginx/                   Reverse proxy configuration
├── e2e_tests/               Four-tier end-to-end test suite
├── docker-compose.yml       Eight-service production-like stack
├── .env.example             Master environment template
├── defense_guide.html       Project defense / presentation guide
├── TEST_READY.md            E2E coverage summary
└── README.md                Architecture and feature documentation
```

---

## 8. Troubleshooting

### `env file ... not found`

You skipped step 3.1. Create `.env`, `backend/.env`, and
`admin-dashboard/.env.local` from their `.example` files.

### Port already in use

Stop the conflicting process or change the host port in `docker-compose.yml`
(for example `"8001:8000"`). Also check that another PostgreSQL/Redis instance
is not already using `5432` / `6379`.

### Backend container restarts repeatedly

```bash
docker compose logs backend
```

Common causes: missing `backend/.env`, database not healthy yet, or an invalid
`DATABASE_URL`. The backend waits for the database healthcheck, but a custom
password mismatch between root `.env` and `backend/.env` will break the connection.

### Dashboard shows demo numbers instead of live data

This is expected until a valid admin JWT is stored in `localStorage`. See section 5.
Also confirm `NEXT_PUBLIC_API_URL` points to the backend.

### Mobile app cannot reach the backend

- Android emulator: use `10.0.2.2`, not `localhost`.
- Physical device: use the PC's LAN IP and `--dart-define=API_BASE_URL=...`.
- Allow port `8000` through the firewall.
- The backend must listen on `0.0.0.0`.

### Arabic text looks garbled in a terminal

The source files are UTF-8. Use Windows Terminal / PowerShell 7, or set the
console encoding:

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
```

---

## 9. Security checklist before production

- [ ] Replace `SECRET_KEY` and `WATERMARK_SECRET` with strong random values.
- [ ] Change all default database, MinIO, and Redis credentials.
- [ ] Set `APP_ENV=production` and `DEBUG=false`.
- [ ] Use a real `GEMINI_API_KEY` and SMS provider.
- [ ] Restrict `CORS_ORIGINS` and `ALLOWED_HOSTS` to your real domains.
- [ ] Enable HTTPS certificates in `nginx/conf.d/ain_el_minya.conf`.
- [ ] Never commit `.env` files, private keys, or production credentials.
- [ ] Rotate any key that was ever shared or committed by mistake.

---

## 10. License

MIT License. See [LICENSE](LICENSE).

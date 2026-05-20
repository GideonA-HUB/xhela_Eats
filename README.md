# DexiRush

Hyperlocal food & logistics platform — **Warri, Delta State, Nigeria**.

## Stack

| Layer | Tech |
|-------|------|
| API | Django 5 + DRF + JWT + Channels + Celery |
| DB | PostgreSQL (Railway) / SQLite (local dev) |
| Web | React + Vite + TypeScript + Tailwind |
| Images | Cloudinary |

## Project structure

```
DexiRush/
├── backend/          # Django API
├── apps/
│   ├── customer-web/     # :5173
│   ├── vendor-dashboard/ # :5174
│   ├── owner-dashboard/  # :5175
│   └── rider-mobile/     # :5176
└── shared/           # Design tokens
```

## Backend setup (Git Bash on Windows)

Use **forward slashes** — not `.\.venv\Scripts\...`

```bash
cd backend

# 1. Virtualenv (once)
python -m venv .venv

# 2. Install dependencies (once; may take several minutes on slow networks)
.venv/Scripts/python.exe -m pip install -r requirements.txt

# 3. Migrations (once, or after model changes)
.venv/Scripts/python.exe manage.py makemigrations core payments notifications
.venv/Scripts/python.exe manage.py migrate

# 4. Seed Warri demo data
.venv/Scripts/python.exe manage.py seed_warri

# 5. Run API (Daphne is installed — runserver supports WebSockets)
.venv/Scripts/python.exe manage.py runserver

# Optional: explicit ASGI server for production-like WebSockets
# .venv/Scripts/python.exe -m daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

### Phase 2 migrations (all should show `[X]`)

```bash
.venv/Scripts/python.exe manage.py showmigrations core payments notifications
# core.0002_sitesettings
# payments.0001_initial
# notifications.0002_devicetoken_max_retries
```

If `payments` shows **(no migrations)**, ensure `backend/apps/payments/migrations/__init__.py` exists, then run `migrate` again.

Or run steps 4–5 via:

```bash
bash scripts/setup-backend.sh
```

- API: http://localhost:8000  
- Admin: http://localhost:8000/admin  
- API docs: http://localhost:8000/api/docs/

### Demo accounts (after seed)

| Role | Phone | Password |
|------|-------|----------|
| Owner admin | 08000000001 | admin12345 |
| Customer | 08000000002 | customer123 |
| Rider | 08000000003 | rider12345 |
| Vendor | 08012345001 | vendor12345 |

## Frontend setup

```bash
cd apps/customer-web
cp .env.example .env
npm install
npm run dev
```

Repeat for `vendor-dashboard` (5174), `owner-dashboard` (5175), and `rider-mobile` (5176).

## Phase 2 features

- **Payments:** Paystack + Flutterwave initialize, webhooks, admin refunds (`POST /api/v1/admin/orders/<id>/refund/`)
- **Site settings:** Django Admin → Site settings (logo, favicon, PWA icons, Paystack public key, enable online payments)
- **Realtime:** WebSocket `ws://localhost:8000/ws/orders/?token=<JWT>` — customer track page + rider app
- **Owner ops:** Live rider map (`/admin/tracking/live/`), period reports (`/admin/analytics/report/?period=daily|weekly|monthly|annual`)
- **Rider app:** Online toggle, GPS pings, accept pickup, delivery status updates
- **Push / SMS:** Device token registration (`POST /devices/register/`), SMS retry queue (Celery)

### Phase 2 env (backend `.env`)

```
PAYSTACK_SECRET_KEY=sk_test_...
FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-...
```

Enable **Enable online payments** in Django Admin after keys are set.

### WebSocket URL (frontends)

Add to `apps/customer-web/.env` (and rider-mobile):

```
VITE_WS_URL=ws://localhost:8000
```

### Phase 2 smoke test

1. **Backend:** `manage.py check` → no issues; `GET http://localhost:8000/api/v1/site-settings/` → JSON.
2. **Customer:** Place COD order → **Orders** → **Live track** (green dot when API is running).
3. **Vendor** (`08012345001`): Accept → Preparing → Ready for pickup.
4. **Owner** (`08000000001`): Assign rider on ready order; check **Live map** and **daily/weekly** report tabs.
5. **Rider** (`08000000003` at :5176): Go online → accept pickup → mark delivered.
6. **Payments (optional):** Set `PAYSTACK_SECRET_KEY`, enable online payments in Admin → Site settings, choose Paystack at checkout.

## Docker (PostgreSQL + Redis)

```bash
cp .env.example .env
docker compose up -d db redis
# Set USE_SQLITE=false in .env, then migrate & seed
```

## Phase 1 features

- JWT auth (customer, vendor, rider, admin)
- Vendor onboarding & admin approval
- Menus, cart, checkout (COD)
- Order lifecycle + financial split
- WhatsApp/SMS notification skeleton (simulated when disabled)
- Vendor & owner dashboards
- Django Admin for all models

## Environment

Copy `.env.example` to `.env` in the repo root and in each frontend app.

# CampusBite

> Full-stack campus dining and canteen operations platform built with **FastAPI**, **React (TypeScript)**, **Supabase**, and **Razorpay**—featuring digital menus, cart & scheduled pickup ordering, cryptographic payment verification, and role-based kitchen/admin management.

[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=github-actions&logoColor=white)](.github/workflows/ci.yml)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-6.0-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)](https://vite.dev/)

---

## Overview

**CampusBite** is a multi-tier monorepo connecting university students, canteen staff, and campus administrators in a single streamlined workflow:

- **Students** browse live menus, filter by category or search, manage favourites, customize cart items, schedule pickup times, pay online via Razorpay, track real-time order status with pickup tokens, and rate completed orders.
- **Kitchen Staff** view incoming orders on a dedicated dashboard, toggle item availability in real time, and advance order statuses (`placed` → `confirmed` → `preparing` → `ready` → `picked_up`), automatically triggering student notifications.
- **Administrators** manage menu categories and items, oversee user accounts and active status, view analytics dashboards, and configure canteen-wide settings (e.g., accepting orders, Razorpay toggle).

---

## Architecture & Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS, Radix UI, TanStack Query, Zustand, React Router, Recharts, Axios, Sonner |
| **Backend** | FastAPI, Pydantic v2, SQLAlchemy, Alembic, PyJWT / python-jose, bcrypt, httpx |
| **Database & Auth** | Supabase (PostgreSQL), custom JWT access/refresh tokens + email verification & password reset flows |
| **Payments** | Razorpay (server-side order creation & HMAC-SHA256 cryptographic signature verification) |
| **Deployment** | Vercel (`vercel.json` routing `/api/*` to FastAPI serverless entrypoint and `/*` to static React SPA) |
| **CI & Testing** | GitHub Actions (5 parallel jobs), `pytest` + `pytest-xdist`, `Vitest` + React Testing Library, `oxlint`, `flake8` |

---

## Security & Engineering Highlights

- **Strict Client/DB Separation:** The React frontend communicates exclusively with FastAPI over `/api/*`; Supabase is accessed only server-side.
- **Cryptographic Payment Verification:** Razorpay orders are initialized server-side (`POST /api/payments/initiate`) and verified with constant-time `hmac.compare_digest` over `HMAC-SHA256(razorpay_order_id|razorpay_payment_id)` (`POST /api/payments/verify`) before marking an order `paid`.
- **Automatic Token Refresh:** Axios response interceptors transparently refresh expired access tokens using `refresh_token` and retry failed `401` requests.
- **Role-Based Access Control (RBAC):** FastAPI `require_role(...)` dependencies and React `RoleGuard` routes enforce `student`, `staff`, and `admin` boundaries.

---

## Repository Structure

```text
campusbite/
├── .github/workflows/ci.yml   # Parallel CI pipeline (tests, lint, typecheck, build)
├── backend/
│   ├── api/index.py           # FastAPI app & Vercel serverless entrypoint
│   ├── core/                  # Config, Supabase client, JWT/bcrypt security, RBAC deps
│   ├── routers/               # auth, menu, cart, orders, payments, favourites, ratings, notifications, users, settings
│   ├── schemas/               # Pydantic request/response models
│   ├── services/              # Outbound email service (Brevo)
│   └── tests/                 # Parallel pytest suite with in-memory Supabase test double
├── frontend/
│   ├── src/
│   │   ├── components/        # Shared layout, navbar, and Radix UI primitives
│   │   ├── lib/               # Axios API client, formatting & class utilities
│   │   ├── pages/             # Student, Staff, Admin, and Auth pages
│   │   ├── store/             # Zustand auth & cart stores
│   │   └── types/             # Shared TypeScript domain types
│   └── vitest.config.ts       # Vitest + jsdom configuration
├── run.sh                     # Concurrent local dev runner (backend :8000 + frontend :5173)
└── vercel.json                # Monorepo Vercel build & routing config
```

---

## Getting Started

### 1. Environment Configuration
Copy the example environment file and populate your credentials:

```bash
cp .env.example .env
```

Key variables used by the backend (`backend/core/config.py`):
- `SUPABASE_URL`, `SUPABASE_SECRET_KEY`
- `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS`
- `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`
- `FRONTEND_URL`, `ALLOWED_ORIGINS`
- `BREVO_API_KEY` (optional, for transactional emails)

### 2. Run Locally (Full Stack)

```bash
./run.sh
```

Or run each tier individually:

```bash
# Backend (http://localhost:8000)
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn api.index:app --reload --port 8000

# Frontend (http://localhost:5173)
cd frontend
npm install
npm run dev
```

---

## Running Tests & Quality Checks

All test suites are designed to run **offline and in parallel**:

```bash
# Backend tests (parallel via pytest-xdist)
cd backend
pip install -r requirements-dev.txt
pytest -n auto

# Backend lint & syntax check
python -m compileall -q api core routers schemas services tests
flake8 api core routers schemas services tests --count --select=E9,F63,F7,F82 --show-source --statistics

# Frontend tests, lint, typecheck & build
cd frontend
npm test          # Vitest (thread pool)
npm run lint      # oxlint
npm run build     # tsc -b && vite build
```

# campusbite — Campus food ordering and canteen operations monorepo

**Score:** 10 — Multi-tier dining monorepo coordinating FastAPI backend and React Vite frontend

## OVERVIEW
End-to-end campus dining platform connecting university students, canteen vendors, and campus administrators for digital menu browsing, table and takeaway orders, online payments, and kitchen status management.

## WHERE TO LOOK
| Task | Location | Notes |
|------|----------|-------|
| End-to-end plan | `DEVPLAN.md` | Multi-phase specifications, architecture, and database models |
| Full-stack runner | `run.sh` | Bash script launching backend (:8000) and frontend (:5173) |
| FastAPI backend | `backend/` | Python REST service, Supabase DB, Razorpay, Alembic migrations |
| React frontend | `frontend/` | React 18, Vite, Tailwind CSS, TanStack Query, Radix UI |
| Monorepo deployment | `vercel.json` | Routing rules and build commands for Vercel deployment |

## CONVENTIONS
- **Port Allocation**: FastAPI backend serves API requests on port 8000; Vite dev server runs on port 5173.
- **Environment Management**: Configuration resides in `.env` (mirrored from `.env.example`).
- **Payment Lifecycle**: Razorpay order initialization and cryptographic signature verification occur server-side.
- **Client Separation**: Frontend communicates with backend strictly via REST; never query Supabase directly from frontend.

## ANTI-PATTERNS (THIS PROJECT)
- **Direct Database Bypass**: Never perform client-side database writes bypassing FastAPI validation rules.
- **Unverified Payment Webhooks**: Never update order status to `PAID` without verifying the Razorpay payment signature.
- **Secret Exposure**: Do not commit secrets (`SUPABASE_SERVICE_ROLE_KEY`, `RAZORPAY_KEY_SECRET`) to source control.

## COMMANDS
```bash
./run.sh                                               # Launch backend and frontend concurrently
cd backend && uvicorn api.index:app --reload --port 8000 # Run backend individually
cd frontend && npm run dev                             # Run frontend Vite dev server on :5173
```

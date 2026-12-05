# backend — FastAPI backend service for campus dining operations

**Score:** 10 — Dedicated Python API backend with Supabase PostgreSQL, Razorpay, and JWT auth

## OVERVIEW
FastAPI service orchestrating campus food ordering, user authentication, menu catalog management, real-time kitchen order queues, and Razorpay payment order generation and cryptographic verification.

## WHERE TO LOOK
| Task | Location | Notes |
|------|----------|-------|
| FastAPI application entry | `api/index.py` | App factory, CORS configuration, and router aggregation |
| Security & application core | `core/` | JWT token decoding, password hashing, and config settings |
| API router endpoints | `routers/` | Sub-routers for `auth`, `menu`, `orders`, `payments`, `canteen` |
| Pydantic data schemas | `schemas/` | Request validation models and response serializers |
| External business services | `services/` | Razorpay order handling, email delivery, notifications |
| End-to-end integration test | `test_e2e.py` | Automated test suite validating critical ordering paths |

## CONVENTIONS
- **FastAPI Modern Patterns**: Dependency injection via `Depends` for authentication and database sessions.
- **Pydantic v2 Models**: All request bodies and response contracts strictly typed with Pydantic.
- **Async Operations**: Database querying with async support through `asyncpg` and Supabase Python SDK.
- **Entry Structure**: The entry point `api/index.py` is configured for both local Uvicorn and serverless deployment.

## ANTI-PATTERNS (THIS PROJECT)
- **Unverified Payments**: Never transition order states without cryptographic HMAC verification of `razorpay_signature`.
- **Hardcoded Secrets**: Never hardcode JWT secret keys, Razorpay secrets, or database URLs in code.
- **Synchronous Blocking**: Do not execute synchronous blocking network calls inside asynchronous route handlers.

## COMMANDS
```bash
# Start backend server with hot-reload on :8000
uvicorn api.index:app --reload --port 8000

# Run end-to-end integration test suite
python test_e2e.py

# Lint backend code with Flake8
flake8 .
```

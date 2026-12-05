import os
import sys
import uuid
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

# Ensure backend directory is on sys.path and required env vars exist before app import
BACKEND_DIR = str(Path(__file__).resolve().parent.parent)
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault("SUPABASE_URL", "https://test.supabase.co")
os.environ.setdefault("SUPABASE_SECRET_KEY", "test-supabase-secret-key")
os.environ.setdefault("SECRET_KEY", "test-jwt-secret-key-for-ci-only")
os.environ.setdefault("RAZORPAY_KEY_ID", "rzp_test_123456")
os.environ.setdefault("RAZORPAY_KEY_SECRET", "rzp_test_secret_abcdef")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:5173")

import pytest
from fastapi.testclient import TestClient

from api.index import app
import core.database as core_database
import core.dependencies as core_dependencies
import core.utils as core_utils
from core.security import create_access_token, hash_password
from routers import (
    auth as auth_router,
    cart as cart_router,
    favourites as favourites_router,
    menu as menu_router,
    notifications as notifications_router,
    orders as orders_router,
    payments as payments_router,
    ratings as ratings_router,
    settings as settings_router,
    users as users_router,
)


class FakeQuery:
    """In-memory query builder mimicking the Supabase PostgREST client."""

    def __init__(self, db: "FakeSupabase", table_name: str):
        self.db = db
        self.table_name = table_name
        self._op = "select"
        self._select_expr = "*"
        self._payload = None
        self._filters: list[tuple[str, str, object]] = []
        self._order_by: tuple[str, bool] | None = None
        self._limit: int | None = None

    def select(self, columns: str = "*"):
        self._op = "select"
        self._select_expr = columns
        return self

    def insert(self, data):
        self._op = "insert"
        self._payload = data
        return self

    def update(self, data: dict):
        self._op = "update"
        self._payload = data
        return self

    def delete(self):
        self._op = "delete"
        return self

    def eq(self, column: str, value):
        self._filters.append(("eq", column, value))
        return self

    def ilike(self, column: str, pattern: str):
        self._filters.append(("ilike", column, pattern))
        return self

    def order(self, column: str, desc: bool = False):
        self._order_by = (column, desc)
        return self

    def limit(self, count: int):
        self._limit = count
        return self

    def _matches(self, row: dict) -> bool:
        for op, col, val in self._filters:
            cell = row.get(col)
            if op == "eq":
                if str(cell) != str(val) if isinstance(val, str) and cell is not None else cell != val:
                    if cell != val:
                        return False
            elif op == "ilike":
                needle = str(val).strip("%").lower()
                if needle not in str(cell or "").lower():
                    return False
        return True

    def _hydrate(self, row: dict) -> dict:
        item = deepcopy(row)
        expr = self._select_expr
        if self.table_name == "carts" and "cart_items" in expr:
            cart_items = [
                deepcopy(ci) for ci in self.db.tables["cart_items"] if ci["cart_id"] == item["id"]
            ]
            if "menu_items" in expr:
                for ci in cart_items:
                    menu = next(
                        (m for m in self.db.tables["menu_items"] if m["id"] == ci["menu_item_id"]),
                        None,
                    )
                    ci["menu_items"] = deepcopy(menu)
            item["cart_items"] = cart_items
        elif self.table_name == "orders" and "order_items" in expr:
            item["order_items"] = [
                deepcopy(oi) for oi in self.db.tables["order_items"] if oi["order_id"] == item["id"]
            ]
        elif self.table_name == "favourites" and "menu_items" in expr:
            menu = next(
                (m for m in self.db.tables["menu_items"] if m["id"] == item["menu_item_id"]),
                None,
            )
            item["menu_items"] = deepcopy(menu)
        return item

    def _apply_defaults(self, row: dict) -> dict:
        record = deepcopy(row)
        now = datetime.now(timezone.utc).isoformat()
        if self.table_name == "canteen_settings":
            record.setdefault("id", 1)
            record.setdefault("updated_at", now)
        else:
            record.setdefault("id", str(uuid.uuid4()))
        record.setdefault("created_at", now)
        if self.table_name == "orders":
            record.setdefault("status", "placed")
            record.setdefault("payment_status", "pending")
        elif self.table_name == "notifications":
            record.setdefault("is_read", False)
        elif self.table_name == "menu_items":
            record.setdefault("is_available", True)
        elif self.table_name == "categories":
            record.setdefault("sort_order", 0)
        return record

    def execute(self):
        rows = self.db.tables.setdefault(self.table_name, [])

        if self._op == "select":
            matched = [self._hydrate(r) for r in rows if self._matches(r)]
            if self._order_by:
                col, desc = self._order_by
                matched.sort(key=lambda r: (r.get(col) is None, r.get(col)), reverse=desc)
            if self._limit is not None:
                matched = matched[: self._limit]
            return SimpleNamespace(data=matched)

        if self._op == "insert":
            items = self._payload if isinstance(self._payload, list) else [self._payload]
            inserted = []
            for item in items:
                rec = self._apply_defaults(item)
                rows.append(rec)
                inserted.append(deepcopy(rec))
            return SimpleNamespace(data=inserted)

        if self._op == "update":
            updated = []
            for row in rows:
                if self._matches(row):
                    row.update(deepcopy(self._payload))
                    updated.append(deepcopy(row))
            return SimpleNamespace(data=updated)

        if self._op == "delete":
            kept = []
            deleted = []
            for row in rows:
                if self._matches(row):
                    deleted.append(deepcopy(row))
                else:
                    kept.append(row)
            self.db.tables[self.table_name] = kept
            return SimpleNamespace(data=deleted)

        return SimpleNamespace(data=[])


class FakeSupabase:
    """In-memory Supabase replacement for isolated parallel tests."""

    def __init__(self):
        self.tables: dict[str, list[dict]] = {
            "users": [],
            "categories": [],
            "menu_items": [],
            "carts": [],
            "cart_items": [],
            "orders": [],
            "order_items": [],
            "favourites": [],
            "ratings": [],
            "notifications": [],
            "canteen_settings": [],
        }

    def table(self, table_name: str) -> FakeQuery:
        return FakeQuery(self, table_name)


@pytest.fixture()
def fake_db(monkeypatch):
    db = FakeSupabase()
    modules = [
        core_database,
        core_dependencies,
        core_utils,
        auth_router,
        menu_router,
        cart_router,
        orders_router,
        payments_router,
        favourites_router,
        ratings_router,
        notifications_router,
        users_router,
        settings_router,
    ]
    for mod in modules:
        monkeypatch.setattr(mod, "supabase", db)

    # Mock outbound email calls
    monkeypatch.setattr(auth_router, "send_magic_link_email", AsyncMock(return_value=None))
    monkeypatch.setattr(auth_router, "send_password_reset_email", AsyncMock(return_value=None))
    return db


@pytest.fixture()
def client(fake_db):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def student_user(fake_db):
    user = {
        "id": "student-1",
        "email": "student@campus.edu",
        "hashed_password": hash_password("password123"),
        "name": "Alice Student",
        "student_id": "STU001",
        "department": "CSE",
        "role": "student",
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    fake_db.tables["users"].append(user)
    return user


@pytest.fixture()
def staff_user(fake_db):
    user = {
        "id": "staff-1",
        "email": "staff@campus.edu",
        "hashed_password": hash_password("password123"),
        "name": "Bob Staff",
        "student_id": None,
        "department": "Kitchen",
        "role": "staff",
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    fake_db.tables["users"].append(user)
    return user


@pytest.fixture()
def admin_user(fake_db):
    user = {
        "id": "admin-1",
        "email": "admin@campus.edu",
        "hashed_password": hash_password("password123"),
        "name": "Carol Admin",
        "student_id": None,
        "department": "Administration",
        "role": "admin",
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    fake_db.tables["users"].append(user)
    return user


@pytest.fixture()
def auth_headers(student_user):
    token = create_access_token(student_user["id"], student_user["role"])
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def staff_headers(staff_user):
    token = create_access_token(staff_user["id"], staff_user["role"])
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def admin_headers(admin_user):
    token = create_access_token(admin_user["id"], admin_user["role"])
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def seeded_menu(fake_db):
    cat = {"id": "cat-1", "name": "Snacks", "description": "Quick bites", "sort_order": 1}
    item1 = {
        "id": "item-1",
        "category_id": "cat-1",
        "name": "Masala Dosa",
        "description": "Crispy dosa with chutney",
        "price": 6000,
        "image_url": None,
        "is_available": True,
        "available_from": "08:00:00",
        "available_until": "21:00:00",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    item2 = {
        "id": "item-2",
        "category_id": "cat-1",
        "name": "Cold Coffee",
        "description": "Chilled espresso blend",
        "price": 4500,
        "image_url": None,
        "is_available": False,
        "available_from": None,
        "available_until": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    fake_db.tables["categories"].append(cat)
    fake_db.tables["menu_items"].extend([item1, item2])
    return {"category": cat, "available_item": item1, "unavailable_item": item2}

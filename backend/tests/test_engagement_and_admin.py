from datetime import datetime, timezone


def test_favourites_flow(client, seeded_menu, auth_headers):
    assert client.post("/api/favourites/missing-id", headers=auth_headers).status_code == 404

    add = client.post("/api/favourites/item-1", headers=auth_headers)
    assert add.status_code == 201

    # Idempotent add
    dup = client.post("/api/favourites/item-1", headers=auth_headers)
    assert dup.status_code == 201
    assert "Already" in dup.json()["message"]

    favs = client.get("/api/favourites", headers=auth_headers)
    assert favs.status_code == 200
    assert len(favs.json()) == 1

    rem = client.delete("/api/favourites/item-1", headers=auth_headers)
    assert rem.status_code == 204
    assert client.get("/api/favourites", headers=auth_headers).json() == []


def test_ratings_flow(client, fake_db, seeded_menu, student_user, auth_headers):
    fake_db.tables["orders"].append(
        {
            "id": "ord-rate-1",
            "user_id": student_user["id"],
            "pickup_token": "TOK111",
            "status": "picked_up",
            "total": 6000,
            "payment_status": "paid",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    )
    fake_db.tables["order_items"].append(
        {
            "id": "oi-1",
            "order_id": "ord-rate-1",
            "menu_item_id": "item-1",
            "name": "Masala Dosa",
            "quantity": 1,
            "unit_price": 6000,
        }
    )

    resp = client.post(
        "/api/ratings",
        headers=auth_headers,
        json={"order_id": "ord-rate-1", "menu_item_id": "item-1", "rating": 5, "review": "Awesome!"},
    )
    assert resp.status_code == 201
    assert resp.json()["rating"] == 5

    item_ratings = client.get("/api/ratings/item/item-1")
    assert item_ratings.status_code == 200
    assert len(item_ratings.json()) == 1


def test_notifications_flow(client, fake_db, student_user, staff_user, auth_headers, staff_headers):
    fake_db.tables["notifications"].extend(
        [
            {
                "id": "notif-1",
                "user_id": student_user["id"],
                "title": "Order Ready",
                "body": "Pick up at counter",
                "is_read": False,
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
            {
                "id": "notif-2",
                "user_id": staff_user["id"],
                "title": "Staff Alert",
                "body": "Other user",
                "is_read": False,
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
        ]
    )

    lst = client.get("/api/notifications", headers=auth_headers)
    assert lst.status_code == 200
    assert len(lst.json()) == 1

    # Cannot mark another user's notification read
    assert client.patch("/api/notifications/notif-2/read", headers=auth_headers).status_code == 403

    read_one = client.patch("/api/notifications/notif-1/read", headers=auth_headers)
    assert read_one.status_code == 200
    assert read_one.json()["is_read"] is True

    read_all = client.patch("/api/notifications/read-all", headers=auth_headers)
    assert read_all.status_code == 200


def test_admin_users_and_settings(client, student_user, auth_headers, admin_headers):
    assert client.get("/api/users", headers=auth_headers).status_code == 403

    users = client.get("/api/users", headers=admin_headers)
    assert users.status_code == 200
    assert len(users.json()) >= 2

    upd = client.patch(
        f"/api/users/{student_user['id']}/status",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert upd.status_code == 200
    assert upd.json()["is_active"] is False

    # Suspended user cannot access protected endpoints
    assert client.get("/api/settings", headers=auth_headers).status_code == 401

    # Re-activate user and verify settings auto-initialize and admin can update
    client.patch(
        f"/api/users/{student_user['id']}/status",
        headers=admin_headers,
        json={"is_active": True},
    )
    settings_get = client.get("/api/settings", headers=auth_headers)
    assert settings_get.status_code == 200
    assert settings_get.json()["is_accepting_orders"] is True

    assert (
        client.patch(
            "/api/settings",
            headers=auth_headers,
            json={"is_accepting_orders": False},
        ).status_code
        == 403
    )

    settings_patch = client.patch(
        "/api/settings",
        headers=admin_headers,
        json={"is_accepting_orders": False},
    )
    assert settings_patch.status_code == 200
    assert settings_patch.json()["is_accepting_orders"] is False

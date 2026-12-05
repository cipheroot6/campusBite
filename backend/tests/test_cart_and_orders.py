from datetime import datetime, timezone


def test_cart_lifecycle(client, seeded_menu, auth_headers):
    # Empty cart created on demand
    cart = client.get("/api/cart", headers=auth_headers)
    assert cart.status_code == 200
    assert cart.json()["cart_items"] == []

    # Unavailable item rejected
    unavail = client.post(
        "/api/cart/items",
        headers=auth_headers,
        json={"menu_item_id": "item-2", "quantity": 1},
    )
    assert unavail.status_code == 404

    # Add available item twice -> quantity merges
    add1 = client.post(
        "/api/cart/items",
        headers=auth_headers,
        json={"menu_item_id": "item-1", "quantity": 2, "special_instructions": "Extra chutney"},
    )
    assert add1.status_code == 201
    assert add1.json()["cart_items"][0]["quantity"] == 2

    add2 = client.post(
        "/api/cart/items",
        headers=auth_headers,
        json={"menu_item_id": "item-1", "quantity": 1},
    )
    assert add2.status_code == 201
    assert add2.json()["cart_items"][0]["quantity"] == 3
    cart_item_id = add2.json()["cart_items"][0]["id"]

    # Update quantity
    upd = client.patch(
        f"/api/cart/items/{cart_item_id}",
        headers=auth_headers,
        json={"quantity": 4},
    )
    assert upd.status_code == 200
    assert upd.json()["cart_items"][0]["quantity"] == 4

    # Remove item & clear cart
    rem = client.delete(f"/api/cart/items/{cart_item_id}", headers=auth_headers)
    assert rem.status_code == 200
    assert rem.json()["cart_items"] == []

    assert client.delete("/api/cart", headers=auth_headers).status_code == 204


def test_order_placement_status_notification_and_cancel(
    client, fake_db, seeded_menu, student_user, auth_headers, staff_headers
):
    # Empty cart cannot place order
    assert client.post("/api/orders", headers=auth_headers).status_code == 400

    # Add item and place order
    client.post(
        "/api/cart/items",
        headers=auth_headers,
        json={"menu_item_id": "item-1", "quantity": 2},
    )
    order_resp = client.post("/api/orders", headers=auth_headers)
    assert order_resp.status_code == 201
    order = order_resp.json()
    assert order["total"] == 12000
    assert order["status"] == "placed"
    assert len(order["order_items"]) == 1

    # Cart cleared after placing order
    assert client.get("/api/cart", headers=auth_headers).json()["cart_items"] == []

    # Schedule pickup
    pickup_time = datetime.now(timezone.utc).isoformat()
    sched = client.patch(
        f"/api/orders/{order['id']}/schedule",
        headers=auth_headers,
        json={"pickup_at": pickup_time},
    )
    assert sched.status_code == 200
    assert sched.json()["scheduled_pickup_at"] is not None

    # Student cannot update status
    assert (
        client.patch(
            f"/api/orders/{order['id']}/status",
            headers=auth_headers,
            json={"status": "confirmed"},
        ).status_code
        == 403
    )

    # Staff updates status -> creates notification
    upd = client.patch(
        f"/api/orders/{order['id']}/status",
        headers=staff_headers,
        json={"status": "confirmed"},
    )
    assert upd.status_code == 200
    assert upd.json()["status"] == "confirmed"
    assert len(fake_db.tables["notifications"]) == 1

    # Student cancels while confirmed
    cancelled = client.patch(f"/api/orders/{order['id']}/cancel", headers=auth_headers)
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"

    # Cannot cancel again
    assert client.patch(f"/api/orders/{order['id']}/cancel", headers=auth_headers).status_code == 400

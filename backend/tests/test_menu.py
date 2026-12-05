def test_public_menu_listing_and_filtering(client, seeded_menu):
    cats = client.get("/api/menu/categories")
    assert cats.status_code == 200
    assert len(cats.json()) == 1

    items = client.get("/api/menu/items")
    assert items.status_code == 200
    assert len(items.json()) == 2

    filtered = client.get("/api/menu/items?search=dosa")
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1
    assert filtered.json()[0]["name"] == "Masala Dosa"

    single = client.get("/api/menu/items/item-1")
    assert single.status_code == 200
    assert single.json()["price"] == 6000

    missing = client.get("/api/menu/items/nonexistent")
    assert missing.status_code == 404


def test_admin_category_and_item_crud(client, auth_headers, admin_headers):
    # Student forbidden
    forbidden = client.post(
        "/api/menu/categories",
        headers=auth_headers,
        json={"name": "Beverages", "sort_order": 2},
    )
    assert forbidden.status_code == 403

    # Admin creates category
    cat = client.post(
        "/api/menu/categories",
        headers=admin_headers,
        json={"name": "Beverages", "description": "Drinks", "sort_order": 2},
    )
    assert cat.status_code == 201
    cat_id = cat.json()["id"]

    # Admin updates & deletes category
    upd = client.patch(
        f"/api/menu/categories/{cat_id}",
        headers=admin_headers,
        json={"name": "Hot Beverages", "sort_order": 3},
    )
    assert upd.status_code == 200
    assert upd.json()["name"] == "Hot Beverages"

    # Admin creates, updates, deletes menu item
    item = client.post(
        "/api/menu/items",
        headers=admin_headers,
        json={"category_id": cat_id, "name": "Masala Chai", "price": 2000},
    )
    assert item.status_code == 201
    item_id = item.json()["id"]

    upd_item = client.patch(
        f"/api/menu/items/{item_id}",
        headers=admin_headers,
        json={"price": 2500},
    )
    assert upd_item.status_code == 200
    assert upd_item.json()["price"] == 2500

    del_item = client.delete(f"/api/menu/items/{item_id}", headers=admin_headers)
    assert del_item.status_code == 204

    del_cat = client.delete(f"/api/menu/categories/{cat_id}", headers=admin_headers)
    assert del_cat.status_code == 204


def test_staff_can_toggle_availability(client, seeded_menu, auth_headers, staff_headers):
    assert client.patch("/api/menu/items/item-1/toggle", headers=auth_headers).status_code == 403

    toggled = client.patch("/api/menu/items/item-1/toggle", headers=staff_headers)
    assert toggled.status_code == 200
    assert toggled.json()["is_available"] is False

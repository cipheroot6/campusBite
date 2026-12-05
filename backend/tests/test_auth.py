from core.security import create_password_reset_token, create_verification_token


def test_register_verify_and_login_flow(client, fake_db):
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "new@campus.edu",
            "password": "password123",
            "name": "New Student",
            "student_id": "STU999",
            "department": "ECE",
        },
    )
    assert reg.status_code == 201
    assert "Verification email sent" in reg.json()["message"]

    # Duplicate email rejected
    dup = client.post(
        "/api/auth/register",
        json={"email": "new@campus.edu", "password": "password123", "name": "Dup"},
    )
    assert dup.status_code == 400

    # Login before verification blocked
    unverified = client.post(
        "/api/auth/login",
        json={"email": "new@campus.edu", "password": "password123"},
    )
    assert unverified.status_code == 403

    # Verify email activates user and returns tokens
    user_id = fake_db.tables["users"][0]["id"]
    token = create_verification_token(user_id)
    verified = client.post("/api/auth/verify-email", json={"token": token})
    assert verified.status_code == 200
    tokens = verified.json()
    assert "access_token" in tokens and "refresh_token" in tokens

    # Login succeeds now
    login = client.post(
        "/api/auth/login",
        json={"email": "new@campus.edu", "password": "password123"},
    )
    assert login.status_code == 200


def test_login_invalid_credentials(client, student_user):
    resp = client.post(
        "/api/auth/login",
        json={"email": student_user["email"], "password": "wrong-password"},
    )
    assert resp.status_code == 401


def test_me_refresh_and_change_password(client, student_user, auth_headers):
    me = client.get("/api/auth/me", headers=auth_headers)
    assert me.status_code == 200
    assert me.json()["email"] == student_user["email"]

    updated = client.patch(
        "/api/auth/me",
        headers=auth_headers,
        json={"name": "Alice Updated", "department": "AI"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Alice Updated"

    # Change password
    chg = client.post(
        "/api/auth/change-password",
        headers=auth_headers,
        json={"old_password": "password123", "new_password": "newpassword123"},
    )
    assert chg.status_code == 200

    login_new = client.post(
        "/api/auth/login",
        json={"email": student_user["email"], "password": "newpassword123"},
    )
    assert login_new.status_code == 200
    refresh_token = login_new.json()["refresh_token"]

    refreshed = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    assert refreshed.status_code == 200
    assert "access_token" in refreshed.json()


def test_forgot_and_reset_password(client, student_user):
    forgot = client.post("/api/auth/forgot-password", json={"email": student_user["email"]})
    assert forgot.status_code == 200

    reset_token = create_password_reset_token(student_user["id"])
    reset = client.post(
        "/api/auth/reset-password",
        json={"token": reset_token, "new_password": "resetpass123"},
    )
    assert reset.status_code == 200

    login = client.post(
        "/api/auth/login",
        json={"email": student_user["email"], "password": "resetpass123"},
    )
    assert login.status_code == 200


def test_unauthenticated_me_rejected(client):
    resp = client.get("/api/auth/me")
    assert resp.status_code in (401, 403)

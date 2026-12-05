from core.security import (
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    create_verification_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_password_hashing_and_verification():
    hashed = hash_password("supersecret123")
    assert hashed != "supersecret123"
    assert verify_password("supersecret123", hashed) is True
    assert verify_password("wrongpassword", hashed) is False
    assert verify_password("anything", "not-a-valid-bcrypt-hash") is False


def test_password_truncates_over_72_bytes():
    long_pw = "a" * 80
    hashed = hash_password(long_pw)
    assert verify_password("a" * 72, hashed) is True


def test_jwt_tokens_roundtrip():
    access = create_access_token("u-1", "student")
    refresh = create_refresh_token("u-1")
    verify = create_verification_token("u-1")
    reset = create_password_reset_token("u-1")

    assert decode_token(access)["sub"] == "u-1"
    assert decode_token(access)["role"] == "student"
    assert decode_token(refresh)["type"] == "refresh"
    assert decode_token(verify)["type"] == "verify_email"
    assert decode_token(reset)["type"] == "reset_password"
    assert decode_token("invalid.jwt.token") is None

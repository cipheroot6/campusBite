import hashlib
import hmac
from datetime import datetime, timezone
from types import SimpleNamespace

from core.config import settings
from routers import payments as payments_router


def test_initiate_and_verify_razorpay_payment(client, fake_db, student_user, auth_headers, monkeypatch):
    order = {
        "id": "order-pay-1",
        "user_id": student_user["id"],
        "pickup_token": "ABC123",
        "status": "placed",
        "total": 12000,
        "payment_status": "pending",
        "razorpay_order_id": None,
        "razorpay_payment_id": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    fake_db.tables["orders"].append(order)

    fake_rz_client = SimpleNamespace(
        order=SimpleNamespace(create=lambda payload: {"id": "rzp_order_999", "amount": payload["amount"]})
    )
    monkeypatch.setattr(payments_router, "get_razorpay_client", lambda: fake_rz_client)

    init_resp = client.post(
        "/api/payments/initiate",
        headers=auth_headers,
        json={"order_id": "order-pay-1"},
    )
    assert init_resp.status_code == 200
    data = init_resp.json()
    assert data["razorpay_order_id"] == "rzp_order_999"
    assert data["amount"] == 12000

    # Invalid signature rejected with 400
    bad_verify = client.post(
        "/api/payments/verify",
        headers=auth_headers,
        json={
            "razorpay_order_id": "rzp_order_999",
            "razorpay_payment_id": "pay_123",
            "razorpay_signature": "tampered-signature",
        },
    )
    assert bad_verify.status_code == 400

    # Valid HMAC-SHA256 signature succeeds and marks order paid
    payload = "rzp_order_999|pay_123"
    valid_sig = hmac.new(
        settings.razorpay_key_secret.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    good_verify = client.post(
        "/api/payments/verify",
        headers=auth_headers,
        json={
            "razorpay_order_id": "rzp_order_999",
            "razorpay_payment_id": "pay_123",
            "razorpay_signature": valid_sig,
        },
    )
    assert good_verify.status_code == 200
    assert fake_db.tables["orders"][0]["payment_status"] == "paid"
    assert fake_db.tables["orders"][0]["razorpay_payment_id"] == "pay_123"

    # Re-initiating payment for already paid order rejected
    reinit = client.post(
        "/api/payments/initiate",
        headers=auth_headers,
        json={"order_id": "order-pay-1"},
    )
    assert reinit.status_code == 400

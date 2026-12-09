import hashlib
import hmac
import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_signed_remotepay_event_contract_accepts_valid_and_rejects_tampering():
    script = r"""
import hashlib
import hmac
import json
import os
from fastapi.testclient import TestClient
import api

api.ENVIRONMENT = "production"
os.environ["REMOTEPAY_WEBHOOK_SECRET"] = "shared-test-secret"
api.repo.get_payment = lambda payment_id: {
    "payment_id": payment_id,
    "order_id": "ord_123",
    "amount_minor": 2599,
    "currency": "ZAR",
}
api.repo.apply_payment_webhook = lambda payment_id, **kwargs: {
    "status": kwargs["status"],
    "idempotent": False,
    "order": {"order_id": kwargs["expected_order_id"]},
}
client = TestClient(api.app)
payload = {
    "event_id": "evt_123",
    "event_type": "payment.paid",
    "payment_id": "pay_123",
    "transaction_id": "txn_123",
    "merchant_id": "merchant_shop_1",
    "brand_id": "ubernie",
    "source_system": "c6_web_department",
    "order_id": "ord_123",
    "status": "paid",
    "amount_minor": 2599,
    "currency": "ZAR",
    "occurred_at": "2026-12-09T12:00:00+00:00",
    "provider_reference": "sb_123",
}
raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
signature = hmac.new(b"shared-test-secret", raw, hashlib.sha256).hexdigest()
headers = {
    "Content-Type": "application/json",
    "X-RemotePay-Event-Id": "evt_123",
    "X-RemotePay-Signature": signature,
}
valid = client.post("/api/webhooks/remotepay", content=raw, headers=headers)
assert valid.status_code == 200, valid.text
assert valid.json()["status"] == "paid"

tampered = dict(payload)
tampered["amount_minor"] = 1
tampered_raw = json.dumps(tampered, sort_keys=True, separators=(",", ":")).encode()
invalid_signature = client.post("/api/webhooks/remotepay", content=tampered_raw, headers=headers)
assert invalid_signature.status_code == 401, invalid_signature.text

mismatched_headers = dict(headers)
mismatched_headers["X-RemotePay-Event-Id"] = "evt_other"
mismatch = client.post("/api/webhooks/remotepay", content=raw, headers=mismatched_headers)
assert mismatch.status_code == 400, mismatch.text
"""
    env = os.environ.copy()
    env["ENVIRONMENT"] = "development"
    env["DATABASE_URL"] = "sqlite:///:memory:"
    env["REMOTEPAY_MODE"] = "mock"
    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr

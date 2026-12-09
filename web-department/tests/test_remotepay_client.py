import pytest

from integration import remotepay_client
from integration.remotepay_client import RemotePayClient, RemotePayError


class FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {
            "payment_id": "pay_test",
            "transaction_id": "txn_test",
            "payment_url": "https://checkout.example.test/pay",
            "status": "pending",
            "currency": "ZAR",
            "amount_minor": 12500,
        }


class FakeHttpClient:
    calls = []

    def __init__(self, timeout):
        self.timeout = timeout

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def post(self, url, *, json, headers):
        self.calls.append({"url": url, "json": json, "headers": headers})
        return FakeResponse()


def test_payment_links_request_uses_remote_pay_server_api_key(monkeypatch):
    FakeHttpClient.calls = []
    monkeypatch.setenv("REMOTEPAY_API_KEY", "server-only-test-key")
    monkeypatch.setattr(remotepay_client.httpx, "Client", FakeHttpClient)

    result = RemotePayClient(
        base_url="https://api.remote-pay.test",
        mode="live",
    ).create_payment(
        amount_minor=12500,
        description="Test order",
        merchant_id="merchant_test",
        idempotency_key="idem_test",
    )

    assert result["payment_id"] == "pay_test"
    assert len(FakeHttpClient.calls) == 1
    call = FakeHttpClient.calls[0]
    assert call["url"] == "https://api.remote-pay.test/api/v1/payment-links"
    assert call["headers"] == {"Authorization": "Bearer server-only-test-key"}
    assert call["json"]["amount_minor"] == 12500
    assert call["json"]["currency"] == "ZAR"


def test_payment_links_request_fails_closed_without_api_key(monkeypatch):
    monkeypatch.delenv("REMOTEPAY_API_KEY", raising=False)
    monkeypatch.setattr(
        remotepay_client.httpx,
        "Client",
        lambda **kwargs: pytest.fail("HTTP client must not be created without API credentials"),
    )

    client = RemotePayClient(base_url="https://api.remote-pay.test", mode="live")
    with pytest.raises(RemotePayError, match="REMOTEPAY_API_KEY is required"):
        client.create_payment(
            amount_minor=12500,
            description="Test order",
            merchant_id="merchant_test",
            idempotency_key="idem_test",
        )

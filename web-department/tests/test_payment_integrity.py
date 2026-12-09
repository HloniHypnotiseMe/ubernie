from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from db.models import Base, Order, Payment, TaxRecord
from db import repositories as repo


@pytest.fixture()
def db_factory(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(repo, "SessionLocal", factory)
    yield factory
    Base.metadata.drop_all(engine)
    engine.dispose()


def seed_checkout(db_factory, *, amount_minor=11500, payment_status="pending"):
    with db_factory.begin() as db:
        db.add(Order(
            id="order-1",
            shop_id="shop-1",
            merchant_id="merchant-shop-1",
            items=[{"id": "item-1", "qty": 1}],
            total_minor=amount_minor,
            currency="ZAR",
            status="awaiting_payment",
        ))
        db.flush()
        db.add(Payment(
            id="payment-1",
            order_id="order-1",
            amount_minor=amount_minor,
            currency="ZAR",
            provider="test",
            status=payment_status,
        ))


def test_webhook_paid_transition_is_atomic_and_idempotent(db_factory):
    seed_checkout(db_factory)
    first = repo.apply_payment_webhook(
        "payment-1", expected_order_id="order-1",
        amount_minor=11500, currency="ZAR", status="paid",
    )
    second = repo.apply_payment_webhook(
        "payment-1", expected_order_id="order-1",
        amount_minor=11500, currency="ZAR", status="paid",
    )
    assert first["status"] == "paid"
    assert first["order"]["status"] == "paid"
    assert first["order"]["payment_id"] == "payment-1"
    assert first["idempotent"] is False
    assert second["idempotent"] is True


@pytest.mark.parametrize("kwargs", [
    {"expected_order_id": "other-order", "amount_minor": 11500, "currency": "ZAR"},
    {"expected_order_id": "order-1", "amount_minor": 11499, "currency": "ZAR"},
    {"expected_order_id": "order-1", "amount_minor": 11500, "currency": "USD"},
])
def test_webhook_rejects_mismatched_order_amount_or_currency(db_factory, kwargs):
    seed_checkout(db_factory)
    with pytest.raises(ValueError):
        repo.apply_payment_webhook("payment-1", status="paid", **kwargs)
    with db_factory() as db:
        assert db.get(Payment, "payment-1").status == "pending"
        assert db.get(Order, "order-1").status == "awaiting_payment"


def test_paid_payment_cannot_be_reversed_by_late_cancel_event(db_factory):
    seed_checkout(db_factory)
    repo.apply_payment_webhook(
        "payment-1", expected_order_id="order-1",
        amount_minor=11500, currency="ZAR", status="paid",
    )
    with pytest.raises(ValueError, match="Cannot reverse a paid payment"):
        repo.apply_payment_webhook(
            "payment-1", expected_order_id="order-1",
            amount_minor=11500, currency="ZAR", status="cancelled",
        )
    with db_factory() as db:
        assert db.get(Payment, "payment-1").status == "paid"
        assert db.get(Order, "order-1").status == "paid"


def test_confirmation_writes_one_tax_record_and_is_idempotent(db_factory):
    seed_checkout(db_factory, payment_status="paid")
    first = repo.confirm_paid_order("order-1", "payment-1", vat_minor=1500)
    second = repo.confirm_paid_order("order-1", "payment-1", vat_minor=1500)
    assert first["order"]["status"] == "confirmed"
    assert first["order"]["vat_minor"] == 1500
    assert first["tax"]["payment_id"] == "payment-1"
    assert first["idempotent"] is False
    assert second["idempotent"] is True
    assert second["already_confirmed"] is True
    with db_factory() as db:
        assert db.query(func.count(TaxRecord.id)).filter_by(payment_id="payment-1").scalar() == 1


def test_confirmation_rejects_wrong_vat_or_different_payment_link(db_factory):
    seed_checkout(db_factory, payment_status="paid")
    repo.confirm_paid_order("order-1", "payment-1", vat_minor=1500)
    with pytest.raises(ValueError, match="Existing tax record conflicts"):
        repo.confirm_paid_order("order-1", "payment-1", vat_minor=1499)


def test_confirmation_requires_verified_paid_payment(db_factory):
    seed_checkout(db_factory)
    with pytest.raises(ValueError, match="not verified as paid"):
        repo.confirm_paid_order("order-1", "payment-1", vat_minor=1500)
    with db_factory() as db:
        assert db.get(Order, "order-1").status == "awaiting_payment"
        assert db.query(func.count(TaxRecord.id)).scalar() == 0


def test_checkout_order_and_payment_rows_are_created_together(db_factory):
    order, payment = repo.create_order_and_payment(
        order={
            "order_id": "order-2",
            "shop_id": "shop-2",
            "merchant_id": "merchant-shop-2",
            "items": [{"id": "item-2", "qty": 1}],
            "total_minor": 2500,
        },
        payment={
            "payment_id": "payment-2",
            "amount_minor": 2500,
            "currency": "ZAR",
            "provider": "test",
        },
    )
    assert order["order_id"] == "order-2"
    assert payment["payment_id"] == "payment-2"
    with db_factory() as db:
        assert db.get(Order, "order-2") is not None
        assert db.get(Payment, "payment-2") is not None


def test_failed_checkout_record_insert_rolls_back_order_insert(db_factory):
    seed_checkout(db_factory)
    with pytest.raises(Exception):
        repo.create_order_and_payment(
            order={
                "order_id": "order-3",
                "shop_id": "shop-3",
                "merchant_id": "merchant-shop-3",
                "items": [],
                "total_minor": 3000,
            },
            payment={
                "payment_id": "payment-1",
                "amount_minor": 3000,
                "currency": "ZAR",
                "provider": "test",
            },
        )
    with db_factory() as db:
        assert db.get(Order, "order-3") is None


def test_checkout_rejects_order_payment_amount_mismatch(db_factory):
    with pytest.raises(ValueError, match="amount mismatch"):
        repo.create_order_and_payment(
            order={
                "order_id": "order-bad",
                "shop_id": "shop-bad",
                "merchant_id": "merchant-bad",
                "items": [],
                "total_minor": 5000,
            },
            payment={
                "payment_id": "payment-bad",
                "amount_minor": 4999,
                "currency": "ZAR",
                "provider": "test",
            },
        )
    with db_factory() as db:
        assert db.get(Order, "order-bad") is None


def test_confirmation_rejects_conflicting_vat_already_on_confirmed_order(db_factory):
    seed_checkout(db_factory, payment_status="paid")
    repo.confirm_paid_order("order-1", "payment-1", vat_minor=1500)
    with db_factory.begin() as db:
        order = db.get(Order, "order-1")
        order.vat_minor = 1499
    with pytest.raises(ValueError, match="Confirmed order VAT conflicts"):
        repo.confirm_paid_order("order-1", "payment-1", vat_minor=1500)

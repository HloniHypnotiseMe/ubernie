import os
import subprocess
import sys
from pathlib import Path

from integration.shop_paths import validate_shop_id, resolve_shop_directory

ROOT = Path(__file__).resolve().parents[1]


def test_shop_id_validation_and_directory_resolution(tmp_path):
    assert validate_shop_id("shop_123-A") == "shop_123-A"
    for invalid in ("../escape", "shop/other", "", "a" * 65):
        try:
            validate_shop_id(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Unsafe shop ID accepted: {invalid!r}")
    resolved = resolve_shop_directory(tmp_path, "shop_123")
    assert resolved == (tmp_path / "shop_123").resolve()
    assert tmp_path.resolve() in resolved.parents


def test_generate_site_request_validation_and_endpoint_order():
    script = r'''
import asyncio
from pydantic import ValidationError
from fastapi import HTTPException
import api

valid = api.GenerateSiteRequest(business_name="Test Business", email="test@example.com")
assert valid.industry == "retail"
valid.menu_items.append({"name": "Only this request"})
another = api.GenerateSiteRequest(business_name="Another Business")
assert another.menu_items == []
assert another.products == []
assert another.services == []

invalid_requests = [
    {"business_name": "   "},
    {"business_name": "Test", "industry": "rides"},
    {"business_name": "Test", "email": "not-an-email"},
    {"business_name": "Test", "email": "bad@@example.com"},
    {"business_name": "X" * 121},
    {"business_name": "Test", "address": "X" * 301},
    {"business_name": "Test", "phone": "X" * 33},
    {"business_name": "Test", "tagline": "X" * 161},
    {"business_name": "Test", "story": "X" * 3001},
    {"business_name": "Test", "menu_items": [{}] * 101},
    {"business_name": "Test", "products": [{}] * 201},
    {"business_name": "Test", "services": [{}] * 101},
    {"business_name": "Test", "products": [{"description": "X" * 20001}]},
]
for payload in invalid_requests:
    try:
        api.GenerateSiteRequest(**payload)
    except ValidationError:
        pass
    else:
        raise AssertionError(f"Invalid request accepted: {payload!r}")

def forbidden_database_lookup(*args, **kwargs):
    raise AssertionError("Database lookup happened before shop ID validation")

api.repo.get_user_by_id = forbidden_database_lookup

async def check_endpoint_order():
    try:
        await api.generate_site("../escape", valid, {"role": "shop", "user_id": "test-user"})
    except HTTPException as exc:
        assert exc.status_code == 400
    else:
        raise AssertionError("Invalid shop ID was not rejected")

asyncio.run(check_endpoint_order())
print("API validation and endpoint-order tests passed")
'''
    env = os.environ.copy()
    env["ENVIRONMENT"] = "development"
    env["DATABASE_URL"] = "sqlite:///:memory:"
    env["REMOTEPAY_MODE"] = "mock"
    result = subprocess.run(
        [sys.executable, "-c", script], cwd=ROOT, env=env,
        text=True, capture_output=True, check=False,
    )
    assert result.returncode == 0, (
        f"Isolated API validation test failed.\n"
        f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
    )
    assert "API validation and endpoint-order tests passed" in result.stdout

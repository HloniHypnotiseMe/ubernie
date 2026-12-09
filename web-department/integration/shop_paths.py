"""Shared shop identity and generated-site filesystem boundaries."""
from __future__ import annotations

import re
from pathlib import Path

_SHOP_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def validate_shop_id(shop_id: str) -> str:
    """Validate a shop identifier before database or filesystem operations."""
    if not isinstance(shop_id, str) or not _SHOP_ID.fullmatch(shop_id):
        raise ValueError("Invalid shop identifier")
    return shop_id


def resolve_shop_directory(generated_sites_dir: str | Path, shop_id: str) -> Path:
    """Return a shop directory guaranteed to remain under the generated-sites root."""
    validate_shop_id(shop_id)
    root = Path(generated_sites_dir).resolve()
    shop_directory = (root / shop_id).resolve()
    if root not in shop_directory.parents:
        raise ValueError("Invalid shop directory path")
    return shop_directory

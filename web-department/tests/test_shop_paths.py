from pathlib import Path

import pytest

from integration.shop_paths import resolve_shop_directory


@pytest.mark.parametrize("shop_id", ["shop_1", "Shop-2", "merchant123", "a" * 64])
def test_accepts_valid_shop_identifiers(tmp_path, shop_id):
    result = resolve_shop_directory(tmp_path, shop_id)
    assert result == (tmp_path.resolve() / shop_id)


@pytest.mark.parametrize("shop_id", ["../outside", "..", "shop/other", "", "a" * 65, "shop name", "shop.name"])
def test_rejects_invalid_shop_identifiers(tmp_path, shop_id):
    with pytest.raises(ValueError, match="Invalid shop identifier"):
        resolve_shop_directory(tmp_path, shop_id)


def test_rejects_existing_symlink_that_escapes_root(tmp_path):
    root = tmp_path / "generated"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    link = root / "shop_1"
    try:
        link.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Directory symlinks are unavailable in this environment")
    with pytest.raises(ValueError, match="Invalid shop directory path"):
        resolve_shop_directory(root, "shop_1")


def test_resolves_shop_directory_inside_root(tmp_path):
    root = tmp_path / "generated"
    root.mkdir()
    result = resolve_shop_directory(root, "shop_1")
    assert result == (root.resolve() / "shop_1")
    assert root.resolve() in result.parents

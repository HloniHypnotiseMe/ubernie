import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from builder.site_generator import SiteGenerator
from builder.site_renderer import SiteRenderer


def _hostile_site():
    shop = {
        "id": "shop_safe_01",
        "name": '<img src=x onerror="alert(1)">',
        "industry": "retail",
        "tagline": '<script>alert("tagline")</script>',
        "story": '</p><script>alert("story")</script><p>',
        "phone": '083"><svg onload=alert(2)>',
        "email": 'merchant@example.test',
        "address": '<iframe srcdoc="<script>alert(3)</script>">',
        "hours": {"Monday</span><script>alert(4)</script>": '<img src=x onerror=alert(5)>'},
        "products": [{
            "id": "product_01",
            "name": '<svg onload=alert(6)>',
            "description": '"><script>alert(7)</script>',
            "price": 12.5,
        }],
        "remotepay_merchant_id": "merchant_shop_safe_01",
        "ubernie_shop_id": "shop_safe_01",
    }
    site = SiteGenerator(shop).generate()
    site["config"]["site_name"] = shop["name"]
    site["config"]["primary_color"] = '" ); background-image: url(javascript:alert(9)); /*'
    site["pages"]["home"]["hero"] = {
        "headline": shop["name"],
        "subheadline": shop["tagline"],
        "cta": '<img src=x onerror=alert(8)>',
    }
    return site


def test_generated_html_escapes_all_merchant_content(tmp_path):
    renderer = SiteRenderer(_hostile_site(), tmp_path)
    renderer.render()

    for filename in ("index.html", "about.html", "contact.html", "menu.html"):
        html = (tmp_path / filename).read_text(encoding="utf-8").lower()
        assert "<script>alert(" not in html
        assert "<img src=x onerror=" not in html
        assert "<svg onload=" not in html
        assert "<iframe" not in html

    index = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert "&lt;img" in index
    assert "&lt;script&gt;" in index
    assert "--primary: #2A9D8F" in index
    assert "javascript:alert(9)" not in index

    about = (tmp_path / "about.html").read_text(encoding="utf-8")
    assert "&lt;/p&gt;&lt;script&gt;" in about

    contact = (tmp_path / "contact.html").read_text(encoding="utf-8")
    assert "&lt;svg" in contact
    assert "&lt;iframe" in contact
    assert "&lt;script&gt;" in contact


def test_browser_assets_do_not_interpolate_untrusted_values_into_html(tmp_path):
    renderer = SiteRenderer(_hostile_site(), tmp_path)
    renderer.render()

    products_js = (tmp_path / "assets" / "products.js").read_text(encoding="utf-8")
    cart_js = (tmp_path / "assets" / "cart.js").read_text(encoding="utf-8")

    assert "innerHTML" not in products_js
    assert "innerHTML" not in cart_js
    assert 'onclick="addToCart(' not in products_js
    assert "addEventListener('click'" in products_js
    assert "textContent" in products_js
    assert "textContent" in cart_js


def test_script_config_cannot_be_terminated_by_environment_url(tmp_path):
    renderer = SiteRenderer(
        _hostile_site(),
        tmp_path,
        api_base_url='https://api.example.test/</script><script>alert("x")</script>',
    )
    renderer.render()

    config_js = (tmp_path / "assets" / "c6-config.js").read_text(encoding="utf-8")
    assert "</script>" not in config_js.lower()
    assert r"\u003c/script\u003e" in config_js


@pytest.mark.parametrize("product_id", ["../escape", "x/y", "bad id", "<script>"])
def test_product_ids_are_rejected_before_browser_rendering(tmp_path, product_id):
    site = _hostile_site()
    site["shop"]["products"][0]["id"] = product_id
    with pytest.raises(ValueError, match="Product IDs"):
        SiteRenderer(site, tmp_path).render()


@pytest.mark.parametrize("price", [-1, float("nan"), float("inf"), "not-a-price"])
def test_invalid_product_prices_are_rejected(tmp_path, price):
    site = _hostile_site()
    site["shop"]["products"][0]["price"] = price
    with pytest.raises(ValueError, match="price"):
        SiteRenderer(site, tmp_path).render()

#!/usr/bin/env python3
"""
C6 Website Department — Site Renderer

Renders a complete, interactive storefront:
- index.html: hero, featured products grid, delivery banner, footer
- menu.html/shop.html: full product grid with Add-to-cart
- about.html: shop story
- contact.html: contact info + hours
- checkout.html: cart summary, delivery check, pay button
- thank-you.html: post-confirm landing
- assets/c6-config.js: injected config (API URL, shop id)
- assets/c6-api.js: client for web-department API
- assets/cart.js: cart UI + checkout flow
- assets/products.js: product grid renderer
- data/products.json: product/menu data
- data/shop.json: shop metadata
"""
from __future__ import annotations

import html as html_lib
import json
import math
import os
import re
from pathlib import Path


class SiteRenderer:
    def __init__(self, site_config, output_dir, api_base_url: str | None = None):
        self.site = site_config
        self.output = Path(output_dir)
        self.output.mkdir(parents=True, exist_ok=True)
        self.api_base_url = (
            api_base_url
            or os.getenv("WEB_DEPARTMENT_PUBLIC_URL", "http://127.0.0.1:8100")
        ).rstrip("/")

    def render(self):
        """Render everything."""
        self._write_data()
        self._render_index()
        self._render_menu()
        self._render_about()
        self._render_contact()
        self._render_checkout()
        self._render_thank_you()
        self._render_assets()
        return {"rendered_to": str(self.output), "api_base_url": self.api_base_url}

    # ----------------------------------------------------------------
    # Data files
    # ----------------------------------------------------------------
    def _write_data(self):
        data_dir = self.output / "data"
        data_dir.mkdir(exist_ok=True)

        shop = self.site["shop"]
        products = (
            shop.get("menu_items")
            or shop.get("products")
            or shop.get("services")
            or []
        )
        # Normalize untrusted catalogue data before it reaches browser code.
        normalized = []
        for i, product in enumerate(products):
            if not isinstance(product, dict):
                raise ValueError("Each product must be an object")
            product_id = str(product.get("id") or f"p{i+1}")
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", product_id):
                raise ValueError("Product IDs may contain only letters, numbers, underscores and hyphens")
            try:
                price = float(product.get("price", 0))
            except (TypeError, ValueError) as exc:
                raise ValueError("Product prices must be numeric") from exc
            if not math.isfinite(price) or price < 0:
                raise ValueError("Product prices must be finite and non-negative")
            normalized.append({
                "id": product_id,
                "name": str(product.get("name", f"Item {i+1}"))[:200],
                "description": str(product.get("description", ""))[:2000],
                "price": price,
                "category": str(product.get("category", ""))[:120],
            })

        (data_dir / "products.json").write_text(
            json.dumps(normalized, indent=2), encoding="utf-8"
        )
        (data_dir / "shop.json").write_text(
            json.dumps({
                "id": shop.get("id"),
                "name": shop.get("name"),
                "tagline": shop.get("tagline"),
                "story": shop.get("story", ""),
                "address": shop.get("address", ""),
                "phone": shop.get("phone", ""),
                "email": shop.get("email", ""),
                "hours": shop.get("hours", {}),
            }, indent=2),
            encoding="utf-8",
        )

    # ----------------------------------------------------------------
    # Pages
    # ----------------------------------------------------------------
    def _nav(self) -> str:
        return """<nav class="bg-white shadow-sm sticky top-0 z-40">
    <div class="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
        <a href="index.html" class="text-2xl font-bold" style="color: var(--primary);" id="nav-shop-name">Shop</a>
        <div class="flex gap-6 items-center">
            <a href="index.html" class="hover:opacity-70">Home</a>
            <a href="menu.html" class="hover:opacity-70">Menu</a>
            <a href="about.html" class="hover:opacity-70">About</a>
            <a href="contact.html" class="hover:opacity-70">Contact</a>
            <button onclick="openCart()" class="btn-primary px-4 py-2 rounded-lg">
                Cart <span id="cart-count">0</span>
            </button>
        </div>
    </div>
</nav>"""

    def _footer(self) -> str:
        return """<footer class="bg-gray-900 text-white py-12 px-4 mt-16">
    <div class="max-w-7xl mx-auto text-center">
        <p id="footer-shop-name" class="text-lg font-bold">Shop</p>
        <p class="text-sm text-gray-400 mt-2" id="footer-contact">—</p>
        <p class="text-xs text-gray-500 mt-4">Powered by RemotePay · C6 SaaS</p>
    </div>
</footer>"""

    def _cart_modal(self) -> str:
        return """<div id="cart-modal" class="hidden fixed inset-0 bg-black/50 z-50 flex items-center justify-center">
    <div class="bg-white rounded-2xl p-8 max-w-md w-full mx-4 max-h-[80vh] overflow-auto">
        <h3 class="text-2xl font-bold mb-4">Your Cart</h3>
        <div id="cart-items"></div>
        <div class="mt-6 flex justify-between font-bold text-lg border-t pt-4">
            <span>Total</span>
            <span id="cart-total">R0.00</span>
        </div>
        <button onclick="checkout()" class="btn-primary w-full py-4 rounded-lg mt-4 font-bold">
            Checkout
        </button>
        <button onclick="closeCart()" class="w-full py-2 mt-2 text-gray-500">Close</button>
    </div>
</div>"""

    @staticmethod
    def _escape(value) -> str:
        """Escape an untrusted value for an HTML text or quoted-attribute context."""
        return html_lib.escape(str(value if value is not None else ""), quote=True)

    def _primary_color(self) -> str:
        value = str(self.site.get("config", {}).get("primary_color", "#2A9D8F"))
        return value if re.fullmatch(r"#[0-9A-Fa-f]{6}", value) else "#2A9D8F"

    def _head(self, title: str) -> str:
        config = self.site["config"]
        site_name = self._escape(config.get("site_name", "Shop"))
        safe_title = self._escape(title)
        primary_color = self._primary_color()
        return f"""<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{safe_title} — {site_name}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="assets/c6-config.js"></script>
    <script src="assets/c6-api.js"></script>
    <script src="assets/products.js"></script>
    <script src="assets/cart.js"></script>
    <style>
        :root {{ --primary: {primary_color}; }}
        .btn-primary {{ background: var(--primary); color: white; transition: opacity 0.15s; }}
        .btn-primary:hover {{ opacity: 0.9; }}
        .product-card {{ transition: transform 0.15s, box-shadow 0.15s; }}
        .product-card:hover {{ transform: translateY(-2px); box-shadow: 0 10px 25px rgba(0,0,0,0.08); }}
    </style>
</head>"""

    def _scripts_tail(self) -> str:
        return """<script>
    // Populate shop metadata from data/shop.json
    fetch('data/shop.json').then(r => r.json()).then(shop => {
        const nav = document.getElementById('nav-shop-name');
        if (nav) nav.textContent = shop.name;
        const footer = document.getElementById('footer-shop-name');
        if (footer) footer.textContent = shop.name;
        const contact = document.getElementById('footer-contact');
        if (contact) contact.textContent = [shop.phone, shop.email].filter(Boolean).join(' · ');
    });
    // Populate products wherever a container exists
    document.addEventListener('DOMContentLoaded', () => {
        const featured = document.getElementById('featured-products');
        if (featured) renderProductGrid('featured-products', { limit: 6 });
        const menu = document.getElementById('menu-products');
        if (menu) renderProductGrid('menu-products', {});
        const shop = document.getElementById('shop-products');
        if (shop) renderProductGrid('shop-products', {});
    });
</script>"""

    def _render_index(self):
        config = self.site["config"]
        home = self.site["pages"].get("home", {})
        hero = home.get("hero", {})

        html = f"""<!DOCTYPE html>
<html lang="en">
{self._head(config['site_name'])}
<body class="bg-gray-50 min-h-screen flex flex-col">
{self._nav()}

<section class="py-20 px-4" style="background: linear-gradient(135deg, {self._primary_color()}22, transparent);">
    <div class="max-w-4xl mx-auto text-center">
        <h2 class="text-5xl font-bold mb-4">{self._escape(hero.get('headline', config['site_name']))}</h2>
        <p class="text-xl text-gray-600 mb-8">{self._escape(hero.get('subheadline', ''))}</p>
        <a href="menu.html" class="btn-primary px-8 py-4 rounded-lg text-lg font-bold inline-block">
            {self._escape(hero.get('cta', 'Order Now'))}
        </a>
    </div>
</section>

<section class="py-16 px-4 bg-white">
    <div class="max-w-7xl mx-auto">
        <div class="flex justify-between items-center mb-8">
            <h3 class="text-3xl font-bold">Featured</h3>
            <a href="menu.html" class="text-sm" style="color: var(--primary);">See full menu →</a>
        </div>
        <div id="featured-products" class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="text-gray-400 text-sm col-span-3">Loading...</div>
        </div>
    </div>
</section>

<section class="py-16 px-4" style="background: var(--primary); color: white;">
    <div class="max-w-4xl mx-auto text-center">
        <h3 class="text-3xl font-bold mb-4">🛵 Delivery Available</h3>
        <p class="text-lg mb-6">Get it delivered to your door in 30-45 minutes.</p>
        <button onclick="openDeliveryWidget()" class="bg-white text-gray-900 px-8 py-3 rounded-lg font-bold">
            Check Delivery
        </button>
        <div id="delivery-widget-result" class="mt-4 text-sm"></div>
    </div>
</section>

{self._footer()}
{self._cart_modal()}
{self._scripts_tail()}
</body>
</html>"""
        (self.output / "index.html").write_text(html, encoding="utf-8")

    def _render_menu(self):
        config = self.site["config"]
        products = (
            self.site["shop"].get("menu_items")
            or self.site["shop"].get("products")
            or self.site["shop"].get("services")
            or []
        )
        page_title = "Our Menu" if products and self.site["shop"].get("menu_items") else "Shop"
        empty = "" if products else (
            '<div class="text-gray-400 text-sm col-span-3 p-8 text-center border-2 border-dashed rounded-lg">'
            'No products listed yet. Add some to <code>shop_data["menu_items"]</code> when generating.'
            '</div>'
        )

        html = f"""<!DOCTYPE html>
<html lang="en">
{self._head(page_title)}
<body class="bg-gray-50 min-h-screen flex flex-col">
{self._nav()}
<main class="max-w-7xl mx-auto px-4 py-12 flex-grow w-full">
    <h1 class="text-4xl font-bold mb-8">{page_title}</h1>
    <div id="menu-products" class="grid grid-cols-1 md:grid-cols-3 gap-6">
        {empty or '<div class="text-gray-400 text-sm col-span-3">Loading products...</div>'}
    </div>
</main>
{self._footer()}
{self._cart_modal()}
{self._scripts_tail()}
</body>
</html>"""
        (self.output / "menu.html").write_text(html, encoding="utf-8")

    def _render_about(self):
        config = self.site["config"]
        story = self.site["shop"].get("story") or f"{config['site_name']} proudly serves our community."

        html = f"""<!DOCTYPE html>
<html lang="en">
{self._head('About Us')}
<body class="bg-gray-50 min-h-screen flex flex-col">
{self._nav()}
<main class="max-w-3xl mx-auto px-4 py-12 flex-grow w-full">
    <h1 class="text-4xl font-bold mb-8">About Us</h1>
    <div class="bg-white rounded-xl p-8 shadow-sm prose max-w-none">
        <p class="text-gray-700 text-lg leading-relaxed">{self._escape(story)}</p>
    </div>
</main>
{self._footer()}
{self._cart_modal()}
{self._scripts_tail()}
</body>
</html>"""
        (self.output / "about.html").write_text(html, encoding="utf-8")

    def _render_contact(self):
        shop = self.site["shop"]
        hours = shop.get("hours") or {}

        hours_rows = "".join(
            f'<div class="flex justify-between py-2 border-b"><span>{self._escape(day)}</span><span>{self._escape(h)}</span></div>'
            for day, h in hours.items()
        ) or '<p class="text-gray-400 text-sm">Hours not listed.</p>'

        html = f"""<!DOCTYPE html>
<html lang="en">
{self._head('Contact')}
<body class="bg-gray-50 min-h-screen flex flex-col">
{self._nav()}
<main class="max-w-3xl mx-auto px-4 py-12 flex-grow w-full">
    <h1 class="text-4xl font-bold mb-8">Contact</h1>
    <div class="bg-white rounded-xl p-8 shadow-sm">
        <div class="mb-6">
            <h3 class="font-bold mb-2">Get in touch</h3>
            <p class="text-gray-700">📞 {self._escape(shop.get('phone') or '—')}</p>
            <p class="text-gray-700">✉️ {self._escape(shop.get('email') or '—')}</p>
            <p class="text-gray-700">📍 {self._escape(shop.get('address') or '—')}</p>
        </div>
        <div>
            <h3 class="font-bold mb-2">Opening Hours</h3>
            {hours_rows}
        </div>
    </div>
</main>
{self._footer()}
{self._cart_modal()}
{self._scripts_tail()}
</body>
</html>"""
        (self.output / "contact.html").write_text(html, encoding="utf-8")

    def _render_checkout(self):
        html = f"""<!DOCTYPE html>
<html lang="en">
{self._head('Checkout')}
<body class="bg-gray-50 min-h-screen">
{self._nav()}
<div class="max-w-2xl mx-auto py-12 px-4">
    <h1 class="text-3xl font-bold mb-8">Checkout</h1>

    <div id="checkout-summary" class="bg-white rounded-xl p-6 shadow-sm mb-6"></div>

    <div class="bg-white rounded-xl p-6 shadow-sm mb-6">
        <h3 class="font-bold mb-4">Your Details</h3>
        <input id="customer-name" placeholder="Your name" class="w-full px-3 py-2 border rounded mb-3">
        <input id="customer-email" placeholder="Email" type="email" class="w-full px-3 py-2 border rounded mb-3">
        <input id="customer-phone" placeholder="Phone" class="w-full px-3 py-2 border rounded mb-3">
        <input id="customer-address" placeholder="Delivery address" class="w-full px-3 py-2 border rounded mb-3">
        <input id="customer-area" placeholder="Area (e.g., Soweto)" class="w-full px-3 py-2 border rounded">
    </div>

    <div class="bg-white rounded-xl p-6 shadow-sm">
        <h3 class="font-bold mb-4">Delivery</h3>
        <button onclick="checkDeliveryAvailability()" class="px-4 py-2 border rounded-lg mb-4 hover:bg-gray-50">
            Check availability
        </button>
        <div id="delivery-result" class="text-sm text-gray-600"></div>
    </div>

    <button onclick="submitOrder()" id="pay-btn"
            class="w-full bg-green-600 hover:bg-green-700 text-white py-4 rounded-lg font-bold mt-6">
        Pay with RemotePay
    </button>

    <div id="order-status" class="mt-4 text-sm"></div>
</div>
{self._cart_modal()}
{self._scripts_tail()}
</body>
</html>"""
        (self.output / "checkout.html").write_text(html, encoding="utf-8")

    def _render_thank_you(self):
        html = f"""<!DOCTYPE html>
<html lang="en">
{self._head('Thank You')}
<body class="bg-gray-50 min-h-screen flex flex-col">
{self._nav()}
<main class="max-w-2xl mx-auto px-4 py-20 flex-grow w-full text-center">
    <div class="text-6xl mb-4">✅</div>
    <h1 class="text-4xl font-bold mb-4">Thank you!</h1>
    <p class="text-gray-600 mb-8">Your order has been placed.</p>
    <div id="order-details" class="bg-white rounded-xl p-6 shadow-sm text-left mb-8">
        <p class="text-gray-500 text-sm">Order details will appear here.</p>
    </div>
    <a href="index.html" class="btn-primary px-8 py-3 rounded-lg font-bold inline-block">Back to home</a>
</main>
{self._footer()}
{self._cart_modal()}
{self._scripts_tail()}
</body>
</html>"""
        (self.output / "thank-you.html").write_text(html, encoding="utf-8")

    # ----------------------------------------------------------------
    # Assets
    # ----------------------------------------------------------------
    def _render_assets(self):
        assets_dir = self.output / "assets"
        assets_dir.mkdir(exist_ok=True)

        shop_id = self.site["shop"].get("id", "unknown")
        merchant_id = self.site["shop"].get("remotepay_merchant_id") or f"merchant_{shop_id}"

        def safe_script_json(value):
            return json.dumps(value, ensure_ascii=True).replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")

        config_js = (
            "window.C6_CONFIG = {\n"
            f"  apiBaseUrl: {safe_script_json(self.api_base_url)},\n"
            f"  shopId: {safe_script_json(shop_id)},\n"
            f"  merchantId: {safe_script_json(merchant_id)},\n"
            "  brandId: 'ubernie',\n"
            "  sourceSystem: 'c6_generated_site',\n"
            "};\n"
        )
        (assets_dir / "c6-config.js").write_text(config_js, encoding="utf-8")

        c6_api_js = """// C6 Web Department API client
const C6 = (() => {
  const base = () => (window.C6_CONFIG?.apiBaseUrl || '').replace(/\\/$/, '');
  const cfg = () => window.C6_CONFIG || {};

  async function checkDelivery(area) {
    const r = await fetch(base() + '/api/delivery/check?area=' + encodeURIComponent(area));
    if (!r.ok) throw new Error('Delivery check failed: ' + r.status);
    return r.json();
  }

  async function createPayment(items, opts = {}) {
    if (!Array.isArray(items) || items.length === 0) {
      throw new Error('Your cart is empty. Add items before checking out.');
    }
    const payload = {
      shop_id: cfg().shopId,
      merchant_id: cfg().merchantId,
      items: items.map(i => ({
        id: String(i.id),
        name: String(i.name),
        price: Number(i.price),
        qty: Number(i.qty),
      })),
      customer_email: opts.email || null,
      customer_name: opts.name || null,
      delivery_area: opts.deliveryArea || null,
      return_url: opts.returnUrl || (location.origin + '/thank-you.html'),
      cancel_url: opts.cancelUrl || (location.origin + '/checkout.html'),
    };
    const r = await fetch(base() + '/api/remotepay/create-payment', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!r.ok) {
      let detail = r.statusText;
      try {
        const body = await r.json();
        detail = body.detail || JSON.stringify(body);
      } catch (_) { /* body wasn't JSON */ }
      throw new Error('Payment creation failed: ' + r.status + ' — ' + detail);
    }
    return r.json();
  }

  async function confirmOrder(orderId, paymentId) {
    const r = await fetch(base() + '/api/orders/confirm', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ order_id: orderId, payment_id: paymentId }),
    });
    if (!r.ok) throw new Error('Confirm failed: ' + r.status);
    return r.json();
  }

  return { checkDelivery, createPayment, confirmOrder };
})();
"""
        (assets_dir / "c6-api.js").write_text(c6_api_js, encoding="utf-8")

        products_js = """// Product grid renderer — build nodes, never interpolate merchant data into HTML.
async function renderProductGrid(containerId, opts = {}) {
  const container = document.getElementById(containerId);
  if (!container) return;
  try {
    const response = await fetch('data/products.json');
    if (!response.ok) throw new Error('Failed to load products');
    let products = await response.json();
    if (!Array.isArray(products)) throw new Error('Invalid product catalogue');
    if (opts.limit) products = products.slice(0, opts.limit);
    container.replaceChildren();
    if (!products.length) {
      const empty = document.createElement('div');
      empty.className = 'text-gray-400 text-sm col-span-3 p-8 text-center border-2 border-dashed rounded-lg';
      empty.textContent = 'No products listed yet.';
      container.appendChild(empty);
      return;
    }
    for (const product of products) {
      const price = Number(product.price);
      if (!Number.isFinite(price) || price < 0) continue;
      const card = document.createElement('div');
      card.className = 'product-card bg-white rounded-xl shadow-sm overflow-hidden';
      const body = document.createElement('div');
      body.className = 'p-6';
      const name = document.createElement('h3');
      name.className = 'font-bold text-lg mb-1';
      name.textContent = String(product.name ?? '');
      body.appendChild(name);
      if (product.description) {
        const description = document.createElement('p');
        description.className = 'text-gray-500 text-sm mb-3';
        description.textContent = String(product.description);
        body.appendChild(description);
      }
      const footer = document.createElement('div');
      footer.className = 'flex justify-between items-center mt-4';
      const priceLabel = document.createElement('span');
      priceLabel.className = 'font-bold text-lg';
      priceLabel.textContent = 'R' + price.toFixed(2);
      const add = document.createElement('button');
      add.type = 'button';
      add.className = 'btn-primary px-4 py-2 rounded-lg text-sm';
      add.textContent = 'Add';
      add.addEventListener('click', () => addToCart(String(product.id), String(product.name ?? ''), price));
      footer.append(priceLabel, add);
      body.appendChild(footer);
      card.appendChild(body);
      container.appendChild(card);
    }
  } catch (_) {
    container.textContent = 'Products could not be loaded. Please try again later.';
  }
}
""";
        (assets_dir / "products.js").write_text(products_js, encoding="utf-8")

        cart_js = """// Shopping Cart — untrusted values are rendered with textContent.
const CART_STORAGE_KEY = 'ubernie_cart_' + String(window.C6_CONFIG?.shopId || 'unknown');
function readCart() {
  try {
    const saved = JSON.parse(localStorage.getItem(CART_STORAGE_KEY) || '[]');
    if (!Array.isArray(saved)) return [];
    return saved.filter(i => i && typeof i.id === 'string' &&
      typeof i.name === 'string' && Number.isFinite(Number(i.price)) &&
      Number(i.price) >= 0 && Number.isInteger(Number(i.qty)) && Number(i.qty) > 0)
      .map(i => ({ id: i.id, name: i.name, price: Number(i.price), qty: Number(i.qty) }));
  } catch (_) { return []; }
}
let cart = readCart();
function saveCart() { localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(cart)); updateCartCount(); }
function addToCart(id, name, price) {
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(String(id)) || !Number.isFinite(Number(price)) || Number(price) < 0) return;
  const existing = cart.find(i => i.id === String(id));
  if (existing) existing.qty++;
  else cart.push({ id: String(id), name: String(name), price: Number(price), qty: 1 });
  saveCart();
  const modal = document.getElementById('cart-modal');
  if (modal) openCart(); else alert(String(name) + ' added');
}
function updateCartCount() {
  const el = document.getElementById('cart-count');
  if (el) el.textContent = cart.reduce((sum, item) => sum + item.qty, 0);
}
function openCart() {
  const modal = document.getElementById('cart-modal');
  if (modal) modal.classList.remove('hidden');
  renderCart();
}
function closeCart() {
  const modal = document.getElementById('cart-modal');
  if (modal) modal.classList.add('hidden');
}
function renderCart() {
  const items = document.getElementById('cart-items');
  const total = document.getElementById('cart-total');
  if (!items) return;
  items.replaceChildren();
  if (!cart.length) {
    const empty = document.createElement('p');
    empty.className = 'text-gray-400 text-sm py-4';
    empty.textContent = 'Your cart is empty.';
    items.appendChild(empty);
  } else {
    cart.forEach((item, index) => {
      const row = document.createElement('div');
      row.className = 'flex justify-between items-center py-3 border-b';
      const details = document.createElement('div');
      const name = document.createElement('div');
      name.className = 'font-medium';
      name.textContent = item.name;
      const quantity = document.createElement('div');
      quantity.className = 'text-xs text-gray-500';
      quantity.textContent = 'R' + item.price.toFixed(2) + ' x ' + item.qty;
      details.append(name, quantity);
      const actions = document.createElement('div');
      actions.className = 'flex items-center gap-3';
      const lineTotal = document.createElement('span');
      lineTotal.className = 'font-mono';
      lineTotal.textContent = 'R' + (item.price * item.qty).toFixed(2);
      const remove = document.createElement('button');
      remove.type = 'button';
      remove.className = 'text-red-400 text-xs';
      remove.textContent = '×';
      remove.addEventListener('click', () => removeFromCart(index));
      actions.append(lineTotal, remove);
      row.append(details, actions);
      items.appendChild(row);
    });
  }
  const sum = cart.reduce((value, item) => value + item.price * item.qty, 0);
  if (total) total.textContent = 'R' + sum.toFixed(2);
}
function removeFromCart(index) { cart.splice(index, 1); saveCart(); renderCart(); }
function checkout() {
  if (!cart.length) { alert('Cart is empty'); return; }
  window.location.href = 'checkout.html';
}
function openDeliveryWidget() {
  const el = document.getElementById('delivery-widget-result');
  const area = prompt('Enter your area (e.g., Soweto):');
  if (!area) return;
  if (el) el.textContent = 'Checking...';
  C6.checkDelivery(area).then(res => {
    const msg = res.available
      ? '✅ Delivery available in ' + String(res.area) + ' — ' + String(res.fee_display) + ' (~' + String(res.eta_minutes) + ' min)'
      : '❌ ' + String(res.message || 'Delivery is unavailable');
    if (el) el.textContent = msg; else alert(msg);
  }).catch(() => { if (el) el.textContent = 'Delivery check failed.'; });
}
async function checkDeliveryAvailability() {
  const area = document.getElementById('customer-area').value.trim();
  const el = document.getElementById('delivery-result');
  if (!area) { el.textContent = 'Enter an area first.'; return; }
  el.textContent = 'Checking...';
  try {
    const result = await C6.checkDelivery(area);
    el.dataset.available = result.available ? '1' : '0';
    el.textContent = result.available
      ? '✅ Delivery available in ' + String(result.area) + ' — ' + String(result.fee_display) + ' (~' + String(result.eta_minutes) + ' min)'
      : '❌ ' + String(result.message || 'Delivery is unavailable');
  } catch (_) {
    el.dataset.available = '0';
    el.textContent = 'Delivery check failed.';
  }
}
async function submitOrder() {
  const btn = document.getElementById('pay-btn');
  const status = document.getElementById('order-status');
  btn.disabled = true;
  status.textContent = 'Creating order...';
  try {
    const name = document.getElementById('customer-name').value.trim();
    const email = document.getElementById('customer-email').value.trim();
    const area = document.getElementById('customer-area').value.trim();
    const deliveryOk = document.getElementById('delivery-result')?.dataset.available === '1';
    const order = await C6.createPayment(cart, { name, email, deliveryArea: deliveryOk ? area : null });
    sessionStorage.setItem('pending_order', JSON.stringify({
      order_id: order.order_id, payment_id: order.payment_id, amount_display: order.amount_display,
    }));
    cart = [];
    saveCart();
    status.textContent = 'Order ' + String(order.order_id) + ' created. Redirecting to secure payment...';
    const paymentUrl = new URL(order.payment_url, window.location.href);
    if (paymentUrl.protocol !== 'https:' && paymentUrl.hostname !== '127.0.0.1' && paymentUrl.hostname !== 'localhost') {
      throw new Error('The payment provider returned an invalid checkout URL.');
    }
    window.location.href = paymentUrl.href;
  } catch (_) {
    status.textContent = 'We could not create your order. Please try again or contact the shop.';
    btn.disabled = false;
  }
}
function appendSummaryLine(parent, label, value, className) {
  const row = document.createElement('div');
  row.className = className || 'flex justify-between py-1';
  const left = document.createElement('span');
  left.textContent = label;
  const right = document.createElement('span');
  right.textContent = value;
  row.append(left, right);
  parent.appendChild(row);
}
const checkoutSummary = document.getElementById('checkout-summary');
if (checkoutSummary) {
  checkoutSummary.replaceChildren();
  if (!cart.length) {
    const message = document.createElement('div');
    message.className = 'text-gray-500';
    message.textContent = 'Your cart is empty. Redirecting to menu...';
    checkoutSummary.appendChild(message);
    const button = document.getElementById('pay-btn');
    if (button) { button.disabled = true; button.classList.add('opacity-50', 'cursor-not-allowed'); }
    setTimeout(() => { window.location.href = 'menu.html'; }, 1500);
  } else {
    const sum = cart.reduce((value, item) => value + item.price * item.qty, 0);
    cart.forEach(item => appendSummaryLine(checkoutSummary, item.name + ' x' + item.qty, 'R' + (item.price * item.qty).toFixed(2)));
    appendSummaryLine(checkoutSummary, 'Subtotal', 'R' + sum.toFixed(2), 'flex justify-between font-bold pt-3 border-t mt-3');
  }
}
if (document.getElementById('order-details')) {
  const params = new URLSearchParams(location.search);
  const orderId = params.get('order_id');
  async function loadOrder() {
    const el = document.getElementById('order-details');
    let pending = null;
    try { pending = JSON.parse(sessionStorage.getItem('pending_order') || 'null'); } catch (_) {}
    const oid = orderId || (pending && pending.order_id);
    if (!oid) { el.textContent = 'No recent order found.'; return; }
    try {
      const base = (window.C6_CONFIG?.apiBaseUrl || '').replace(/\\/$/, '');
      const response = await fetch(base + '/api/orders/' + encodeURIComponent(oid));
      if (!response.ok) throw new Error('lookup failed');
      const order = await response.json();
      el.replaceChildren();
      const addField = (label, value, classes) => {
        const caption = document.createElement('p');
        caption.className = 'text-sm text-gray-500 mb-1';
        caption.textContent = label;
        const content = document.createElement('p');
        content.className = classes || 'mb-4';
        content.textContent = String(value ?? '—');
        el.append(caption, content);
      };
      addField('Order ID', order.order_id, 'font-mono mb-4');
      addField('Status', String(order.status || '').replace(/_/g, ' '), 'mb-4 capitalize');
      if (Number.isFinite(Number(order.total_minor))) addField('Total paid', 'R' + (Number(order.total_minor) / 100).toFixed(2));
      if (order.rider) addField('Your rider', '🛵 ' + String(order.rider.full_name || '') + (order.rider.phone ? ' · ' + String(order.rider.phone) : ''));
      sessionStorage.removeItem('pending_order');
    } catch (_) {
      el.textContent = 'Could not load your order details. Please refresh or contact the shop.';
    }
  }
  loadOrder();
}
updateCartCount();
""";
        (assets_dir / "cart.js").write_text(cart_js, encoding="utf-8")

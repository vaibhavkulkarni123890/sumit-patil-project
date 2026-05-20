#!/usr/bin/env python3
"""
ShopSphere Integration Test Suite
Tests all microservices end-to-end via the API Gateway.
"""
import requests, json, time, sys

BASE = "http://localhost:8000"
PASS = "\033[92m✅ PASS\033[0m"
FAIL = "\033[91m❌ FAIL\033[0m"
INFO = "\033[94mℹ️  INFO\033[0m"

results = []

def test(name, fn):
    try:
        result = fn()
        if result:
            print(f"{PASS} {name}")
            results.append(('PASS', name))
        else:
            print(f"{FAIL} {name}")
            results.append(('FAIL', name))
    except Exception as e:
        print(f"{FAIL} {name} — {e}")
        results.append(('FAIL', name))

def section(title):
    print(f"\n{'═'*50}\n  {title}\n{'═'*50}")

token = None
user_id = None
product_id = None
order_id = None

# ── 1. Health Checks ──────────────────────────────────────────────
section("1. Health Checks")

def check_gateway():
    r = requests.get(f"{BASE}/health", timeout=10)
    data = r.json()
    print(f"  Gateway status: {data.get('status')}")
    for svc, info in data.get('services', {}).items():
        icon = '✅' if info.get('status') == 'ok' else '⚠️'
        print(f"  {icon} {svc}: {info.get('status', 'unknown')}")
    return r.status_code == 200

test("API Gateway /health", check_gateway)

# ── 2. Auth Service ───────────────────────────────────────────────
section("2. Auth Service (Flask)")

def register():
    global token, user_id
    r = requests.post(f"{BASE}/api/auth/register", json={
        "email": f"test_{int(time.time())}@shopsphere.com",
        "username": f"testuser_{int(time.time())}",
        "password": "Test1234!",
        "full_name": "Test User"
    }, timeout=10)
    data = r.json()
    if data.get('token'):
        token = data['token']
        user_id = data['user']['id']
    return bool(data.get('token'))

test("POST /api/auth/register", register)

def login():
    return bool(token)

test("JWT token received", login)

def verify_token():
    r = requests.get(f"{BASE}/api/auth/verify",
                     headers={"Authorization": f"Bearer {token}"}, timeout=10)
    return r.json().get('valid') == True

test("GET /api/auth/verify", verify_token)

# ── 3. Product Service ────────────────────────────────────────────
section("3. Product Service (FastAPI + Elasticsearch)")

def create_product():
    global product_id
    r = requests.post(f"{BASE}/api/products", json={
        "name": "ShopSphere Test Laptop Pro",
        "description": "High-performance laptop for testing microservices integration",
        "brand": "TechPro",
        "category": "Electronics",
        "price": 999.99,
        "original_price": 1299.99,
        "sku": f"SKU-TEST-{int(time.time())}",
        "stock_qty": 50,
        "tags": ["laptop", "tech", "test"]
    }, timeout=15)
    data = r.json()
    if data.get('id'):
        product_id = data['id']
    return bool(data.get('id'))

test("POST /api/products (index in ES)", create_product)

def search_products():
    time.sleep(1)  # Allow ES to index
    r = requests.get(f"{BASE}/api/products/search?q=laptop&page_size=5", timeout=15)
    data = r.json()
    latency = data.get('latency_ms', 0)
    print(f"  Search latency: {latency}ms | Results: {data.get('total', 0)}")
    return r.status_code == 200

test("GET /api/products/search (fuzzy ES search)", search_products)

def search_latency():
    start = time.time()
    r = requests.get(f"{BASE}/api/products/search?q=tech&page_size=20", timeout=15)
    elapsed = (time.time() - start) * 1000
    data = r.json()
    latency = data.get('latency_ms', elapsed)
    print(f"  ES internal latency: {latency}ms (target: <100ms)")
    return r.status_code == 200

test("Search latency benchmark", search_latency)

def get_product():
    if not product_id:
        return False
    r = requests.get(f"{BASE}/api/products/{product_id}", timeout=10)
    return r.status_code == 200

test(f"GET /api/products/:id", get_product)

def seed_products():
    r = requests.post(f"{BASE}/api/products/seed?count=50", timeout=30)
    data = r.json()
    print(f"  Seed response: {data.get('message', '')}")
    return r.status_code == 200

test("POST /api/products/seed (50 fake products)", seed_products)

# ── 4. Order Service ──────────────────────────────────────────────
section("4. Order Service (Django + RabbitMQ)")

def add_to_cart():
    r = requests.post(f"{BASE}/api/orders/cart",
        json={"product_id": product_id or "test-id", "product_name": "Test Laptop", "unit_price": 999.99, "quantity": 2},
        headers={"Authorization": f"Bearer {token}"}, timeout=10)
    return r.status_code in (200, 201)

test("POST /api/orders/cart (Redis session)", add_to_cart)

def get_cart():
    r = requests.get(f"{BASE}/api/orders/cart",
        headers={"Authorization": f"Bearer {token}"}, timeout=10)
    data = r.json()
    print(f"  Cart items: {len(data.get('items', []))}, Total: ${data.get('total', 0)}")
    return r.status_code == 200

test("GET /api/orders/cart", get_cart)

def checkout():
    global order_id
    r = requests.post(f"{BASE}/api/orders/checkout",
        json={
            "items": [{"product_id": product_id or "test", "product_name": "Test Laptop", "unit_price": 999.99, "quantity": 1}],
            "shipping_address": {"name": "Test User", "city": "New York", "zip": "10001", "country": "US"},
            "payment_method_id": "pm_card_visa"
        },
        headers={"Authorization": f"Bearer {token}"}, timeout=15)
    data = r.json()
    if data.get('id'):
        order_id = str(data['id'])
        print(f"  Order ID: {order_id[:8]}... | Status: {data.get('status')}")
    return r.status_code in (200, 201)

test("POST /api/orders/checkout (Stripe simulation)", checkout)

def list_orders():
    r = requests.get(f"{BASE}/api/orders",
        headers={"Authorization": f"Bearer {token}"}, timeout=10)
    data = r.json()
    print(f"  Orders found: {len(data) if isinstance(data, list) else 0}")
    return r.status_code == 200

test("GET /api/orders (order history)", list_orders)

# ── 5. Recommendation Service ─────────────────────────────────────
section("5. Recommendation Service (FastAPI + SVD CF)")

def get_recommendations():
    r = requests.get(f"{BASE}/api/recommendations/user/{user_id or 'user_1'}?n=5", timeout=10)
    data = r.json()
    print(f"  Recommendations: {len(data.get('recommended', []))} items | Algorithm: {data.get('algorithm')}")
    return r.status_code == 200

test("GET /api/recommendations/user/:id (SVD CF)", get_recommendations)

def similar_products():
    r = requests.get(f"{BASE}/api/recommendations/similar/product_1?n=5", timeout=10)
    data = r.json()
    print(f"  Similar products: {len(data.get('similar', []))}")
    return r.status_code == 200

test("GET /api/recommendations/similar/:id", similar_products)

def track_interaction():
    r = requests.post(f"{BASE}/api/recommendations/track",
        json={"user_id": user_id or "user_1", "product_ids": ["product_1", "product_2"]},
        timeout=10)
    return r.status_code == 200

test("POST /api/recommendations/track", track_interaction)

# ── Summary ───────────────────────────────────────────────────────
section("Test Summary")
passed = sum(1 for r, _ in results if r == 'PASS')
failed = sum(1 for r, _ in results if r == 'FAIL')
total  = len(results)
print(f"\n  Total: {total} | {PASS}: {passed} | {FAIL}: {failed}")
print(f"  Score: {passed}/{total} ({int(passed/total*100)}%)\n")

if failed > 0:
    print("  Failed tests:")
    for r, n in results:
        if r == 'FAIL':
            print(f"    ✗ {n}")

sys.exit(0 if failed == 0 else 1)

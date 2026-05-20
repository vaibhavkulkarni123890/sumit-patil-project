# ShopSphere — Scalable Marketplace with Recommendation Engine

**Built by Zaalima Development Pvt. Ltd.**

A production-grade microservices e-commerce platform featuring:
- ⚡ ElasticSearch-powered product search (<100ms on 1M records)
- 🤖 Collaborative Filtering recommendation engine (SVD Matrix Factorization)
- 🐇 Event-driven inventory via RabbitMQ
- 🛒 Redis-backed cart sessions
- 🔐 JWT authentication (Flask)
- 📦 Full order lifecycle (Django + Stripe)
- 🌐 API Gateway routing

---

## 🚀 Quick Start

```bash
# Option 1: Automated (recommended)
python start.py

# Option 2: Manual
docker compose up -d --build
```

**URLs after startup:**
| Service | URL |
|---|---|
| 🌐 Frontend | http://localhost:3000 |
| 🔌 API Gateway | http://localhost:8000 |
| 📚 Swagger Docs | http://localhost:8000/docs |
| 🔐 Auth Service | http://localhost:5001 |
| 🔍 Product Service | http://localhost:8001/docs |
| 📦 Order Service | http://localhost:8002 |
| 🤖 Recommendation | http://localhost:8003/docs |
| 🐇 RabbitMQ UI | http://localhost:15672 (shopsphere/rabbit123) |
| 🔍 Elasticsearch | http://localhost:9200 |

---

## 🧪 Running Tests

```bash
# Integration tests (requires services running)
python tests/test_integration.py

# Seed 1000 products for load testing
curl -X POST "http://localhost:8000/api/products/seed?count=1000"

# Search latency test
curl "http://localhost:8000/api/products/search?q=laptop" | python -m json.tool
```

---

## 🏗️ Architecture

```
Browser / Mobile
      │
  [Frontend - Next.js :3000]
      │
  [API Gateway - FastAPI :8000]
   ┌──┴─────────────────────┐
   │                         │
[Auth - Flask :5001]    [Product - FastAPI :8001]
[Order - Django :8002]  [Recommend - FastAPI :8003]
   │                         │
[PostgreSQL] [Redis]  [Elasticsearch] [RabbitMQ]
```

## 📋 Service Details

| Service | Framework | Key Tech | Responsibility |
|---|---|---|---|
| Auth | Flask | JWT, Redis, PostgreSQL | User registration, login, token validation |
| Product | FastAPI | Elasticsearch-DSL, Redis | Product catalog, fuzzy search, facets |
| Order | Django | RabbitMQ, Redis, Stripe | Cart, checkout, order management |
| Recommendation | FastAPI | NumPy SVD, Redis | CF-based product recommendations |
| API Gateway | FastAPI | httpx | Routing, health aggregation |

## 🔄 Event Flow (Order → RabbitMQ)

```
Checkout → ORDER_CREATED event → RabbitMQ exchange: shopsphere.orders
                                    ├── Inventory service (stock update)
                                    ├── Vendor notification
                                    └── Recommendation service (update interaction matrix)
```

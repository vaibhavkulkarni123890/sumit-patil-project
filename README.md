# ShopSphere — Scalable Marketplace with Recommendation Engine

**Built by Zaalima Development Pvt. Ltd.**

ShopSphere is a production-grade, highly scalable e-commerce microservices platform. It leverages modern architectural patterns to deliver high performance, real-time event processing, and intelligent product recommendations.

## 🌟 Key Features
- ⚡ **Elasticsearch-Powered Product Search:** Sub-100ms latency on millions of records with fuzzy matching.
- 🤖 **Collaborative Filtering Recommendation Engine:** SVD Matrix Factorization for personalized suggestions.
- 🐇 **Event-Driven Architecture:** RabbitMQ message broker for decoupled asynchronous operations (e.g., inventory updates, notifications).
- 🛒 **Fast Session & Cart Management:** Redis caching for lightning-fast cart operations.
- 🔐 **Secure Authentication:** JWT-based secure user authentication handling (Flask).
- 📦 **Robust Order Lifecycle:** Complete order management system (Django + Stripe integration).
- 🌐 **API Gateway:** Centralized routing and aggregation (FastAPI).

---

## 🏗️ Architecture Overview

```text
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

---

## 📋 Prerequisites

Before running the project, ensure you have the following installed on your machine:
- [Docker](https://docs.docker.com/get-docker/) (v20.10+)
- [Docker Compose](https://docs.docker.com/compose/install/) (v2.0+)
- [Python 3.9+](https://www.python.org/downloads/) (If running locally or testing scripts)
- [Git](https://git-scm.com/)

---

## 🚀 How to Execute (Run the Project)

The entire microservices architecture is containerized and orchestrated using Docker Compose.

### Step 1: Clone the Repository
```bash
git clone https://github.com/vaibhavkulkarni123890/sumit-patil-project.git
cd sumit-patil-project
```

### Step 2: Start the Services

You have two options to spin up the entire ecosystem:

**Option A: Automated Script (Recommended)**
We provide a Python script that ensures correct sequencing and health checks:
```bash
python start.py
```

**Option B: Manual Docker Compose**
Run the containers directly in detached mode, forcing a build of the images:
```bash
docker compose up -d --build
```

### Step 3: Verify Running Services

Once started, wait a minute for Elasticsearch, Postgres, and RabbitMQ to initialize. The services will be exposed at the following URLs:

| Service | URL | Default Credentials / Info |
|---|---|---|
| 🌐 Frontend | http://localhost:3000 | The Next.js web application interface |
| 🔌 API Gateway | http://localhost:8000 | The entry point for all API calls |
| 📚 Swagger Docs | http://localhost:8000/docs | Auto-generated OpenAPI documentation |
| 🔐 Auth Service | http://localhost:5001 | Handles JWT, registration, login |
| 🔍 Product Service | http://localhost:8001/docs | Product catalog and search APIs |
| 📦 Order Service | http://localhost:8002 | Cart checkout and order placement |
| 🤖 Recommendation | http://localhost:8003/docs | ML collaborative filtering APIs |
| 🐇 RabbitMQ UI | http://localhost:15672 | Username: `shopsphere` / Password: `rabbit123` |
| 🔍 Elasticsearch | http://localhost:9200 | Search engine cluster state |

### Step 4: Stop the Services
To gracefully stop all running containers, execute:
```bash
docker compose down
```

---

## 🧪 Testing and Seeding Data

After your environment is up and running, you can seed dummy data to test the recommendation engine and search latency.

### 1. Seed Products
Seed 1000 dummy products for load testing and search validation:
```bash
curl -X POST "http://localhost:8000/api/products/seed?count=1000"
```

### 2. Run Integration Tests
We have included a comprehensive test script that validates the API Gateway and downstream services:
```bash
python tests/test_integration.py
```

### 3. Test Search Latency
Test the Elasticsearch capabilities directly through the API Gateway:
```bash
curl "http://localhost:8000/api/products/search?q=laptop" | python -m json.tool
```

---

## 💻 Local Development (Without Docker)

If you wish to run a specific service locally for debugging:

1. **Start the Infrastructure Components via Docker:**
   ```bash
   docker compose up -d postgres redis elasticsearch rabbitmq
   ```
2. **Setup Python Virtual Environment:**
   ```bash
   python -m venv venv
   # Windows: venv\Scripts\activate
   # Mac/Linux: source venv/bin/activate
   ```
3. **Install Dependencies for a Service (e.g., API Gateway):**
   ```bash
   cd services/api_gateway
   pip install -r requirements.txt
   uvicorn main:app --reload --port 8000
   ```

## 🔄 Event-Driven Flow Example

The system heavily relies on event-driven architecture to keep services decoupled:

```text
Checkout (Order Service) 
  → emits ORDER_CREATED event 
  → to RabbitMQ exchange (`shopsphere.orders`)
        ├── Inventory Service (listens & updates stock)
        ├── Notification Service (listens & sends vendor email)
        └── Recommendation Service (listens & updates user interaction matrix)
```

#!/usr/bin/env python3
"""
ShopSphere Quick-Start Script
Checks prerequisites, builds and starts all services via Docker Compose.
"""
import subprocess, sys, time, urllib.request

def run(cmd, check=True):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"ERROR: {result.stderr}")
        sys.exit(1)
    return result

def wait_for(url, name, retries=30, delay=5):
    print(f"  Waiting for {name}...", end='', flush=True)
    for i in range(retries):
        try:
            urllib.request.urlopen(url, timeout=3)
            print(f" ✅ Ready!")
            return True
        except:
            print('.', end='', flush=True)
            time.sleep(delay)
    print(f" ❌ Timeout")
    return False

print("=" * 60)
print("  ShopSphere — Starting all microservices")
print("=" * 60)

# Check Docker
r = run("docker --version", check=False)
if r.returncode != 0:
    print("❌ Docker not found. Please install Docker Desktop.")
    sys.exit(1)
print(f"✅ Docker: {r.stdout.strip()}")

r = run("docker compose version", check=False)
if r.returncode != 0:
    print("❌ Docker Compose not found.")
    sys.exit(1)
print(f"✅ {r.stdout.strip()}")

print("\n📦 Building and starting services...")
run("docker compose up -d --build")

print("\n⏳ Waiting for services to be healthy...\n")
services = [
    ("http://localhost:5001/health", "Auth Service    (Flask)"),
    ("http://localhost:8001/health", "Product Service (FastAPI)"),
    ("http://localhost:8002/health", "Order Service   (Django)"),
    ("http://localhost:8003/health", "Recommendation  (FastAPI)"),
    ("http://localhost:8000/health", "API Gateway     (FastAPI)"),
    ("http://localhost:3000",        "Frontend        (Next.js)"),
]

all_ok = all(wait_for(url, name) for url, name in services)

print("\n" + "=" * 60)
if all_ok:
    print("🎉 ShopSphere is LIVE!")
    print("=" * 60)
    print("  🌐 Frontend:      http://localhost:3000")
    print("  🔌 API Gateway:   http://localhost:8000")
    print("  📚 API Docs:      http://localhost:8000/docs")
    print("  🐇 RabbitMQ UI:   http://localhost:15672")
    print("  🔍 Elasticsearch: http://localhost:9200")
    print("\n  Next steps:")
    print("  1. Open http://localhost:3000")
    print("  2. Click 'Seed 500 Products' to populate the catalog")
    print("  3. Register an account and try search + checkout")
    print("  4. Run tests: python tests/test_integration.py")
else:
    print("⚠️  Some services may still be starting. Check:")
    print("  docker compose logs -f")
print("=" * 60)

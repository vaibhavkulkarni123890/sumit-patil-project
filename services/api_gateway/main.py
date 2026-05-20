import os, logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx

from routers import auth, products, orders, recommendations

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

AUTH_URL   = os.environ.get("AUTH_SERVICE_URL",           "http://auth_service:5001")
PRODUCT_URL= os.environ.get("PRODUCT_SERVICE_URL",        "http://product_service:8001")
ORDER_URL  = os.environ.get("ORDER_SERVICE_URL",          "http://order_service:8002")
RECOM_URL  = os.environ.get("RECOMMENDATION_SERVICE_URL", "http://recommendation_service:8003")

http_client: httpx.AsyncClient = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global http_client
    http_client = httpx.AsyncClient(timeout=30.0)
    app.state.http = http_client
    app.state.services = {
        "auth":           AUTH_URL,
        "products":       PRODUCT_URL,
        "orders":         ORDER_URL,
        "recommendations": RECOM_URL,
    }
    yield
    await http_client.aclose()

app = FastAPI(
    title="ShopSphere API Gateway",
    description="Central API Gateway routing to all microservices",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,            prefix="/api/auth",            tags=["Auth"])
app.include_router(products.router,        prefix="/api/products",        tags=["Products"])
app.include_router(orders.router,          prefix="/api/orders",          tags=["Orders"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["Recommendations"])

@app.get("/health")
async def health(request: Request):
    """Aggregate health check across all downstream services."""
    results = {}
    for name, url in request.app.state.services.items():
        try:
            r = await request.app.state.http.get(f"{url}/health", timeout=5.0)
            results[name] = r.json()
        except Exception as e:
            results[name] = {"status": "unreachable", "error": str(e)}
    overall = "ok" if all(v.get("status") == "ok" for v in results.values()) else "degraded"
    return {"status": overall, "services": results}

@app.exception_handler(httpx.ConnectError)
async def connection_error_handler(request: Request, exc: httpx.ConnectError):
    return JSONResponse(
        status_code=503,
        content={"error": "Service temporarily unavailable", "detail": str(exc)}
    )

@app.exception_handler(httpx.TimeoutException)
async def timeout_handler(request: Request, exc: httpx.TimeoutException):
    return JSONResponse(
        status_code=504,
        content={"error": "Service timeout", "detail": "Downstream service took too long"}
    )

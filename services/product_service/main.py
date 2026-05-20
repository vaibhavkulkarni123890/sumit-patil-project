import os, asyncio, json, logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from elasticsearch import AsyncElasticsearch
from elasticsearch_dsl import connections

from routers import products, search, vendors, seed
from es_models import ProductIndex

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ES_URL   = os.environ.get("ELASTICSEARCH_URL", "http://localhost:9200")
es_client: AsyncElasticsearch = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global es_client
    # Connect to Elasticsearch
    es_client = AsyncElasticsearch([ES_URL])
    connections.create_connection(hosts=[ES_URL])
    # Wait for ES to be ready, then init index
    for attempt in range(20):
        try:
            info = await es_client.info()
            logger.info(f"Elasticsearch connected: {info['version']['number']}")
            break
        except Exception as e:
            logger.warning(f"ES not ready (attempt {attempt+1}): {e}")
            await asyncio.sleep(3)
    try:
        ProductIndex.init()
        logger.info("ProductIndex initialized in Elasticsearch")
    except Exception as e:
        logger.error(f"Failed to init ProductIndex: {e}")

    app.state.es = es_client
    yield

    await es_client.close()

app = FastAPI(
    title="ShopSphere - Product & Search Service",
    description="FastAPI service handling product catalog and Elasticsearch-powered search",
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

app.include_router(products.router, prefix="/api/products", tags=["Products"])
app.include_router(search.router,   prefix="/api/search",   tags=["Search"])
app.include_router(vendors.router,  prefix="/api/vendors",  tags=["Vendors"])
app.include_router(seed.router,     prefix="/api/seed",     tags=["Data Seeding"])

@app.get("/health")
async def health():
    return {"status": "ok", "service": "product_service"}

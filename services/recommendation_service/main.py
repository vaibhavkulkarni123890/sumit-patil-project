import os, json, logging, asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as aioredis

from routers import recommendations
from ml.collaborative_filter import CollaborativeFilter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

cf_model: CollaborativeFilter = None
redis_client = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global cf_model, redis_client

    redis_client = aioredis.from_url(
        os.environ.get('REDIS_URL', 'redis://:redis123@localhost:6379/3'),
        decode_responses=True
    )
    cf_model = CollaborativeFilter(redis_client=redis_client)
    await cf_model.load_or_train()

    app.state.cf_model      = cf_model
    app.state.redis_client  = redis_client

    # Start RabbitMQ listener in background
    asyncio.create_task(start_event_listener(app))

    yield
    await redis_client.aclose()


async def start_event_listener(app: FastAPI):
    """Listen for ORDER_CREATED events to update user-product interaction matrix."""
    import aio_pika
    rabbitmq_url = os.environ.get('RABBITMQ_URL', 'amqp://shopsphere:rabbit123@localhost:5672/')
    for attempt in range(15):
        try:
            connection = await aio_pika.connect_robust(rabbitmq_url)
            async with connection:
                channel  = await connection.channel()
                exchange = await channel.declare_exchange('shopsphere.orders', aio_pika.ExchangeType.TOPIC, durable=True)
                queue    = await channel.declare_queue('recommendation.order_events', durable=True)
                await queue.bind(exchange, routing_key='order.created')
                logger.info("Recommendation service listening for ORDER_CREATED events")

                async with queue.iterator() as q:
                    async for message in q:
                        async with message.process():
                            try:
                                data = json.loads(message.body)
                                await app.state.cf_model.record_purchase(
                                    user_id=data['user_id'],
                                    product_ids=[i['product_id'] for i in data.get('items', [])]
                                )
                            except Exception as e:
                                logger.error(f"Event processing error: {e}")
            break
        except Exception as e:
            logger.warning(f"RabbitMQ not ready (attempt {attempt+1}): {e}")
            await asyncio.sleep(5)

app = FastAPI(
    title="ShopSphere - Recommendation Service",
    description="Collaborative filtering ML microservice for personalized recommendations",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["Recommendations"])

@app.get("/health")
async def health():
    return {"status": "ok", "service": "recommendation_service"}

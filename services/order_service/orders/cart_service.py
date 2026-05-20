import json, logging
import redis
from django.conf import settings

logger = logging.getLogger(__name__)
_redis = None

def get_redis():
    global _redis
    if _redis is None:
        _redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis

CART_TTL = 86400  # 24 hours

def _cart_key(user_id: str) -> str:
    return f"cart:{user_id}"

def get_cart(user_id: str) -> list:
    r = get_redis()
    data = r.get(_cart_key(user_id))
    return json.loads(data) if data else []

def set_cart(user_id: str, items: list):
    r = get_redis()
    r.setex(_cart_key(user_id), CART_TTL, json.dumps(items))

def add_to_cart(user_id: str, item: dict) -> list:
    items = get_cart(user_id)
    for existing in items:
        if existing['product_id'] == item['product_id']:
            existing['quantity'] += item.get('quantity', 1)
            set_cart(user_id, items)
            return items
    items.append(item)
    set_cart(user_id, items)
    return items

def remove_from_cart(user_id: str, product_id: str) -> list:
    items = get_cart(user_id)
    items = [i for i in items if i['product_id'] != product_id]
    set_cart(user_id, items)
    return items

def clear_cart(user_id: str):
    get_redis().delete(_cart_key(user_id))

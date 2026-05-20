from fastapi import APIRouter, Request, Query

router = APIRouter()

@router.get("/user/{user_id}")
async def get_user_recommendations(
    user_id: str,
    request: Request,
    n: int = Query(default=10, ge=1, le=50)
):
    """Get personalized product recommendations for a user (Collaborative Filtering)."""
    cf = request.app.state.cf_model
    product_ids = cf.get_recommendations(user_id, n=n)
    return {
        'user_id':     user_id,
        'recommended': product_ids,
        'count':       len(product_ids),
        'algorithm':   'collaborative_filtering_svd'
    }

@router.get("/similar/{product_id}")
async def get_similar_products(
    product_id: str,
    request: Request,
    n: int = Query(default=10, ge=1, le=50)
):
    """'Users who bought this also bought' — item-item collaborative filtering."""
    cf = request.app.state.cf_model
    similar = cf.get_similar_products(product_id, n=n)
    return {
        'product_id': product_id,
        'similar':    similar,
        'count':      len(similar),
        'algorithm':  'item_item_cf_svd'
    }

@router.post("/track")
async def track_interaction(request: Request):
    """Track a user's product view/click for real-time recommendation updates."""
    data    = await request.json()
    user_id = data.get('user_id')
    product_ids = data.get('product_ids', [])
    if not user_id or not product_ids:
        return {'error': 'user_id and product_ids required'}
    cf = request.app.state.cf_model
    await cf.record_purchase(user_id=user_id, product_ids=product_ids)
    return {'message': 'Interaction recorded', 'user_id': user_id}

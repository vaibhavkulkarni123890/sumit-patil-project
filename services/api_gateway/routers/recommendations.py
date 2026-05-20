from fastapi import APIRouter, Request
from gateway_utils import proxy

router = APIRouter()

@router.get("/user/{user_id}")
async def user_recommendations(user_id: str, request: Request):
    url = f"{request.app.state.services['recommendations']}/api/recommendations/user/{user_id}"
    return await proxy(request, url)

@router.get("/similar/{product_id}")
async def similar_products(product_id: str, request: Request):
    url = f"{request.app.state.services['recommendations']}/api/recommendations/similar/{product_id}"
    return await proxy(request, url)

@router.post("/track")
async def track_interaction(request: Request):
    url = f"{request.app.state.services['recommendations']}/api/recommendations/track"
    return await proxy(request, url)

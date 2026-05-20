from fastapi import APIRouter, Request
from gateway_utils import proxy

router = APIRouter()

@router.get("/cart")
async def get_cart(request: Request):
    url = f"{request.app.state.services['orders']}/api/cart/"
    return await proxy(request, url)

@router.post("/cart")
async def add_to_cart(request: Request):
    url = f"{request.app.state.services['orders']}/api/cart/"
    return await proxy(request, url)

@router.delete("/cart")
async def clear_cart(request: Request):
    url = f"{request.app.state.services['orders']}/api/cart/"
    return await proxy(request, url)

@router.delete("/cart/{product_id}")
async def remove_cart_item(product_id: str, request: Request):
    url = f"{request.app.state.services['orders']}/api/cart/{product_id}/"
    return await proxy(request, url)

@router.post("/checkout")
async def checkout(request: Request):
    url = f"{request.app.state.services['orders']}/api/checkout/"
    return await proxy(request, url)

@router.get("")
async def list_orders(request: Request):
    url = f"{request.app.state.services['orders']}/api/orders/"
    return await proxy(request, url)

@router.get("/{order_id}")
async def get_order(order_id: str, request: Request):
    url = f"{request.app.state.services['orders']}/api/orders/{order_id}/"
    return await proxy(request, url)

@router.delete("/{order_id}")
async def cancel_order(order_id: str, request: Request):
    url = f"{request.app.state.services['orders']}/api/orders/{order_id}/"
    return await proxy(request, url)

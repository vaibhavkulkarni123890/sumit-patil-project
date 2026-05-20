from fastapi import APIRouter, Request, Query
from gateway_utils import proxy

router = APIRouter()

@router.get("")
async def list_products(request: Request):
    url = f"{request.app.state.services['products']}/api/products"
    return await proxy(request, url)

@router.post("")
async def create_product(request: Request):
    url = f"{request.app.state.services['products']}/api/products"
    return await proxy(request, url)

@router.get("/search")
async def search(request: Request):
    url = f"{request.app.state.services['products']}/api/search"
    return await proxy(request, url)

@router.post("/seed")
async def seed(request: Request):
    url = f"{request.app.state.services['products']}/api/seed/products"
    return await proxy(request, url)

@router.get("/{product_id}")
async def get_product(product_id: str, request: Request):
    url = f"{request.app.state.services['products']}/api/products/{product_id}"
    return await proxy(request, url)

@router.put("/{product_id}")
async def update_product(product_id: str, request: Request):
    url = f"{request.app.state.services['products']}/api/products/{product_id}"
    return await proxy(request, url)

@router.delete("/{product_id}")
async def delete_product(product_id: str, request: Request):
    url = f"{request.app.state.services['products']}/api/products/{product_id}"
    return await proxy(request, url)

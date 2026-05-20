import os, json, uuid
from fastapi import APIRouter, HTTPException, Request, Depends
from elasticsearch_dsl import Q
from es_models import ProductIndex
from schemas import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter()

def get_es(request: Request):
    return request.app.state.es

def _doc_to_response(hit) -> dict:
    src = hit.to_dict()
    src['id'] = hit.meta.id
    src.setdefault('subcategory', '')
    src.setdefault('original_price', src.get('price'))
    src.setdefault('discount_pct', 0.0)
    src.setdefault('vendor_id', None)
    src.setdefault('vendor_name', 'ShopSphere')
    src.setdefault('rating', 0.0)
    src.setdefault('review_count', 0)
    src.setdefault('tags', [])
    src.setdefault('is_active', True)
    src.setdefault('image_url', '')
    src.setdefault('created_at', None)
    return src


@router.post("", status_code=201)
async def create_product(product: ProductCreate):
    """Create and index a new product in Elasticsearch."""
    doc_id = str(uuid.uuid4())
    discount = 0.0
    if product.original_price and product.original_price > product.price:
        discount = round((1 - product.price / product.original_price) * 100, 1)

    p = ProductIndex(
        meta={'id': doc_id},
        name=product.name,
        description=product.description,
        brand=product.brand,
        category=product.category,
        subcategory=product.subcategory,
        price=product.price,
        original_price=product.original_price or product.price,
        discount_pct=discount,
        vendor_id=product.vendor_id,
        vendor_name=product.vendor_name,
        sku=product.sku,
        stock_qty=product.stock_qty,
        rating=product.rating,
        review_count=product.review_count,
        tags=product.tags,
        images=[{'url': product.image_url, 'alt_text': product.name}] if product.image_url else [],
        is_active=True,
    )
    p.save()
    return {'id': doc_id, 'message': 'Product created and indexed'}


@router.get("/{product_id}")
async def get_product(product_id: str):
    """Fetch a single product by ID from Elasticsearch."""
    try:
        hit = ProductIndex.get(id=product_id)
        return _doc_to_response(hit)
    except Exception:
        raise HTTPException(status_code=404, detail="Product not found")


@router.put("/{product_id}")
async def update_product(product_id: str, update: ProductUpdate):
    try:
        hit = ProductIndex.get(id=product_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = {k: v for k, v in update.model_dump().items() if v is not None}
    hit.update(**update_data)
    return {'id': product_id, 'message': 'Product updated'}


@router.delete("/{product_id}")
async def delete_product(product_id: str):
    try:
        hit = ProductIndex.get(id=product_id)
        hit.delete()
        return {'message': 'Product deleted'}
    except Exception:
        raise HTTPException(status_code=404, detail="Product not found")


@router.get("")
async def list_products(page: int = 1, page_size: int = 20, category: str = None):
    """List products with optional category filter."""
    s = ProductIndex.search()
    if category:
        s = s.filter('term', category=category)
    s = s.filter('term', is_active=True)
    s = s[(page - 1) * page_size: page * page_size]
    response = s.execute()
    return {
        'total': response.hits.total.value,
        'page': page,
        'page_size': page_size,
        'results': [_doc_to_response(hit) for hit in response]
    }

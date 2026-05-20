import time
from fastapi import APIRouter, Query
from elasticsearch_dsl import Q
from es_models import ProductIndex

router = APIRouter()

def _doc_to_response(hit) -> dict:
    src = hit.to_dict()
    src['id'] = hit.meta.id
    src['score'] = hit.meta.score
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


@router.get("")
async def search_products(
    q:         str   = Query(default="", description="Full-text search query"),
    category:  str   = Query(default=None),
    brand:     str   = Query(default=None),
    min_price: float = Query(default=None),
    max_price: float = Query(default=None),
    sort_by:   str   = Query(default="relevance"),
    page:      int   = Query(default=1, ge=1),
    page_size: int   = Query(default=20, ge=1, le=100),
):
    """
    Elasticsearch-powered search with:
    - Full-text fuzzy matching across name, description, brand
    - Category / brand filtering
    - Price range filtering
    - Relevance / price sorting
    - Pagination
    Target: <100ms for 1M records
    """
    start_time = time.monotonic()

    s = ProductIndex.search()
    s = s.filter('term', is_active=True)

    # ── Full-text query ──────────────────────────────────────────────
    if q:
        s = s.query(
            Q('multi_match',
              query=q,
              fields=['name^3', 'brand^2', 'description', 'tags', 'category'],
              type='best_fields',
              fuzziness='AUTO',
              minimum_should_match='75%')
        )

    # ── Filters ──────────────────────────────────────────────────────
    if category:
        s = s.filter('term', category=category)
    if brand:
        s = s.filter('term', brand=brand)
    if min_price is not None or max_price is not None:
        price_range = {}
        if min_price is not None:
            price_range['gte'] = min_price
        if max_price is not None:
            price_range['lte'] = max_price
        s = s.filter('range', price=price_range)

    # ── Sorting ──────────────────────────────────────────────────────
    if sort_by == 'price_asc':
        s = s.sort('price')
    elif sort_by == 'price_desc':
        s = s.sort('-price')
    elif sort_by == 'rating':
        s = s.sort('-rating', '-review_count')
    # else: relevance (default ES scoring)

    # ── Pagination ───────────────────────────────────────────────────
    offset = (page - 1) * page_size
    s = s[offset: offset + page_size]

    # ── Aggregations (facets) ─────────────────────────────────────────
    s.aggs.bucket('categories', 'terms', field='category', size=20)
    s.aggs.bucket('brands',     'terms', field='brand',    size=20)
    s.aggs.metric('min_price',  'min',   field='price')
    s.aggs.metric('max_price',  'max',   field='price')

    response  = s.execute()
    elapsed_ms = round((time.monotonic() - start_time) * 1000, 2)

    return {
        'query':     q,
        'total':     response.hits.total.value,
        'page':      page,
        'page_size': page_size,
        'latency_ms': elapsed_ms,
        'results':   [_doc_to_response(hit) for hit in response],
        'facets': {
            'categories': [{'key': b.key, 'count': b.doc_count} for b in response.aggregations.categories.buckets],
            'brands':     [{'key': b.key, 'count': b.doc_count} for b in response.aggregations.brands.buckets],
            'price_range': {
                'min': response.aggregations.min_price.value,
                'max': response.aggregations.max_price.value,
            }
        }
    }

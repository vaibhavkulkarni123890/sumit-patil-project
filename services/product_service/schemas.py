from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class ProductCreate(BaseModel):
    name:           str
    description:    str
    brand:          str
    category:       str
    subcategory:    Optional[str] = ""
    price:          float
    original_price: Optional[float] = None
    sku:            str
    stock_qty:      int = 0
    tags:           List[str] = []
    vendor_id:      Optional[str] = None
    vendor_name:    Optional[str] = "ShopSphere"
    rating:         Optional[float] = 0.0
    review_count:   Optional[int]  = 0
    image_url:      Optional[str]  = ""

class ProductUpdate(BaseModel):
    name:           Optional[str]   = None
    description:    Optional[str]   = None
    price:          Optional[float] = None
    stock_qty:      Optional[int]   = None
    is_active:      Optional[bool]  = None

class ProductResponse(BaseModel):
    id:             str
    name:           str
    description:    str
    brand:          str
    category:       str
    subcategory:    str
    price:          float
    original_price: Optional[float]
    discount_pct:   Optional[float]
    vendor_id:      Optional[str]
    vendor_name:    Optional[str]
    sku:            str
    stock_qty:      int
    rating:         float
    review_count:   int
    tags:           List[str]
    is_active:      bool
    image_url:      Optional[str]
    created_at:     Optional[str]

class SearchQuery(BaseModel):
    q:          str = ""
    category:   Optional[str] = None
    brand:      Optional[str] = None
    min_price:  Optional[float] = None
    max_price:  Optional[float] = None
    sort_by:    Optional[str] = "relevance"  # relevance | price_asc | price_desc | rating
    page:       int = 1
    page_size:  int = 20

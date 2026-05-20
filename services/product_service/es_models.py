from elasticsearch_dsl import Document, Text, Keyword, Float, Integer, Date, Boolean, InnerDoc, Nested
from datetime import datetime

class ProductImage(InnerDoc):
    url     = Keyword()
    alt_text = Text()

class ProductIndex(Document):
    """Elasticsearch mapping for Product documents."""
    name        = Text(analyzer='standard', fields={'keyword': Keyword()})
    description = Text(analyzer='standard')
    brand       = Keyword()
    category    = Keyword()
    subcategory = Keyword()
    price       = Float()
    original_price = Float()
    discount_pct   = Float()
    vendor_id   = Keyword()
    vendor_name = Keyword()
    sku         = Keyword()
    stock_qty   = Integer()
    rating      = Float()
    review_count = Integer()
    tags        = Keyword(multi=True)
    images      = Nested(ProductImage)
    is_active   = Boolean()
    created_at  = Date()

    class Index:
        name = 'products'
        settings = {
            'number_of_shards': 1,
            'number_of_replicas': 0,
            'refresh_interval': '1s'
        }

    def save(self, **kwargs):
        self.created_at = datetime.utcnow()
        return super().save(**kwargs)

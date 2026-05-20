import random, asyncio, uuid
from fastapi import APIRouter, BackgroundTasks
from faker import Faker
from es_models import ProductIndex

router = APIRouter()
fake = Faker()

CATEGORIES = [
    "Electronics", "Clothing", "Home & Garden", "Sports", "Books",
    "Toys", "Beauty", "Automotive", "Food & Grocery", "Jewelry"
]
BRANDS = [
    "TechPro", "StyleX", "HomeComfort", "SportsPeak", "LitWorld",
    "PlayFun", "GlowBeauty", "AutoElite", "FreshFarm", "LuxGems",
    "Samsung", "Apple", "Sony", "Nike", "Adidas", "IKEA", "Zara"
]

def generate_product_batch(batch_size: int = 500):
    """Generate and index a batch of fake products."""
    operations = []
    for _ in range(batch_size):
        category = random.choice(CATEGORIES)
        brand    = random.choice(BRANDS)
        price    = round(random.uniform(5.0, 2000.0), 2)
        orig     = round(price * random.uniform(1.0, 1.5), 2)
        doc_id   = str(uuid.uuid4())
        p = ProductIndex(
            meta={'id': doc_id},
            name=f"{brand} {fake.catch_phrase()[:40]}",
            description=fake.text(max_nb_chars=300),
            brand=brand,
            category=category,
            subcategory=fake.word(),
            price=price,
            original_price=orig,
            discount_pct=round((1 - price / orig) * 100, 1),
            vendor_id=str(uuid.uuid4()),
            vendor_name=fake.company(),
            sku=fake.ean(length=13),
            stock_qty=random.randint(0, 500),
            rating=round(random.uniform(1.0, 5.0), 1),
            review_count=random.randint(0, 5000),
            tags=[fake.word() for _ in range(random.randint(2, 6))],
            is_active=random.random() > 0.05,
        )
        p.save()
    return batch_size


@router.post("/products")
async def seed_products(count: int = 1000, background_tasks: BackgroundTasks = None):
    """
    Seed Elasticsearch with fake product data.
    Use count=1000 for demo; scale to 1,000,000 in production load tests.
    """
    def do_seed():
        batch_size = 500
        batches = max(1, count // batch_size)
        total = 0
        for i in range(batches):
            actual = batch_size if i < batches - 1 else count - total
            total += generate_product_batch(actual)
        return total

    if background_tasks:
        background_tasks.add_task(do_seed)
        return {'message': f'Seeding {count} products in background...'}
    else:
        total = do_seed()
        return {'message': f'Seeded {total} products successfully'}

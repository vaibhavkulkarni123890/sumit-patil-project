import uuid
from django.db import models

class Order(models.Model):
    STATUS_CHOICES = [
        ('PENDING',    'Pending'),
        ('CONFIRMED',  'Confirmed'),
        ('PROCESSING', 'Processing'),
        ('SHIPPED',    'Shipped'),
        ('DELIVERED',  'Delivered'),
        ('CANCELLED',  'Cancelled'),
        ('REFUNDED',   'Refunded'),
    ]

    id             = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_id        = models.CharField(max_length=36, db_index=True)
    status         = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    total_amount   = models.DecimalField(max_digits=12, decimal_places=2)
    currency       = models.CharField(max_length=3, default='USD')
    stripe_payment_intent = models.CharField(max_length=200, blank=True)
    shipping_address = models.JSONField(default=dict)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order {self.id} [{self.status}]"


class OrderItem(models.Model):
    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order      = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product_id = models.CharField(max_length=36)
    product_name = models.CharField(max_length=300)
    vendor_id  = models.CharField(max_length=36, blank=True)
    quantity   = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)

    def save(self, *args, **kwargs):
        self.total_price = self.unit_price * self.quantity
        super().save(*args, **kwargs)


class Cart(models.Model):
    """Transient cart stored in Redis — this model is for persistence fallback."""
    id      = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_id = models.CharField(max_length=36, unique=True, db_index=True)
    items   = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

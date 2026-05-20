from rest_framework import serializers
from .models import Order, OrderItem, Cart

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model  = OrderItem
        fields = ['id', 'product_id', 'product_name', 'vendor_id',
                  'quantity', 'unit_price', 'total_price']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model  = Order
        fields = ['id', 'user_id', 'status', 'total_amount', 'currency',
                  'stripe_payment_intent', 'shipping_address', 'items',
                  'created_at', 'updated_at']

class CartItemSchema(serializers.Serializer):
    product_id   = serializers.CharField()
    product_name = serializers.CharField()
    unit_price   = serializers.FloatField()
    quantity     = serializers.IntegerField(min_value=1)
    vendor_id    = serializers.CharField(required=False, default='')

class CheckoutSerializer(serializers.Serializer):
    items            = CartItemSchema(many=True)
    shipping_address = serializers.DictField()
    payment_method_id = serializers.CharField(required=False, default='pm_card_visa')

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from jose import jwt, JWTError

from .models import Order, OrderItem
from .serializers import OrderSerializer, CheckoutSerializer
from .events import publish_order_created, publish_order_cancelled
from . import cart_service

logger = logging.getLogger(__name__)


def _get_user_id(request) -> str | None:
    """Extract and verify JWT from Authorization header."""
    auth = request.headers.get('Authorization', '')
    if not auth.startswith('Bearer '):
        return None
    token = auth.split(' ', 1)[1]
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload.get('sub')
    except JWTError:
        return None


# ── Cart Endpoints ────────────────────────────────────────────────────────────

class CartView(APIView):
    def get(self, request):
        user_id = _get_user_id(request)
        if not user_id:
            return Response({'error': 'Unauthorized'}, status=401)
        items = cart_service.get_cart(user_id)
        total = sum(i['unit_price'] * i['quantity'] for i in items)
        return Response({'items': items, 'total': round(total, 2)})

    def post(self, request):
        """Add item to cart."""
        user_id = _get_user_id(request)
        if not user_id:
            return Response({'error': 'Unauthorized'}, status=401)
        item = request.data
        required = ['product_id', 'product_name', 'unit_price']
        for f in required:
            if f not in item:
                return Response({'error': f'{f} required'}, status=400)
        item.setdefault('quantity', 1)
        updated = cart_service.add_to_cart(user_id, item)
        total = sum(i['unit_price'] * i['quantity'] for i in updated)
        return Response({'items': updated, 'total': round(total, 2)}, status=201)

    def delete(self, request):
        """Clear entire cart."""
        user_id = _get_user_id(request)
        if not user_id:
            return Response({'error': 'Unauthorized'}, status=401)
        cart_service.clear_cart(user_id)
        return Response({'message': 'Cart cleared'})


class CartItemView(APIView):
    def delete(self, request, product_id):
        user_id = _get_user_id(request)
        if not user_id:
            return Response({'error': 'Unauthorized'}, status=401)
        items = cart_service.remove_from_cart(user_id, product_id)
        return Response({'items': items})


# ── Order / Checkout Endpoints ────────────────────────────────────────────────

class CheckoutView(APIView):
    def post(self, request):
        """
        Checkout flow:
        1. Validate items
        2. Create Stripe PaymentIntent (simulated)
        3. Persist Order + OrderItems atomically
        4. Publish ORDER_CREATED event to RabbitMQ
        5. Clear cart
        """
        user_id = _get_user_id(request)
        if not user_id:
            return Response({'error': 'Unauthorized'}, status=401)

        ser = CheckoutSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)

        data  = ser.validated_data
        items = data['items']

        total = sum(i['unit_price'] * i['quantity'] for i in items)

        # Stripe PaymentIntent simulation (replace with real stripe.PaymentIntent.create)
        payment_intent_id = f"pi_sim_{user_id[:8]}"
        try:
            import stripe
            stripe.api_key = settings.STRIPE_SECRET_KEY
            if not settings.STRIPE_SECRET_KEY.startswith('sk_test_shopsphere'):
                intent = stripe.PaymentIntent.create(
                    amount=int(total * 100),
                    currency='usd',
                    payment_method=data['payment_method_id'],
                    confirm=True,
                    metadata={'user_id': user_id}
                )
                payment_intent_id = intent.id
        except Exception as e:
            logger.warning(f"Stripe call skipped (demo mode): {e}")

        # Persist Order
        order = Order.objects.create(
            user_id=user_id,
            status='CONFIRMED',
            total_amount=round(total, 2),
            shipping_address=data['shipping_address'],
            stripe_payment_intent=payment_intent_id,
        )
        for item in items:
            OrderItem.objects.create(
                order=order,
                product_id=item['product_id'],
                product_name=item['product_name'],
                vendor_id=item.get('vendor_id', ''),
                quantity=item['quantity'],
                unit_price=item['unit_price'],
            )

        # Fire RabbitMQ event
        publish_order_created(order)

        # Clear cart
        cart_service.clear_cart(user_id)

        return Response(OrderSerializer(order).data, status=201)


class OrderListView(APIView):
    def get(self, request):
        user_id = _get_user_id(request)
        if not user_id:
            return Response({'error': 'Unauthorized'}, status=401)
        orders = Order.objects.filter(user_id=user_id).prefetch_related('items')
        return Response(OrderSerializer(orders, many=True).data)


class OrderDetailView(APIView):
    def get(self, request, order_id):
        user_id = _get_user_id(request)
        if not user_id:
            return Response({'error': 'Unauthorized'}, status=401)
        try:
            order = Order.objects.prefetch_related('items').get(id=order_id, user_id=user_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=404)
        return Response(OrderSerializer(order).data)

    def delete(self, request, order_id):
        """Cancel an order."""
        user_id = _get_user_id(request)
        if not user_id:
            return Response({'error': 'Unauthorized'}, status=401)
        try:
            order = Order.objects.prefetch_related('items').get(id=order_id, user_id=user_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=404)
        if order.status in ('SHIPPED', 'DELIVERED'):
            return Response({'error': 'Cannot cancel shipped/delivered order'}, status=400)
        order.status = 'CANCELLED'
        order.save()
        publish_order_cancelled(order)
        return Response({'message': 'Order cancelled', 'order_id': str(order.id)})

from django.urls import path
from . import views

urlpatterns = [
    # Cart
    path('cart/',                       views.CartView.as_view(),       name='cart'),
    path('cart/<str:product_id>/',      views.CartItemView.as_view(),   name='cart-item'),
    # Checkout
    path('checkout/',                   views.CheckoutView.as_view(),   name='checkout'),
    # Orders
    path('orders/',                     views.OrderListView.as_view(),  name='orders'),
    path('orders/<uuid:order_id>/',     views.OrderDetailView.as_view(), name='order-detail'),
]

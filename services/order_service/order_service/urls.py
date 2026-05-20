from django.urls import path, include

urlpatterns = [
    path('api/', include('orders.urls')),
]

# Health check
from django.http import JsonResponse
def health(request):
    return JsonResponse({'status': 'ok', 'service': 'order_service'})

urlpatterns += [path('health', health)]

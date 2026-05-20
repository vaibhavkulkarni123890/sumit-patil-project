import json, logging
import pika
from django.conf import settings

logger = logging.getLogger(__name__)

def publish_event(exchange: str, routing_key: str, payload: dict):
    """
    Publish an event to RabbitMQ.
    This decouples order processing from inventory & notification services.
    """
    try:
        params = pika.URLParameters(settings.RABBITMQ_URL)
        params.socket_timeout = 5
        connection = pika.BlockingConnection(params)
        channel    = connection.channel()

        channel.exchange_declare(exchange=exchange, exchange_type='topic', durable=True)
        channel.basic_publish(
            exchange=exchange,
            routing_key=routing_key,
            body=json.dumps(payload),
            properties=pika.BasicProperties(
                delivery_mode=2,          # persistent message
                content_type='application/json',
            )
        )
        connection.close()
        logger.info(f"Published event [{routing_key}] to exchange [{exchange}]")
    except Exception as e:
        logger.error(f"RabbitMQ publish failed: {e}")
        # Fail gracefully — order is still saved in DB


def publish_order_created(order):
    """Fire ORDER_CREATED event — triggers inventory update + vendor notification."""
    payload = {
        'event':    'ORDER_CREATED',
        'order_id': str(order.id),
        'user_id':  order.user_id,
        'status':   order.status,
        'total':    float(order.total_amount),
        'items': [
            {
                'product_id':  item.product_id,
                'quantity':    item.quantity,
                'vendor_id':   item.vendor_id,
            }
            for item in order.items.all()
        ]
    }
    publish_event('shopsphere.orders', 'order.created', payload)


def publish_order_cancelled(order):
    """Fire ORDER_CANCELLED event — triggers inventory restore."""
    payload = {
        'event':    'ORDER_CANCELLED',
        'order_id': str(order.id),
        'user_id':  order.user_id,
        'items': [
            {'product_id': item.product_id, 'quantity': item.quantity}
            for item in order.items.all()
        ]
    }
    publish_event('shopsphere.orders', 'order.cancelled', payload)

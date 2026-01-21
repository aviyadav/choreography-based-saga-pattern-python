# order_service.py
import pika


def create_order(data):
    # Perform local transaction: Create order in PENDING state in local DB
    print(f"Order Service: Created order {data['order_id']} (PENDING)")

    # Publish 'ORDER_CREATED' event
    connection = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
    channel = connection.channel()

    channel.exchange_declare(exchange="saga_events", exchange_type="fanout")
    channel.basic_publish(
        exchange="saga_events",
        routing_key="",
        body=f"ORDER_CREATED:{data['order_id']}".encode(),
    )
    connection.close()

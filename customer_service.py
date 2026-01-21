# customer_service.py
import pika


def consume_events():
    connection = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
    channel = connection.channel()

    channel.exchange_declare(exchange="saga_events", exchange_type="fanout")
    queue_name = channel.queue_declare("", exclusive=True).method.queue
    channel.queue_bind(exchange="saga_events", queue=queue_name)

    def callback(ch, method, properties, body):
        event = body.decode()
        if event.startswith("ORDER_CREATED"):
            order_id = event.split(":")[1]

            # Perform local transcation: Reverse credit
            print(f"Customer Service: Reserving credit for order {order_id}...")
            # Simulate success/failure and publish outcome
            outcome_event = f"CREDIT_RESERVED:{order_id}"  # or CREDIT_FAILED
            channel.basic_publish(
                exchange="saga_events", routing_key="", body=outcome_event.encode()
            )

    channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=True)
    channel.start_consuming()

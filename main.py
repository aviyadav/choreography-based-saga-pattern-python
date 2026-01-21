# main.py
"""
Main application demonstrating the choreography-based saga pattern.
This file orchestrates order creation and event consumption across services.
Uses multiprocessing for parallel order processing.
"""

import multiprocessing
import random
import threading
import time
import uuid
from order_service import create_order
from customer_service import consume_events


def run_customer_service():
    """Run the customer service event consumer in a background thread."""
    print("Starting Customer Service consumer...")
    try:
        consume_events()
    except Exception as e:
        print(f"Customer Service error: {e}")


def create_sample_order():
    """Create a sample order with generated data."""
    order_data = {
        "order_id": str(uuid.uuid4())[:8],
        "customer_id": f"CUST-{uuid.uuid4().hex[:6].upper()}",
        "amount": round(random.uniform(50.0, 500.0), 2),
        "items": [
            {"product_id": "PROD-001", "quantity": 2, "price": 29.99},
            {"product_id": "PROD-002", "quantity": 1, "price": 49.99},
        ],
        "shipping_address": {
            "street": "123 Main St",
            "city": "Anytown",
            "state": "CA",
            "zip": "12345"
        }
    }
    return order_data


def process_single_order(order_data):
    """
    Process a single order in a separate process.
    Returns result dict with order_id and status.
    """
    process_name = multiprocessing.current_process().name
    print(f"\n[{process_name}] Processing order {order_data['order_id']}")
    print(f"  Customer: {order_data['customer_id']}")
    print(f"  Amount: ${order_data['amount']}")
    
    try:
        create_order(order_data)
        return {
            "order_id": order_data["order_id"],
            "status": "SUCCESS",
            "message": "Order event published successfully"
        }
    except Exception as e:
        return {
            "order_id": order_data["order_id"],
            "status": "FAILED",
            "message": str(e)
        }


def main():
    """
    Main entry point for the saga pattern demonstration.
    Uses multiprocessing to process multiple orders in parallel.
    
    Prerequisites:
    - RabbitMQ server running on localhost (default port 5672)
    - Install pika: pip install pika
    
    To run:
    1. Start RabbitMQ server
    2. Run this script: python main.py
    """
    print("=" * 60)
    print("Choreography-Based Saga Pattern Demo")
    print("Using Multiprocessing for Parallel Order Processing")
    print("=" * 60)
    
    # Start customer service consumer in a background thread
    consumer_thread = threading.Thread(target=run_customer_service, daemon=True)
    consumer_thread.start()
    
    # Give the consumer time to connect and set up
    time.sleep(1)
    
    # Generate orders
    num_orders = 10
    orders = [create_sample_order() for _ in range(num_orders)]
    
    print(f"\n--- Creating {num_orders} Orders in Parallel ---\n")
    
    # Determine number of worker processes
    num_workers = min(multiprocessing.cpu_count(), len(orders))
    print(f"Using {num_workers} worker processes\n")
    
    # Process orders in parallel using multiprocessing Pool
    with multiprocessing.Pool(processes=num_workers) as pool:
        results = pool.map(process_single_order, orders)
    
    print("\n--- Waiting for events to be processed ---\n")
    
    # Keep the main thread alive to allow event processing
    try:
        time.sleep(3)
    except KeyboardInterrupt:
        print("\nShutting down...")
    
    # Print summary
    print("\n" + "=" * 60)
    print("Order Processing Summary")
    print("=" * 60)
    
    successful = sum(1 for r in results if r["status"] == "SUCCESS")
    failed = sum(1 for r in results if r["status"] == "FAILED")
    
    print(f"Total Orders: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    
    print("\nDetailed Results:")
    for result in results:
        status_icon = "✓" if result["status"] == "SUCCESS" else "✗"
        print(f"  [{status_icon}] Order {result['order_id']}: {result['status']} - {result['message']}")
    
    print("\n" + "=" * 60)
    print("Demo completed")
    print("=" * 60)


if __name__ == "__main__":
    main()

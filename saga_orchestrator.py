# saga_orchestrator.py
import multiprocessing
import random


class OrderProcessingSaga:
    def __init__(self, order_data) -> None:
        self.order_data = order_data
        self.state = "STARTED"
        self.transactions = []

    def run(self):
        try:
            self._execute_step(
                "Reserve Stock", self._reserve_stock, self._compensate_stock
            )
            self._execute_step(
                "Charge Customer", self._charge_customer, self._compensate_payment
            )
            self._execute_step(
                "Ship Products", self._ship_products, self._compensate_shipping
            )
            self.state = "COMPLETED"
            print(f"Saga: Order {self.order_data['order_id']} {self.state}")
        except Exception as e:
            print(f"Saga: Failed at {e}. Starting rollback...")
            self._rollback()
            self.state = "FAILED"

    def _execute_step(self, name, action, compensation):
        print(f"Saga Orchestrator: Executing {name}...")
        try:
            action(self.order_data)
            self.transactions.append(compensation)  # Add compensation action to list
        except Exception as e:
            raise Exception(name) from e

    def _rollback(self):
        # Execute compensating transactions in reverse order
        for compensation in reversed(self.transactions):
            compensation(self.order_data)

    # Mock Microservice Actions
    def _reserve_stock(self, data):
        print(f"Stock Service: Stock reserved for order {data['order_id']}")
        # if failure: raise Exception("Stock reservation failed")

    def _compensate_stock(self, data):
        print(
            f"Stock Service: Compensating/unreserving stock for order {data['order_id']}"
        )

    def _charge_customer(self, data):
        print(f"Payment Service: Customer charged for order {data['order_id']}")
        # if failure: raise Exception("Payment failed")

    def _compensate_payment(self, data):
        print(
            f"Payment Service: Compensating/refunding payment for order {data['order_id']}"
        )

    def _ship_products(self, data):
        print(f"Shipping Service: Products shipped for order {data['order_id']}")
        # if failure: raise Exception("Shipping failed")

    def _compensate_shipping(self, data):
        # Shipping compensation (e.g., cancel shipment request if not too late)
        print(f"Shipping Service: Compensating shipping for order {data['order_id']}")


# Usage
# Generate 50 orders dynamically
orders = [
    {
        "order_id": f"{1000 + i}",
        "customer_id": f"CUST-{chr(65 + (i % 26))}{i // 26}",
        "amount": round(random.uniform(25.0, 500.0), 2),
    }
    for i in range(50)
]


def process_order(order_data):
    """Process a single order through the saga and return result."""
    saga = OrderProcessingSaga(order_data)
    saga.run()
    return {"order_id": order_data["order_id"], "state": saga.state}


def main():
    print("=" * 60)
    print("Processing 50 Orders in Parallel with Multiprocessing")
    print("=" * 60)

    # Use multiprocessing Pool for true parallel execution across CPU cores
    num_workers = min(multiprocessing.cpu_count(), len(orders))
    print(f"Using {num_workers} worker processes\n")

    with multiprocessing.Pool(processes=num_workers) as pool:
        # Map orders to worker processes
        results = pool.map(process_order, orders)

    print("\n" + "=" * 60)
    print("Summary of All Orders")
    print("=" * 60)

    completed = sum(1 for r in results if r["state"] == "COMPLETED")
    failed = sum(1 for r in results if r["state"] == "FAILED")

    print(f"Total Orders: {len(results)}")
    print(f"Completed: {completed}")
    print(f"Failed: {failed}")

    print("\nDetailed Results:")
    for result in sorted(results, key=lambda x: x["order_id"]):
        print(f"  Order {result['order_id']}: {result['state']}")

    print("\nAll orders processed in parallel using multiprocessing")


if __name__ == "__main__":
    main()

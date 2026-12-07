from abc import ABC, abstractmethod
from typing import List
from enum import Enum

# ==========================================
# 1. SINGLETON PATTERN
# Guarantees only ONE instance of the Database Manager exists.
# ==========================================
class DatabaseManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance.connection_string = "postgresql://admin:secret@localhost:5432/orders"
            print("[DB] Initialized new database connection.")
        return cls._instance

    def save_order(self, order_id: str, status: str):
        print(f"[DB] Saved Order {order_id} with status: {status}")

# ==========================================
# 2. FACTORY METHOD PATTERN
# Generates polymorphic payment handlers based on input.
# ==========================================
class PaymentHandler(ABC):
    @abstractmethod
    def process(self, amount: float):
        pass

class CreditCardPayment(PaymentHandler):
    def process(self, amount: float):
        print(f"[PAYMENT] Processed ${amount:.2f} via Credit Card.")

class UPIPayment(PaymentHandler):
    def process(self, amount: float):
        print(f"[PAYMENT] Processed ${amount:.2f} via UPI.")

class PayPalPayment(PaymentHandler):
    def process(self, amount: float):
        print(f"[PAYMENT] Processed ${amount:.2f} via PayPal.")

class PaymentFactory:
    @staticmethod
    def get_handler(method: str) -> PaymentHandler:
        if method == "credit_card": return CreditCardPayment()
        if method == "upi": return UPIPayment()
        if method == "paypal": return PayPalPayment()
        raise ValueError("Unsupported payment method")

# ==========================================
# 3. OBSERVER PATTERN
# Broadcasts real-time order status events to listeners.
# ==========================================
class OrderObserver(ABC):
    @abstractmethod
    def update(self, order_id: str, status: str):
        pass

class LogisticsListener(OrderObserver):
    def update(self, order_id: str, status: str):
        if status == "SHIPPED":
            print(f"[LOGISTICS] Arranging pickup for Order {order_id}.")

class InvoicingListener(OrderObserver):
    def update(self, order_id: str, status: str):
        if status == "PAID":
            print(f"[INVOICING] Generating invoice for Order {order_id}.")

class EmailListener(OrderObserver):
    def update(self, order_id: str, status: str):
        print(f"[EMAIL] Notifying customer: Order {order_id} is now {status}.")

# ==========================================
# 4. THE SUBJECT (Order Pipeline)
# ==========================================
class Order:
    def __init__(self, order_id: str):
        self.order_id = order_id
        self.status = "PENDING"
        self._observers: List[OrderObserver] = []
        self._db = DatabaseManager() # Singleton in action

    def attach(self, observer: OrderObserver):
        self._observers.append(observer)

    def _notify(self):
        # Update DB first
        self._db.save_order(self.order_id, self.status)
        # Broadcast to all observers
        for observer in self._observers:
            observer.update(self.order_id, self.status)

    def pay(self, amount: float, method: str):
        handler = PaymentFactory.get_handler(method) # Factory in action
        handler.process(amount)
        self.status = "PAID"
        self._notify()

    def ship(self):
        self.status = "SHIPPED"
        self._notify()

# ==========================================
# 5. EXECUTION
# ==========================================
if __name__ == "__main__":
    print("--- Initializing System ---")
    db1 = DatabaseManager()
    db2 = DatabaseManager()
    if db1 is db2:
        print("[DB] Singleton verified: Only one instance exists.\n")

    # Create Order
    order = Order("ORD-9988")

    # Attach Observers
    order.attach(LogisticsListener())
    order.attach(InvoicingListener())
    order.attach(EmailListener())

    # Process Payment (Factory + Observer)
    print("--- Processing Payment ---")
    order.pay(150.00, "credit_card")

    print("\n--- Processing Shipment ---")
    order.ship()

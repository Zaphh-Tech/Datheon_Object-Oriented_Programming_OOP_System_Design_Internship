from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List

# ==========================================
# 1. SINGLE RESPONSIBILITY & INTERFACE SEGREGATION
# ==========================================
@dataclass
class NotificationPayload:
    """Data object just for holding the message."""
    recipient: str
    subject: str
    body: str

class NotificationChannel(ABC):
    """Interface for sending notifications. 
    It has ONE job: sending. (Single Responsibility)"""
    
    @abstractmethod
    def send(self, payload: NotificationPayload) -> bool:
        pass

# ==========================================
# 2. OPEN/CLOSED PRINCIPLE
# We can add as many channels as we want without 
# modifying the NotificationService code.
# ==========================================
class EmailChannel(NotificationChannel):
    def send(self, payload: NotificationPayload) -> bool:
        print(f"[EMAIL] To: {payload.recipient} | Subject: {payload.subject} | Body: {payload.body}")
        return True

class SMSChannel(NotificationChannel):
    def send(self, payload: NotificationPayload) -> bool:
        print(f"[SMS] To: {payload.recipient} | Body: {payload.body}")
        return True

class SlackChannel(NotificationChannel):
    def send(self, payload: NotificationPayload) -> bool:
        print(f"[SLACK] Channel: {payload.recipient} | Message: {payload.body}")
        return True

class WhatsAppChannel(NotificationChannel):
    def send(self, payload: NotificationPayload) -> bool:
        print(f"[WHATSAPP] To: {payload.recipient} | Message: {payload.body}")
        return True

# ==========================================
# 3. DEPENDENCY INVERSION PRINCIPLE
# The Service does not instantiate the channels.
# It depends on the abstraction (NotificationChannel),
# and receives them via Dependency Injection.
# ==========================================
class NotificationService:
    def __init__(self, channels: List[NotificationChannel]):
        # Dependency Injection happens here
        self.channels = channels

    def dispatch_alert(self, payload: NotificationPayload):
        print(f"\n--- Dispatching Alert: {payload.subject} ---")
        success_count = 0
        
        for channel in self.channels:
            if channel.send(payload):
                success_count += 1
                
        print(f"--- Alert sent successfully via {success_count}/{len(self.channels)} channels ---")

# ==========================================
# 4. EXECUTION
# ==========================================
if __name__ == "__main__":
    alert = NotificationPayload(
        recipient="admin@datheon.in",
        subject="Critical System Alert",
        body="Database CPU usage exceeded 95%."
    )

    email = EmailChannel()
    slack = SlackChannel()
    whatsapp = WhatsAppChannel()

    service = NotificationService(channels=[email, slack, whatsapp])
    service.dispatch_alert(alert)

    print("\n\n--- Adding a new channel at runtime (Open/Closed Principle) ---")
    
    class PagerDutyChannel(NotificationChannel):
        def send(self, payload: NotificationPayload) -> bool:
            print(f"[PAGERDUTY] Alerting on-call engineer for: {payload.subject}")
            return True

    service.channels.append(PagerDutyChannel())
    service.dispatch_alert(alert)

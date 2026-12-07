# Datheon OOP & System Design Internship

**Applicant:** Desmond Jake Aryee
**Application ID:** DT-2026-5OK43
**Tasks Completed:** All 4 Tasks

## Project Overview
This repository contains the complete solutions for the Datheon Object-Oriented Programming and System Design Internship. The implementations focus on strict adherence to the 4 Pillars of OOP, all 5 SOLID principles, core Design Patterns (Creational and Behavioral), and Low-Level Design (LLD) architecture.

---

### Task 1: The 4 Pillars of OOP (Multi-Currency Banking)
* **Location:** `task-01/python/banking.py`
* **Concepts:** Abstraction, Inheritance, Polymorphism, Strict Encapsulation.
* **Architecture:** Uses the Builder Pattern and Factory Pattern to instantiate complex financial objects securely.

### Task 2: SOLID Principles (Notification Framework)
* **Location:** `task-02/python/notifier.py`
* **Concepts:** SOLID Principles.
* **Architecture:** Uses Dependency Injection to decouple the core service from specific channels. Demonstrates the Open/Closed Principle by allowing new channels to be added without modifying the core service code.

### Task 3: Design Patterns (E-Commerce Pipeline)
* **Location:** `task-03/python/order_pipeline.py`
* **Concepts:** Creational & Behavioral Patterns.
* **Architecture:** Implements the Singleton Pattern for the database connection, the Factory Pattern for polymorphic payment generation, and the Observer Pattern to broadcast order status updates to multiple listeners.

### Task 4: Low-Level System Design (Smart Parking Lot)
* **Location:** `task-04/python/parking_lot.py`
* **Concepts:** Low-Level Design (LLD), Strategy Pattern, Singleton, Factory, Dynamic Pricing.
* **Architecture:** Implements a multi-floor parking system with dynamic slot allocation. Uses the Strategy Pattern for hourly rate calculation and the Factory Pattern to map vehicle types to specific spot types.

#### Task 4 UML Class Diagram
```mermaid
classDiagram
    class ParkingLot {
        -floors: List~ParkingFloor~
        -active_tickets: Dict~str, Ticket~
        +park_vehicle(vehicle) Ticket
        +exit_vehicle(ticket_id, hours) float
    }
    class ParkingFloor {
        -floor_number: int
        -spots: List~ParkingSpot~
        +get_available_spot(spot_type) ParkingSpot
    }
    class ParkingSpot {
        -spot_id: str
        -spot_type: SpotType
        -is_occupied: bool
    }
    class Vehicle {
        +license_plate: str
        +vehicle_type: VehicleType
    }
    class Ticket {
        +ticket_id: str
        +vehicle: Vehicle
        +spot: ParkingSpot
    }
    ParkingLot "1" *-- "*" ParkingFloor : Contains
    ParkingFloor "1" *-- "*" ParkingSpot : Contains
    ParkingLot "1" o-- "*" Ticket : Manages
    Ticket "1" --> "1" Vehicle : For
    Ticket "1" --> "1" ParkingSpot : Assigned To
```

---

## How to Run

Ensure you have **Python 3.10+** installed. Navigate to the root directory of this project and run:

```bash
python3 task-01/python/banking.py          # Task 1
python3 task-02/python/notifier.py         # Task 2
python3 task-03/python/order_pipeline.py   # Task 3
python3 task-04/python/parking_lot.py      # Task 4
```
  

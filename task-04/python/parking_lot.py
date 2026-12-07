from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# ==========================================
# 1. ENUMS & CONSTANTS
# ==========================================
class VehicleType(Enum):
    MOTORCYCLE = "Motorcycle"
    COMPACT = "Compact"
    SUV = "SUV"
    EV = "Electric Vehicle"

class SpotType(Enum):
    MOTORCYCLE = "Motorcycle Spot"
    COMPACT = "Compact Spot"
    LARGE = "Large Spot"
    EV = "EV Charging Spot"

# ==========================================
# 2. DATA CLASSES (Value Objects)
# ==========================================
@dataclass(frozen=True)
class Vehicle:
    license_plate: str
    vehicle_type: VehicleType

@dataclass
class Ticket:
    ticket_id: str
    vehicle: Vehicle
    spot: "ParkingSpot"
    entry_time: datetime
    exit_time: Optional[datetime] = None

# ==========================================
# 3. CORE ENTITIES
# ==========================================
class ParkingSpot:
    def __init__(self, spot_id: str, spot_type: SpotType):
        self.spot_id = spot_id
        self.spot_type = spot_type
        self.is_occupied = False

    def assign(self):
        self.is_occupied = True

    def unassign(self):
        self.is_occupied = False

class ParkingFloor:
    def __init__(self, floor_number: int):
        self.floor_number = floor_number
        self.spots: List[ParkingSpot] = []

    def add_spot(self, spot: ParkingSpot):
        self.spots.append(spot)

    def get_available_spot(self, spot_type: SpotType) -> Optional[ParkingSpot]:
        """Slot allocation algorithm: Find the first available spot of the required type."""
        for spot in self.spots:
            if spot.spot_type == spot_type and not spot.is_occupied:
                return spot
        return None

# ==========================================
# 4. STRATEGY PATTERN (Dynamic Pricing)
# ==========================================
class PricingStrategy(ABC):
    @abstractmethod
    def calculate_price(self, vehicle: Vehicle, hours: float) -> float:
        pass

class StandardHourlyPricing(PricingStrategy):
    """Calculates dynamic rate based on vehicle type."""
    def calculate_price(self, vehicle: Vehicle, hours: float) -> float:
        rates = {
            VehicleType.MOTORCYCLE: 2.00,
            VehicleType.COMPACT: 5.00,
            VehicleType.SUV: 8.00,
            VehicleType.EV: 6.00
        }
        base_rate = rates.get(vehicle.vehicle_type, 5.00)
        # Minimum 1 hour charge
        billable_hours = max(1.0, hours)
        return round(base_rate * billable_hours, 2)

# ==========================================
# 5. FACTORY PATTERN (Vehicle to Spot mapping)
# ==========================================
class SpotAllocator:
    @staticmethod
    def get_required_spot_type(vehicle: Vehicle) -> SpotType:
        mapping = {
            VehicleType.MOTORCYCLE: SpotType.MOTORCYCLE,
            VehicleType.COMPACT: SpotType.COMPACT,
            VehicleType.SUV: SpotType.LARGE,
            VehicleType.EV: SpotType.EV
        }
        return mapping[vehicle.vehicle_type]

# ==========================================
# 6. MAIN SYSTEM (Singleton Parking Lot)
# ==========================================
class ParkingLot:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ParkingLot, cls).__new__(cls)
            cls._instance.floors: List[ParkingFloor] = []
            cls._instance.active_tickets: Dict[str, Ticket] = {}
            cls._instance.pricing_strategy = StandardHourlyPricing()
            cls._instance.ticket_counter = 0
        return cls._instance

    def add_floor(self, floor: ParkingFloor):
        self.floors.append(floor)

    def park_vehicle(self, vehicle: Vehicle) -> Optional[Ticket]:
        required_spot_type = SpotAllocator.get_required_spot_type(vehicle)
        
        for floor in self.floors:
            spot = floor.get_available_spot(required_spot_type)
            if spot:
                spot.assign()
                self.ticket_counter += 1
                ticket_id = f"TKT-{self.ticket_counter:04d}"
                ticket = Ticket(
                    ticket_id=ticket_id,
                    vehicle=vehicle,
                    spot=spot,
                    entry_time=datetime.now()
                )
                self.active_tickets[ticket_id] = ticket
                print(f"[PARKED] {vehicle.vehicle_type.value} ({vehicle.license_plate}) assigned to {spot.spot_id} on Floor {floor.floor_number}.")
                return ticket
                
        print(f"[FULL] No {required_spot_type.value} available for {vehicle.license_plate}.")
        return None

    def exit_vehicle(self, ticket_id: str, simulated_hours_parked: float = 0.0):
        if ticket_id not in self.active_tickets:
            raise ValueError("Invalid Ticket ID")

        ticket = self.active_tickets[ticket_id]
        
        # Simulate time passing for the test case
        ticket.exit_time = ticket.entry_time + timedelta(hours=simulated_hours_parked)
        
        # Calculate duration in hours
        duration = (ticket.exit_time - ticket.entry_time).total_seconds() / 3600
        cost = self.pricing_strategy.calculate_price(ticket.vehicle, duration)
        
        # Free the spot
        ticket.spot.unassign()
        del self.active_tickets[ticket_id]
        
        print(f"[EXIT] {ticket.vehicle.license_plate} leaving {ticket.spot.spot_id}. Duration: {duration:.1f} hrs. Total Fee: ${cost:.2f}")
        return cost

# ==========================================
# 7. TEST CASES / EXECUTION
# ==========================================
if __name__ == "__main__":
    print("--- Initializing Smart Parking Lot ---")
    lot = ParkingLot()

    # Setup Floor 1
    floor1 = ParkingFloor(1)
    floor1.add_spot(ParkingSpot("F1-M1", SpotType.MOTORCYCLE))
    floor1.add_spot(ParkingSpot("F1-C1", SpotType.COMPACT))
    floor1.add_spot(ParkingSpot("F1-L1", SpotType.LARGE))
    floor1.add_spot(ParkingSpot("F1-E1", SpotType.EV))
    lot.add_floor(floor1)

    # Create Vehicles
    car1 = Vehicle("ABC-123", VehicleType.COMPACT)
    car2 = Vehicle("XYZ-789", VehicleType.COMPACT)
    tesla = Vehicle("EV-001", VehicleType.EV)
    bike = Vehicle("MOTO-1", VehicleType.MOTORCYCLE)

    print("\n--- Processing Entries ---")
    ticket1 = lot.park_vehicle(car1)
    ticket2 = lot.park_vehicle(tesla)
    ticket3 = lot.park_vehicle(bike)
    
    # This should fail because there is only 1 compact spot and car1 took it
    ticket4 = lot.park_vehicle(car2) 

    print("\n--- Processing Exits (Simulating Time Passed) ---")
    # Simulate car1 parked for 3.5 hours
    lot.exit_vehicle(ticket1.ticket_id, simulated_hours_parked=3.5)
    
    # Simulate tesla parked for 1.2 hours
    lot.exit_vehicle(ticket2.ticket_id, simulated_hours_parked=1.2)

    print("\n--- Retrying Park for car2 (Spot should be free now) ---")
    ticket5 = lot.park_vehicle(car2)

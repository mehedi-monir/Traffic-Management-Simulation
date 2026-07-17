from collections import deque
from vehicle import Vehicle

class RoadQueue:
    def __init__(self, direction: str):
        self.direction = direction
        self.vehicles = deque() # Strict M/D/1 FIFO Queue
        
    def enqueue(self, vehicle: Vehicle):
        self.vehicles.append(vehicle)
        
    def dequeue(self) -> Vehicle:
        return self.vehicles.popleft() if self.vehicles else None

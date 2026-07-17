from collections import deque

class FIFOQueue:
    def __init__(self):
        self.vehicles = deque()
    def enqueue(self, v):
        self.vehicles.append(v)
    def dequeue(self):
        return self.vehicles.popleft() if self.vehicles else None
    def get_all(self):
        return self.vehicles

class PriorityQueue:
    def __init__(self):
        self.vehicles = deque()
    def enqueue(self, v):
        # In a physical microscopic model, vehicles cannot teleport past each other in a single lane.
        # True priority is achieved by the adaptive signal controller giving immediate green to emergency vehicles.
        self.vehicles.append(v)
    def dequeue(self):
        return self.vehicles.popleft() if self.vehicles else None
    def get_all(self):
        return self.vehicles

from collections import deque

class Road:
    """
    Road module for managing the queue of vehicles waiting at the intersection.
    """
    def __init__(self, name):
        self.name = name
        self.queue = deque()  # Using deque for O(1) append and pop operations
        self.total_passed = 0 # Track how many vehicles successfully crossed
        
    def enqueue(self, vehicle):
        """Adds a vehicle to the back of the queue."""
        self.queue.append(vehicle)
        
    def dequeue(self):
        """Removes and returns the vehicle at the front of the queue."""
        if self.queue:
            self.total_passed += 1
            return self.queue.popleft()
        return None
        
    @property
    def queue_length(self):
        """Returns the current number of vehicles in the queue."""
        return len(self.queue)

    def __repr__(self):
        return f"Road({self.name}, Queue Length: {self.queue_length})"

class TrafficSignal:
    """
    TrafficSignal Controller that maintains signal state, a countdown timer, 
    and handles automatic state switching for a 4-way intersection.
    """
    def __init__(self, green_duration, yellow_duration):
        self.green_duration = green_duration
        self.yellow_duration = yellow_duration
        
        # Internal State Machine Representation:
        # 0: North-South Green  (East-West Red)
        # 1: North-South Yellow (East-West Red)
        # 2: East-West Green    (North-South Red)
        # 3: East-West Yellow   (North-South Red)
        self.state = 0
        self.timer = self.green_duration
        
    def update(self):
        """Called every second by the simulation engine to update the timer."""
        self.timer -= 1
        if self.timer <= 0:
            self.switch_state()
            
    def switch_state(self):
        """Automatically transitions to the next phase in the cycle."""
        self.state = (self.state + 1) % 4
        
        # Reset the timer based on the new state
        if self.state == 0 or self.state == 2:
            self.timer = self.green_duration
        else:
            self.timer = self.yellow_duration
            
    def get_light(self, direction):
        """Returns the current light color ('Green', 'Yellow', 'Red') for a given direction."""
        if direction in ['North', 'South']:
            if self.state == 0: return 'Green'
            elif self.state == 1: return 'Yellow'
            else: return 'Red'
        elif direction in ['East', 'West']:
            if self.state == 2: return 'Green'
            elif self.state == 3: return 'Yellow'
            else: return 'Red'
        return 'Red'

    def __repr__(self):
        return f"TrafficSignal(State: {self.state}, Timer: {self.timer}s)"

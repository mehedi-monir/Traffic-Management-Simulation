class AdaptiveSignalController:
    def __init__(self, config):
        self.config = config
        self.states = ['NS_GREEN', 'NS_YELLOW', 'ALL_RED_1', 'EW_GREEN', 'EW_YELLOW', 'ALL_RED_2']
        self.state_idx = 0
        self.timer = 0.0
        
    def current_state(self):
        return self.states[self.state_idx]
        
    def update(self, dt, queues):
        self.timer += dt
        state = self.current_state()
        
        if state in ['NS_GREEN', 'EW_GREEN']:
            q_len = len(queues['N'].vehicles) + len(queues['S'].vehicles) if state == 'NS_GREEN' else len(queues['E'].vehicles) + len(queues['W'].vehicles)
            
            # Adaptive logic: Extend green if there's a queue, up to max_green
            if self.config.adaptive_signal:
                if self.timer >= self.config.min_green:
                    if self.timer >= self.config.max_green or q_len == 0:
                        self.next_state()
            else:
                if self.timer >= self.config.max_green: # Fixed time logic
                    self.next_state()
                    
        elif state in ['NS_YELLOW', 'EW_YELLOW']:
            if self.timer >= self.config.yellow_duration:
                self.next_state()
                
        elif state in ['ALL_RED_1', 'ALL_RED_2']:
            if self.timer >= self.config.all_red_duration:
                self.next_state()
                
    def next_state(self):
        self.state_idx = (self.state_idx + 1) % len(self.states)
        self.timer = 0.0

class FixedTimeSignal:
    def __init__(self, min_g, max_g, yel, red):
        self.max_green = max_g
        self.yellow = yel
        self.all_red = red
    def should_switch(self, timer, state, q_len, active_q, opposing_q):
        if state in ['NS_GREEN', 'EW_GREEN']: return timer >= self.max_green
        if state in ['NS_YELLOW', 'EW_YELLOW']: return timer >= self.yellow
        return timer >= self.all_red

class ActuatedSignal:
    def __init__(self, min_g, max_g, yel, red):
        self.min_green, self.max_green, self.yellow, self.all_red = min_g, max_g, yel, red
    def should_switch(self, timer, state, q_len, active_q, opposing_q):
        if state in ['NS_GREEN', 'EW_GREEN']:
            if timer >= self.min_green:
                if timer >= self.max_green or q_len == 0: return True
            return False
        if state in ['NS_YELLOW', 'EW_YELLOW']: return timer >= self.yellow
        return timer >= self.all_red

class AdaptiveSignal:
    def __init__(self, min_g, max_g, yel, red):
        self.min_green, self.max_green, self.yellow, self.all_red = min_g, max_g, yel, red
    def should_switch(self, timer, state, q_len, active_q, opposing_q):
        if state in ['NS_GREEN', 'EW_GREEN']:
            if timer >= self.min_green:
                if timer >= self.max_green or active_q == 0: return True
                if opposing_q > active_q * 1.5: return True # Opposing queue is much larger
            return False
        if state in ['NS_YELLOW', 'EW_YELLOW']: return timer >= self.yellow
        return timer >= self.all_red

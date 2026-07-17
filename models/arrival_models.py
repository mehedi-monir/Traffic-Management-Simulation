import random

class ConstantArrival:
    def __init__(self, rate):
        self.rate = rate
        self.timer = 0
    def check_arrival(self, dt):
        self.timer += dt
        if self.timer >= 1.0 / self.rate:
            self.timer = 0
            return True
        return False

class PoissonArrival:
    def __init__(self, lam):
        self.lam = lam
    def check_arrival(self, dt):
        return random.random() < self.lam * dt

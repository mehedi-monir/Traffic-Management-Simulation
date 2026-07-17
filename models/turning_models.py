import random

class StraightOnly:
    def get_turn(self):
        return 'straight'

class RandomTurning:
    def get_turn(self):
        return random.choices(['straight', 'left', 'right'], weights=[0.6, 0.2, 0.2])[0]

class ConflictBasedTurning:
    def get_turn(self):
        # Visualized same as random for individual choice, but intersection engine checks for conflicts
        return random.choices(['straight', 'left', 'right'], weights=[0.6, 0.2, 0.2])[0]

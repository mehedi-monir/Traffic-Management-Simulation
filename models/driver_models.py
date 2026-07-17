import random

class PerfectDriver:
    def get_reaction_time(self): return 0.0
    def get_personality_modifiers(self): return 1.0, 1.0

class ReactionTimeModel:
    def get_reaction_time(self): return random.uniform(0.5, 1.5)
    def get_personality_modifiers(self): return 1.0, 1.0

class WiedemannModel:
    def get_reaction_time(self): return random.uniform(0.4, 1.2) # Faster perception
    def get_personality_modifiers(self): return 0.9, 1.1 # Psycho-physical gap modifiers

class PersonalityModel:
    def __init__(self):
        self.personality = random.choices(['Aggressive', 'Normal', 'Conservative'], weights=[0.2, 0.6, 0.2])[0]
    def get_reaction_time(self): return random.uniform(0.5, 1.5)
    def get_personality_modifiers(self):
        if self.personality == 'Aggressive': return 1.2, 0.8
        if self.personality == 'Conservative': return 0.8, 1.2
        return 1.0, 1.0

import random
import math
import uuid
from collections import deque
from config import SimulationConfig
from models.car_following import SafeDistanceModel, IDMModel
from models.turning_models import StraightOnly, RandomTurning, ConflictBasedTurning
from models.driver_models import PerfectDriver, ReactionTimeModel, PersonalityModel

class Vehicle:
    def __init__(self, v_type: str, direction: str, config: SimulationConfig):
        self.id = f"{v_type[0]}{str(uuid.uuid4())[:4]}"
        self.v_type = v_type
        self.direction = direction
        
        props = config.vehicle_types[v_type]
        self.length = props['length']
        self.width = props['width']
        self.max_speed = props['max_speed']
        self.a = props['accel']
        self.b = props['decel']
        self.color = props['color']
        
        self.s0 = config.idm_s0
        self.T = config.idm_T
        
        self.speed = 0.0
        self.wait_time = 0.0
        self.dist_along_path = 0.0
        
        # Turning Model
        t_choice = config.selections.get('Turning Movement', 'Conflict Based')
        if 'Straight' in t_choice: self.turn = StraightOnly().get_turn()
        elif 'Conflict' in t_choice: self.turn = ConflictBasedTurning().get_turn()
        else: self.turn = RandomTurning().get_turn()
        
        # Driver Model
        d_choice = config.selections.get('Driver Behavior', 'Normal')
        if 'Mixed' in d_choice: self.driver = PersonalityModel()
        else: self.driver = ReactionTimeModel()
        
        self.reaction_time = self.driver.get_reaction_time()
        mod_a, mod_gap = self.driver.get_personality_modifiers()
        self.a *= mod_a
        self.s0 *= mod_gap
        
        # Car Following Model
        cf_choice = config.selections.get('Car Following', 'IDM')
        if 'Krauss' in cf_choice: self.car_following = KraussModel()
        elif 'Wiedemann' in cf_choice: self.car_following = IDMModel() # Fallback mapping
        else: self.car_following = IDMModel()
        
        self.accel_buffer = deque()

    def apply_acceleration(self, desired_accel, dt, force_brake=False):
        # Apply instantly to prevent physics engine overlaps in dense queues.
        # Driver reaction characteristics are mathematically encoded in the IDM T parameter.
        self.accel_buffer.clear()
        actual_accel = desired_accel
            
        self.speed += actual_accel * dt
        self.speed = max(0.0, min(self.speed, self.max_speed))
        self.dist_along_path += self.speed * dt
        
        if self.speed < 0.1:
            self.wait_time += dt

import random
from vehicle import Vehicle
from models.arrival_models import ConstantArrival, PoissonArrival
from models.queue_models import FIFOQueue, PriorityQueue
from models.signal_controller import FixedTimeSignal, ActuatedSignal, AdaptiveSignal
from collections import deque

class Intersection:
    def __init__(self, config):
        self.config = config
        
        q_choice = config.selections.get('Queue Model', 'FIFO')
        if 'Priority' in q_choice: self.queues = {d: PriorityQueue() for d in ['N', 'S', 'E', 'W']}
        else: self.queues = {d: FIFOQueue() for d in ['N', 'S', 'E', 'W']}
            
        sig_choice = config.selections.get('Signal Control', 'Adaptive')
        if 'Adaptive' in sig_choice: self.signal = AdaptiveSignal(config.min_green, config.max_green, config.yellow_duration, config.all_red_duration)
        elif 'Actuated' in sig_choice: self.signal = ActuatedSignal(config.min_green, config.max_green, config.yellow_duration, config.all_red_duration)
        else: self.signal = FixedTimeSignal(30, 30, config.yellow_duration, config.all_red_duration)
        
        arr_choice = config.selections.get('Traffic Demand', 'Poisson')
        if 'Constant' in arr_choice: self.arrival = ConstantArrival(config.arrival_rate)
        else: self.arrival = PoissonArrival(config.arrival_rate)
        
        self.states = ['NS_GREEN', 'NS_YELLOW', 'ALL_RED_1', 'EW_GREEN', 'EW_YELLOW', 'ALL_RED_2']
        self.state_idx = 0
        self.timer = 0.0
        self.departed_vehicles = []
        
    def current_state(self): return self.states[self.state_idx]
    
    def is_green(self, direction):
        s = self.current_state()
        if direction in ['N', 'S']: return s == 'NS_GREEN'
        return s == 'EW_GREEN'

    def update(self, dt):
        self.timer += dt
        state = self.current_state()
        active_q = sum(len(self.queues[d].vehicles) for d in (['N', 'S'] if state in ['NS_GREEN', 'NS_YELLOW', 'ALL_RED_1'] else ['E', 'W']))
        opposing_q = sum(len(self.queues[d].vehicles) for d in (['E', 'W'] if state in ['NS_GREEN', 'NS_YELLOW', 'ALL_RED_1'] else ['N', 'S']))
        
        if self.signal.should_switch(self.timer, state, active_q, active_q, opposing_q):
            self.state_idx = (self.state_idx + 1) % len(self.states)
            self.timer = 0.0
            
        for d in ['N', 'S', 'E', 'W']:
            if self.arrival.check_arrival(dt):
                v_type = random.choices(['Car', 'Bus', 'Bike', 'Emergency'], weights=[0.65, 0.15, 0.15, 0.05])[0]
                veh = Vehicle(v_type, d, self.config)
                self.queues[d].enqueue(veh)
                    
        for d in ['N', 'S', 'E', 'W']:
            q = self.queues[d].vehicles
            for i, veh in enumerate(q):
                dist_to_stopline = 140.0 - veh.dist_along_path
                s = 999.0
                v_lead = 0.0
                
                l_choice = self.config.selections.get('Lane Change', 'None')
                is_multi = 'None' not in l_choice
                
                leader = None
                for j in range(i-1, -1, -1):
                    if not is_multi or q[j].turn == veh.turn:
                        leader = q[j]
                        break
                        
                target_dir_map = {
                    ('N', 'straight'): 'N', ('N', 'left'): 'W', ('N', 'right'): 'E',
                    ('S', 'straight'): 'S', ('S', 'left'): 'E', ('S', 'right'): 'W',
                    ('E', 'straight'): 'E', ('E', 'left'): 'S', ('E', 'right'): 'N',
                    ('W', 'straight'): 'W', ('W', 'left'): 'N', ('W', 'right'): 'S'
                }
                target_d = target_dir_map.get((d, veh.turn), d)
                        
                if leader:
                    s = (leader.dist_along_path - leader.length) - veh.dist_along_path
                    v_lead = leader.speed
                    
                # Cross-Queue Target Following (for turning vehicles)
                if target_d != d and veh.dist_along_path > 120:
                    min_dist = 999.0
                    target_leader = None
                    for tv in self.queues[target_d].vehicles:
                        # Only follow vehicles that have actually entered the exit lane
                        if tv.dist_along_path > 160 and tv.dist_along_path > veh.dist_along_path:
                            diff = tv.dist_along_path - veh.dist_along_path
                            if diff < min_dist:
                                min_dist = diff
                                target_leader = tv
                    if target_leader and (min_dist - target_leader.length) < s:
                        s = min_dist - target_leader.length
                        v_lead = target_leader.speed
                    
                # Rule 2 & 3: Do not enter if intersection is occupied by cross traffic
                in_intersection = False
                exit_blocked = False
                
                if 0 < dist_to_stopline < 20 and self.is_green(d):
                    # Check cross traffic
                    cross_dirs = ['E', 'W'] if d in ['N', 'S'] else ['N', 'S']
                    for cross_d in cross_dirs:
                        for cross_v in self.queues[cross_d].vehicles:
                            cross_dist = 140.0 - cross_v.dist_along_path
                            if -25 < cross_dist < 0:
                                in_intersection = True
                                break
                        if in_intersection: break
                        
                    # Logic 5: No Blocking the Box Rule (Exit Blocking Prevention)
                    min_exit_dist = 999.0
                    for tv in self.queues[target_d].vehicles:
                        if tv.dist_along_path > 160 and tv.dist_along_path < min_exit_dist:
                            min_exit_dist = tv.dist_along_path
                    for tv in q:
                        if tv.turn == veh.turn and tv.dist_along_path > 160 and tv.dist_along_path < min_exit_dist:
                            min_exit_dist = tv.dist_along_path
                            
                    if min_exit_dist - 160 < 10.0:
                        exit_blocked = True
                
                # Rule 1: Red light stopping
                stop_for_light = False
                if not self.is_green(d) and dist_to_stopline > 0:
                    stop_for_light = True
                    
                if (stop_for_light or in_intersection or exit_blocked) and dist_to_stopline > 0:
                    if dist_to_stopline < s:
                        s = dist_to_stopline
                        v_lead = 0.0
                        
                desired_accel = veh.car_following.get_accel(veh, s, v_lead)
                veh.apply_acceleration(desired_accel, dt, force_brake=(stop_for_light or in_intersection or exit_blocked))
                
            active = []
            for v in q:
                if v.dist_along_path > 250: self.departed_vehicles.append(v)
                else: active.append(v)
            self.queues[d].vehicles = deque(active) if type(self.queues[d].vehicles) == deque else active

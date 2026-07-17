from config import SimulationConfig
from intersection import Intersection
from models.lane_models import SingleLaneModel, MultiLaneModel

class SimulationEngine:
    def __init__(self, config: SimulationConfig):
        self.config = config
        self.intersection = Intersection(config)
        self.time = 0.0
        self.history = []
        
    def run(self):
        while self.time < self.config.sim_time:
            self.intersection.update(self.config.dt)
            self.time += self.config.dt
            self.save_state()
            
    def calculate_xy(self, v, d):
        dist = v.dist_along_path
        
        l_choice = self.config.selections.get('Lane Change', 'None')
        is_multi = 'None' not in l_choice
        
        lane = 1 # Straight
        if is_multi:
            if v.turn == 'left': lane = 0
            elif v.turn == 'right': lane = 2
            
        mag = [2.0, 5.0, 8.0][lane]
        
        if dist <= 140 or v.turn == 'straight':
            if d == 'N': return -mag, 150 - dist, 270
            if d == 'S': return mag, -150 + dist, 90
            if d == 'E': return 150 - dist, -mag, 180
            if d == 'W': return -150 + dist, mag, 0
            
        elif dist >= 160:
            if d == 'N':
                if v.turn == 'left': return -150 + dist, mag, 0
                if v.turn == 'right': return 150 - dist, -mag, 180
            elif d == 'S':
                if v.turn == 'left': return 150 - dist, -mag, 180
                if v.turn == 'right': return -150 + dist, mag, 0
            elif d == 'E':
                if v.turn == 'left': return -mag, 150 - dist, 270
                if v.turn == 'right': return mag, -150 + dist, 90
            elif d == 'W':
                if v.turn == 'left': return mag, -150 + dist, 90
                if v.turn == 'right': return -mag, 150 - dist, 270
                
        else: # 140 < dist < 160
            t = (dist - 140) / 20.0
            
            def turn_pos(sx, sy, ex, ey, sa, ea):
                p1x, p1y = (sx, ey) if d in ['N', 'S'] else (ex, sy)
                om_t = 1 - t
                x = om_t**2 * sx + 2*om_t*t * p1x + t**2 * ex
                y = om_t**2 * sy + 2*om_t*t * p1y + t**2 * ey
                return x, y, sa + (ea - sa) * t

            if d == 'N':
                if v.turn == 'left': return turn_pos(-mag, 10, 10, mag, 270, 360)
                if v.turn == 'right': return turn_pos(-mag, 10, -10, -mag, 270, 180)
            elif d == 'S':
                if v.turn == 'left': return turn_pos(mag, -10, -10, -mag, 90, 180)
                if v.turn == 'right': return turn_pos(mag, -10, 10, mag, 90, 0)
            elif d == 'E':
                if v.turn == 'left': return turn_pos(10, -mag, -mag, -10, 180, 270)
                if v.turn == 'right': return turn_pos(10, mag, mag, 10, 180, 90)
            elif d == 'W':
                if v.turn == 'left': return turn_pos(-10, mag, mag, 10, 0, 90)
                if v.turn == 'right': return turn_pos(-10, -mag, -mag, -10, 360, 270)
                
        return 0, 0, 0

    def save_state(self):
        vehicles = []
        for d, q in self.intersection.queues.items():
            for v in q.vehicles:
                x, y, angle = self.calculate_xy(v, d)
                vehicles.append({
                    'id': v.id, 'x': x, 'y': y, 'angle': angle,
                    'color': v.color, 'width': v.width, 'length': v.length,
                    'speed': v.speed, 'max_speed': v.max_speed
                })
                
        self.history.append({
            'time': self.time,
            'signal_state': self.intersection.current_state(),
            'timer': self.intersection.timer,
            'vehicles': vehicles,
            'q_lens': {d: len(q.vehicles) for d, q in self.intersection.queues.items()},
            'throughput': len(self.intersection.departed_vehicles),
            'cum_wait': sum(v.wait_time for v in self.intersection.departed_vehicles)
        })

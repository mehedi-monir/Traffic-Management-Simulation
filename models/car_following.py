import math

class SafeDistanceModel:
    def get_accel(self, veh, s, v_lead):
        safe_gap = 1.5 * veh.length
        if s < safe_gap: return -veh.b
        elif s > safe_gap * 2: return veh.a
        return 0.0

class IDMModel:
    def get_accel(self, veh, s, v_lead):
        delta_v = veh.speed - v_lead
        s_star = veh.s0 + max(0.0, veh.speed * veh.T + (veh.speed * delta_v) / (2 * math.sqrt(veh.a * veh.b)))
        term1 = (veh.speed / veh.max_speed) ** 4
        term2 = (s_star / max(0.1, s)) ** 2
        return veh.a * (1 - term1 - term2)

class KraussModel:
    def get_accel(self, veh, s, v_lead):
        # Simplified Krauss (SUMO default)
        v_safe = v_lead + (s - veh.length) / veh.T
        if veh.speed < v_safe: return veh.a * 0.8
        elif veh.speed > v_safe: return -veh.b
        return 0.0

class GippsModel:
    def get_accel(self, veh, s, v_lead):
        # Simplified Gipps Model
        accel = veh.a * (1 - veh.speed / veh.max_speed)
        brake = -veh.b if s < veh.s0 + veh.speed * veh.T else accel
        return brake

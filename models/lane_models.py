class SingleLaneModel:
    def get_lane_offset(self, turn):
        return 0.0 # All share same lane

class MultiLaneModel:
    def get_lane_offset(self, turn):
        # Multi-lane representation
        # Left turn uses left lane, Right uses right lane, Straight uses center
        if turn == 'left': return -4.0
        if turn == 'right': return 4.0
        return 0.0

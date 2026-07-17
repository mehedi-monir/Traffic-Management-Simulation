import os
import csv
import matplotlib.pyplot as plt

class StatisticsModule:
    def __init__(self, engine):
        self.engine = engine
        
    def calculate_metrics(self):
        dep = self.engine.intersection.departed_vehicles
        avg_wait = sum(v.wait_time for v in dep) / len(dep) if dep else 0
        throughput = len(dep)
        avg_q = sum(len(q.vehicles) for q in self.engine.intersection.queues.values()) / 4.0
        
        # International Metrics
        free_flow_time = 300.0 / 13.8 # 21.7 seconds to cross intersection at 13.8 m/s
        tti = (avg_wait + free_flow_time) / free_flow_time
        
        if avg_wait < 10: los = 'A (Free Flow)'
        elif avg_wait < 20: los = 'B (Stable)'
        elif avg_wait < 35: los = 'C (Approaching Unstable)'
        elif avg_wait < 55: los = 'D (Unstable)'
        elif avg_wait < 80: los = 'E (Capacity)'
        else: los = 'F (Severe Congestion)'
        
        return {
            'avg_wait': avg_wait,
            'throughput': throughput,
            'avg_q': avg_q,
            'tti': tti,
            'los': los
        }
        
    def generate_logs(self):
        os.makedirs('output/csv', exist_ok=True)
        with open('output/csv/simulation_log.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Time', 'Signal', 'Throughput', 'QueueLength'])
            for h in self.engine.history:
                writer.writerow([h['time'], h['signal_state'], h['throughput'], sum(h['q_lens'].values())])

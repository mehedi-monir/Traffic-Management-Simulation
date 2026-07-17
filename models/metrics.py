class CongestionMetrics:
    def get_congestion_level(self, avg_q, avg_delay, density, model_type):
        if model_type == 'Queue Length Based':
            return 'LOW' if avg_q < 5 else ('MEDIUM' if avg_q < 15 else 'HIGH')
        elif model_type == 'Delay Based':
            return 'LOW' if avg_delay < 10 else ('MEDIUM' if avg_delay < 30 else 'HIGH')
        else: # Composite
            score = (avg_q / 20) * 40 + (avg_delay / 40) * 40 + (density / 0.1) * 20
            return 'LOW' if score < 40 else ('MEDIUM' if score < 70 else 'HIGH')

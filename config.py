from dataclasses import dataclass, field
from typing import Dict

@dataclass
class SimulationConfig:
    seed: int = 42
    sim_time: int = 600
    dt: float = 0.05
    arrival_rate: float = 0.3
    
    idm_s0: float = 2.0  
    idm_T: float = 1.0   
    
    vehicle_types: Dict = field(default_factory=lambda: {
        'Car': {'prob': 0.70, 'length': 4.5, 'width': 2.0, 'max_speed': 13.8, 'accel': 2.0, 'decel': 3.0, 'color': '#3498db'},
        'Bus': {'prob': 0.15, 'length': 12.0, 'width': 2.5, 'max_speed': 8.3, 'accel': 1.0, 'decel': 2.0, 'color': '#e67e22'},
        'Bike': {'prob': 0.15, 'length': 2.0, 'width': 1.0, 'max_speed': 16.6, 'accel': 3.0, 'decel': 4.0, 'color': '#2ecc71'},
        'Emergency': {'prob': 0.05, 'length': 6.0, 'width': 2.2, 'max_speed': 20.0, 'accel': 4.0, 'decel': 5.0, 'color': '#e74c3c'}
    })
    
    min_green: int = 15
    max_green: int = 60
    yellow_duration: int = 4
    all_red_duration: int = 2
    
    # Store UI Selections dynamically
    selections: Dict[str, str] = field(default_factory=dict)

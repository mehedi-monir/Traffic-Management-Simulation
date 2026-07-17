import tkinter as tk
from tkinter import ttk
from config import SimulationConfig
from simulation import SimulationEngine
from statistics import StatisticsModule
from visualizer import Visualizer
import matplotlib.pyplot as plt
import os

class ControlPanel:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Advanced Microscopic Traffic Simulator Configuration")
        self.root.geometry("750x700")
        self.root.configure(bg="#2c3e50")
        
        tk.Label(self.root, text="Traffic Model Configuration", font=("Arial", 20, "bold"), bg="#2c3e50", fg="white").pack(pady=15)
        
        self.selections = {}
        
        # UI Frame
        main_frame = tk.Frame(self.root, bg="#34495e", bd=2, relief="groove")
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.create_dropdown(main_frame, "Traffic Demand", ["Poisson", "Time varying Poisson"])
        self.create_dropdown(main_frame, "Car Following", ["IDM", "Krauss", "Wiedemann"])
        self.create_dropdown(main_frame, "Queue Model", ["FIFO", "M/G/1"])
        self.create_dropdown(main_frame, "Signal Control", ["Fixed", "Actuated", "Adaptive"])
        self.create_dropdown(main_frame, "Turning Movement", ["Conflict Based", "Probability Based", "Straight Only"])
        self.create_dropdown(main_frame, "Lane Change", ["None", "Gap Acceptance", "MOBIL"])
        self.create_dropdown(main_frame, "Driver Behavior", ["Mixed Behavior", "Normal"])
        self.create_dropdown(main_frame, "Vehicle Type", ["Heterogeneous", "Homogeneous"])
        
        btn_frame = tk.Frame(self.root, bg="#2c3e50")
        btn_frame.pack(pady=20)
        
        run_btn = tk.Button(btn_frame, text="▶ Start Simulation & View Dashboard", command=self.run_single, bg="#27ae60", fg="white", font=("Arial", 14, "bold"), padx=20, pady=10)
        run_btn.pack(pady=10)
        
        exp_btn = tk.Button(btn_frame, text="📊 Run Comparative Experiments & Graphs", command=self.run_experiments, bg="#2980b9", fg="white", font=("Arial", 12, "bold"), padx=10, pady=5)
        exp_btn.pack(pady=10)
        
    def create_dropdown(self, parent, label, options):
        frame = tk.Frame(parent, bg="#34495e")
        frame.pack(fill='x', padx=30, pady=8)
        tk.Label(frame, text=label, width=28, anchor='w', font=("Arial", 12, "bold"), bg="#34495e", fg="#ecf0f1").pack(side='left')
        var = tk.StringVar(value=options[0])
        ttk.Combobox(frame, textvariable=var, values=options, state='readonly', width=35, font=("Arial", 11)).pack(side='left')
        self.selections[label] = var
        
    def get_config(self):
        config = SimulationConfig()
        config.selections = {k: v.get() for k, v in self.selections.items()}
        return config
        
    def run_single(self):
        config = self.get_config()
        self.root.destroy()
        print("Running Simulation with selected models...")
        engine = SimulationEngine(config)
        engine.run()
        print("Simulation Complete. Opening Visualizer Dashboard...")
        viz = Visualizer(engine.history, config)
        viz.run()
        
    def run_experiments(self):
        self.root.destroy()
        
        results = []
        labels = ["Exp 1: Fixed+FIFO+SafeDist", "Exp 2: Adaptive+FIFO+IDM", "Exp 3: Adaptive+Priority+IDM"]
        
        # Experiment 1
        print("Running Experiment 1...")
        c1 = self.get_config()
        c1.selections.update({'Traffic Signal Controller': 'Fixed Time Signal', 'Queue Management Model': 'FIFO Queue', 'Vehicle Following Model': 'Safe Distance Model'})
        e1 = SimulationEngine(c1)
        e1.run()
        results.append(StatisticsModule(e1).calculate_metrics())
        
        # Experiment 2
        print("Running Experiment 2...")
        c2 = self.get_config()
        c2.selections.update({'Traffic Signal Controller': 'Adaptive Traffic Signal', 'Queue Management Model': 'FIFO Queue', 'Vehicle Following Model': 'Intelligent Driver Model (IDM)'})
        e2 = SimulationEngine(c2)
        e2.run()
        results.append(StatisticsModule(e2).calculate_metrics())
        
        # Experiment 3
        print("Running Experiment 3...")
        c3 = self.get_config()
        c3.selections.update({'Traffic Signal Controller': 'Adaptive Traffic Signal', 'Queue Management Model': 'Priority Queue', 'Vehicle Following Model': 'Intelligent Driver Model (IDM)'})
        e3 = SimulationEngine(c3)
        e3.run()
        results.append(StatisticsModule(e3).calculate_metrics())
        
        os.makedirs('output/graphs', exist_ok=True)
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        
        axes[0].bar(labels, [r['avg_wait'] for r in results], color=['#e74c3c', '#f1c40f', '#2ecc71'])
        axes[0].set_title('Average Delay / Wait Time (s)')
        
        axes[1].bar(labels, [r['throughput'] for r in results], color=['#e74c3c', '#f1c40f', '#2ecc71'])
        axes[1].set_title('Throughput (Vehicles)')
        
        axes[2].bar(labels, [r['avg_q'] for r in results], color=['#e74c3c', '#f1c40f', '#2ecc71'])
        axes[2].set_title('Average Queue Length')
        
        plt.tight_layout()
        plt.savefig('output/graphs/experiment_comparison.png')
        print("Graphs saved to output/graphs/experiment_comparison.png")
        plt.show()

if __name__ == "__main__":
    app = ControlPanel()
    app.root.mainloop()

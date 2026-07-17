# Microscopic Traffic Simulation: Full Project Logic & Architecture

## 1. Introduction
This project is an advanced, discrete-event microscopic traffic simulation of a 4-way urban intersection. It is designed to evaluate traffic congestion and optimize traffic light timings using mathematical models and queueing theory. The entire simulation is built from scratch in Python, ensuring all core logics are custom-implemented without relying on black-box commercial software.

---

## 2. System Architecture (Module Overview)
The project is modularized into distinct files, following the principles of Software Engineering:
* **`config.py`**: Central configuration holding all parameters (arrival rates, vehicle dimensions, simulation time, and dt).
* **`intersection.py`**: The "Brain" of the simulation. Contains the `SimPy` environment, Vehicle kinematics, Road Queues, and the Traffic Light FSM.
* **`visualizer.py`**: The "Frontend". Uses `Tkinter` to render a 50 FPS real-time dashboard displaying vehicles, traffic lights, and active mathematical validations.
* **`statistics.py`**: The "Data Analyst". Collects wait times, throughput, and queue lengths, and generates CSV logs and Matplotlib graphs.
* **`main.py`**: The Entry Point. Orchestrates the experiments across different green-light durations and runs the visualizer.

---

## 3. Core Mathematical Models & Logic

### A. Stochastic Vehicle Generation (Poisson Process)
* **Logic**: Vehicles do not arrive at strict, predictable intervals. Instead, their arrival is random.
* **Implementation**: We use a probability threshold based on the Poisson distribution parameter $\lambda$ (Lambda). In `intersection.py`, `random.random() < config.arrival_rate * dt` determines if a vehicle spawns in that specific timestep.

### B. Heterogeneous Vehicle Dynamics
* **Logic**: Real traffic consists of different types of vehicles with different physical and mechanical properties.
* **Implementation**: When a vehicle spawns, it is randomly assigned a type (Car, Bus, or Bike) with specific weights (e.g., 70% Cars, 15% Buses). A Bus is given a longer length (12m) and lower max speed (8.3 m/s) compared to a Car (4.5m, 13.8 m/s).

### C. M/D/1 FIFO Queueing Model
* **Logic**: Vehicles must maintain lane discipline. No overtaking is allowed at the intersection.
* **Implementation**: Each of the 4 directions (North, South, East, West) has a `collections.deque`. Vehicles enter the queue at the back and are processed from the front (First-In, First-Out).

### D. Microscopic Car-Following Model (Collision Avoidance)
* **Logic**: Every single vehicle independently calculates its speed based on the vehicle immediately in front of it and the status of the traffic light.
* **Implementation**: 
  * Calculates `dist_ahead` (distance to the front car).
  * Calculates `dist_to_stopline` (distance to the traffic light).
  * Maintains a `SafeGap` ($1.5 \times$ vehicle length).
  * Dynamically adjusts `current_speed` using kinematics to smoothly decelerate to 0 if the gap is closing or the light is RED.

### E. Finite State Machine (FSM) Signal Controller
* **Logic**: The traffic light operates based on discrete states and timers.
* **Implementation**: The controller transitions through a cycle: `NS_GREEN -> NS_YELLOW -> EW_GREEN -> EW_YELLOW`. When a direction is GREEN, the opposite is strictly RED.

---

## 4. Analytics & Validation Logic

### A. Wait Time & Throughput Calculation
* **Wait Time**: If a vehicle's speed drops to $0$ before crossing the stopline, its `wait_time` counter increases by `dt`.
* **Throughput**: When a vehicle successfully crosses the intersection center, it is removed from the active queue and added to the departed list.

### B. Little's Law Validation ($L = \lambda W$)
* **Logic**: Little's Law states that the long-term average number of customers in a stable system ($L$) is equal to the long-term average effective arrival rate ($\lambda$) multiplied by the average time a customer spends in the system ($W$).
* **Implementation in Dashboard**:
  * We measure the actual Total Queue Length on screen ($L_{measured}$).
  * We calculate the theoretical queue: `Throughput Rate * Average Wait Time`.
  * If the actual queue is vastly larger than the theoretical queue (High Error), the algorithm scientifically proves that the intersection is **CONGESTED** (unstable state where arrivals > departures).

---

## 5. Execution Flow (From Start to Finish)
1. **Initialization**: `main.py` is executed. The `SimulationEngine` sets up the `SimPy` clock and environment.
2. **Experiment Loop**: The system runs simulations for 20s, 30s, 40s, and 60s green-light durations sequentially in the background.
3. **Event Ticks**: Every `0.1` seconds ($dt$):
   * New vehicles spawn (Poisson).
   * Signal FSM updates its timer.
   * Every vehicle recalculates its speed and moves forward (Car-Following).
   * Data (Wait time, Queue length) is logged into the `history` array.
4. **Visualization**: After the background simulation finishes, `visualizer.py` reads the `history` array and plays it back at 50 FPS on the Tkinter Canvas, calculating Little's Law live.
5. **Reporting**: `statistics.py` takes the raw data, creates bar/line charts comparing the efficiency of different green times, and saves CSVs in the `/output` directory.

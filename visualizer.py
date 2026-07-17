import math
import tkinter as tk

class Visualizer:
    def __init__(self, history, config):
        self.history = history
        self.config = config
        self.WIDTH = 1280
        self.HEIGHT = 800
        self.SIM_W = 800  # Simulation area width boundary
        self.root = tk.Tk()
        self.root.title("Microscopic Traffic Simulation - Research Grade Simulator")
        self.root.configure(bg="#080c14")
        self.root.resizable(False, False)
        
        self.canvas = tk.Canvas(self.root, width=self.WIDTH, height=self.HEIGHT, bg="#0d1117", highlightthickness=0)
        self.canvas.pack()
        self.scale = 8
        self.cx = 400
        self.cy = 400
        self.frame_idx = 0
        self.paused = False
        self.speed_mult = 1
        self.root.bind("<space>", lambda e: setattr(self, 'paused', not self.paused))
        self.root.bind("<Right>", lambda e: setattr(self, 'speed_mult', min(8, self.speed_mult * 2)))
        self.root.bind("<Left>", lambda e: setattr(self, 'speed_mult', max(1, self.speed_mult // 2)))
        
        self._draw_static()

    def _draw_static(self):
        """Draw road infrastructure once — never redrawn."""
        road_w = 16 * self.scale  # 128px
        
        # Dark sidewalk quadrants
        sw_col = "#0d1117"
        corners = [
            (0, 0, self.cx - road_w/2, self.cy - road_w/2),
            (self.cx + road_w/2, 0, self.SIM_W, self.cy - road_w/2),
            (0, self.cy + road_w/2, self.cx - road_w/2, self.HEIGHT),
            (self.cx + road_w/2, self.cy + road_w/2, self.SIM_W, self.HEIGHT),
        ]
        for x1, y1, x2, y2 in corners:
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=sw_col, outline="")
        
        # Roads
        road_col = "#1c2028"
        self.canvas.create_rectangle(self.cx - road_w/2, 0, self.cx + road_w/2, self.HEIGHT, fill=road_col, outline="")
        self.canvas.create_rectangle(0, self.cy - road_w/2, self.SIM_W, self.cy + road_w/2, fill=road_col, outline="")
        
        # Intersection box (slightly different shade)
        self.canvas.create_rectangle(self.cx - road_w/2, self.cy - road_w/2,
                                     self.cx + road_w/2, self.cy + road_w/2, fill="#181d25", outline="")
        
        # Road edge lines
        edge_col = "#2a303c"
        for x_off in [-road_w/2, road_w/2]:
            self.canvas.create_line(self.cx + x_off, 0, self.cx + x_off, self.cy - road_w/2, fill=edge_col, width=1)
            self.canvas.create_line(self.cx + x_off, self.cy + road_w/2, self.cx + x_off, self.HEIGHT, fill=edge_col, width=1)
        for y_off in [-road_w/2, road_w/2]:
            self.canvas.create_line(0, self.cy + y_off, self.cx - road_w/2, self.cy + y_off, fill=edge_col, width=1)
            self.canvas.create_line(self.cx + road_w/2, self.cy + y_off, self.SIM_W, self.cy + y_off, fill=edge_col, width=1)
        
        # Dashed center lines
        dash_col = "#555c6a"
        for i in range(0, self.HEIGHT, 24):
            if i < self.cy - road_w/2 - 4 or i > self.cy + road_w/2 + 4:
                self.canvas.create_line(self.cx, i, self.cx, i + 12, fill=dash_col, width=2)
        for i in range(0, self.SIM_W, 24):
            if i < self.cx - road_w/2 - 4 or i > self.cx + road_w/2 + 4:
                self.canvas.create_line(i, self.cy, i + 12, self.cy, fill=dash_col, width=2)
        
        # Stop lines
        sl_t = 3
        sl_col = "#e0e0e0"
        self.canvas.create_rectangle(self.cx - road_w/2 + 2, self.cy - road_w/2 - sl_t,
                                     self.cx - 1, self.cy - road_w/2, fill=sl_col, outline="")
        self.canvas.create_rectangle(self.cx + 1, self.cy + road_w/2,
                                     self.cx + road_w/2 - 2, self.cy + road_w/2 + sl_t, fill=sl_col, outline="")
        self.canvas.create_rectangle(self.cx + road_w/2, self.cy - road_w/2 + 2,
                                     self.cx + road_w/2 + sl_t, self.cy - 1, fill=sl_col, outline="")
        self.canvas.create_rectangle(self.cx - road_w/2 - sl_t, self.cy + 1,
                                     self.cx - road_w/2, self.cy + road_w/2 - 2, fill=sl_col, outline="")

        # ===== Dashboard Panel (static background) =====
        # Panel bg
        self.canvas.create_rectangle(self.SIM_W, 0, self.WIDTH, self.HEIGHT, fill="#080c14", outline="")
        # Vertical separator
        self.canvas.create_line(self.SIM_W, 0, self.SIM_W, self.HEIGHT, fill="#1a2332", width=2)

    def _speed_color(self, base_color, speed, max_speed):
        """Brighten vehicle color based on speed."""
        try:
            ratio = min(speed / max(max_speed, 1), 1.0)
            r, g, b = int(base_color[1:3], 16), int(base_color[3:5], 16), int(base_color[5:7], 16)
            f = 1.0 + 0.25 * ratio
            return f"#{min(255,int(r*f)):02x}{min(255,int(g*f)):02x}{min(255,int(b*f)):02x}"
        except:
            return base_color

    def _draw_vehicle(self, v):
        """Draw one vehicle with headlights and brake lights. Skip if outside sim area."""
        px = self.cx + v['x'] * self.scale
        py = self.cy - v['y'] * self.scale
        
        # Clip: don't draw vehicles outside the simulation area
        if px < -50 or px > self.SIM_W + 50 or py < -50 or py > self.HEIGHT + 50:
            return
        
        l = v['length'] * self.scale
        w = v['width'] * self.scale
        a = math.radians(v['angle'])
        cos_a, sin_a = math.cos(a), math.sin(a)
        
        def rot(dx, dy):
            return px + dx * cos_a - dy * sin_a, py - (dx * sin_a + dy * cos_a)
        
        speed = v.get('speed', 0)
        max_spd = v.get('max_speed', 13.8)
        body_color = self._speed_color(v['color'], speed, max_spd)
        
        hl, hw = l / 2, w / 2
        pts = [*rot(-hl, -hw), *rot(hl, -hw), *rot(hl, hw), *rot(-hl, hw)]
        self.canvas.create_polygon(pts, fill=body_color, outline="#111111", width=1, tags="dyn")
        
        # Headlights (front)
        dot = max(1.5, w * 0.1)
        for side in [-0.3, 0.3]:
            hx, hy = rot(hl * 0.9, hw * side * 2)
            c = "#ffffaa" if speed > 0.5 else "#333333"
            self.canvas.create_oval(hx - dot, hy - dot, hx + dot, hy + dot, fill=c, outline="", tags="dyn")
        
        # Brake lights (back, only when stopped)
        if speed < 0.3:
            for side in [-0.3, 0.3]:
                bx, by = rot(-hl * 0.9, hw * side * 2)
                self.canvas.create_oval(bx - dot, by - dot, bx + dot, by + dot, fill="#ff2222", outline="", tags="dyn")

    def _draw_signal(self, x, y, color, active):
        """Draw traffic light bulb with optional glow."""
        r = 7
        if active and color != "#e74c3c":
            gr = r + 5
            self.canvas.create_oval(x - gr, y - gr, x + gr, y + gr, fill="", outline=color, width=2, tags="dyn")
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=color, outline="#1a1a1a", width=1, tags="dyn")

    def update_frame(self):
        if not self.paused and self.frame_idx < len(self.history):
            self.canvas.delete("dyn")
            state = self.history[self.frame_idx]
            
            # Draw vehicles (clipped to sim area)
            for v in state['vehicles']:
                self._draw_vehicle(v)

            # Traffic Lights
            colors_map = {"GREEN": "#2ecc71", "YELLOW": "#f1c40f", "RED": "#e74c3c"}
            sig = state['signal_state']
            ns_c = colors_map["GREEN"] if sig == 'NS_GREEN' else (colors_map["YELLOW"] if sig == 'NS_YELLOW' else colors_map["RED"])
            ew_c = colors_map["GREEN"] if sig == 'EW_GREEN' else (colors_map["YELLOW"] if sig == 'EW_YELLOW' else colors_map["RED"])
            ns_act = sig in ['NS_GREEN', 'NS_YELLOW']
            ew_act = sig in ['EW_GREEN', 'EW_YELLOW']
            
            for ox, oy, col, act in [(-12,12,ns_c,ns_act),(12,-12,ns_c,ns_act),(12,12,ew_c,ew_act),(-12,-12,ew_c,ew_act)]:
                self._draw_signal(self.cx + ox * self.scale, self.cy - oy * self.scale, col, act)

            # ===== Dashboard =====
            self._draw_dashboard(state)
            
            self.frame_idx += self.speed_mult
        self.root.after(16, self.update_frame)

    def _draw_dashboard(self, state):
        PX = self.SIM_W + 25  # Left margin of panel text
        PW = self.WIDTH - 20  # Right edge for bars
        y = 20
        
        # ─── Header ───
        self.canvas.create_text(PX, y, text="TRAFFIC SIMULATION", fill="#00d084",
                                font=("Helvetica", 15, "bold"), anchor="w", tags="dyn")
        y += 22
        self.canvas.create_line(PX, y, PW, y, fill="#1a2332", width=1, tags="dyn")
        y += 16
        
        avg_wait = state['cum_wait'] / max(1, state['throughput'])
        
        # ─── Core Metrics ───
        sig_text = state['signal_state']
        sig_color = "#2ecc71" if 'GREEN' in sig_text else ("#f1c40f" if 'YELLOW' in sig_text else "#e74c3c")
        
        core = [
            ("Time", f"{state['time']:.1f} s", "#c8d0e0"),
            ("Signal", f"{sig_text} ({state['timer']:.1f}s)", sig_color),
            ("Throughput", f"{state['throughput']} veh", "#58a6ff"),
            ("Avg Wait", f"{avg_wait:.1f} s", "#ff7b72" if avg_wait > 30 else "#3fb950"),
        ]
        for label, val, vc in core:
            self.canvas.create_text(PX, y, text=label, fill="#6e7681", font=("Helvetica", 9), anchor="w", tags="dyn")
            self.canvas.create_text(PX + 80, y, text=val, fill=vc, font=("Helvetica", 11, "bold"), anchor="w", tags="dyn")
            y += 20
        
        # ─── Divider ───
        y += 4
        self.canvas.create_line(PX, y, PW, y, fill="#1a2332", width=1, tags="dyn")
        y += 10
        
        # ─── Models Section ───
        self.canvas.create_text(PX, y, text="Active Models", fill="#3fb950",
                                font=("Helvetica", 11, "bold"), anchor="w", tags="dyn")
        y += 18
        model_keys = [
            ("Demand", 'Traffic Demand', 'Poisson'),
            ("Queue", 'Queue Model', 'FIFO'),
            ("Car-Follow", 'Car Following', 'IDM'),
            ("Signal", 'Signal Control', 'Adaptive'),
            ("Turning", 'Turning Movement', 'Conflict Based'),
            ("Lane", 'Lane Change', 'None'),
        ]
        for short, key, default in model_keys:
            val = self.config.selections.get(key, default)
            self.canvas.create_text(PX + 4, y, text=f"{short}:", fill="#484f58", font=("Helvetica", 9), anchor="w", tags="dyn")
            self.canvas.create_text(PX + 80, y, text=val, fill="#8b949e", font=("Helvetica", 9), anchor="w", tags="dyn")
            y += 15
        
        # ─── Divider ───
        y += 4
        self.canvas.create_line(PX, y, PW, y, fill="#1a2332", width=1, tags="dyn")
        y += 10
        
        # ─── Performance Metrics ───
        self.canvas.create_text(PX, y, text="Performance Metrics", fill="#d29922",
                                font=("Helvetica", 11, "bold"), anchor="w", tags="dyn")
        y += 18
        
        L_measured = sum(state['q_lens'].values())
        lam = state['throughput'] / max(1, state['time'])
        L_theoretical = lam * avg_wait
        err = abs(L_measured - L_theoretical)
        
        generated = state['throughput'] + L_measured
        efficiency = (state['throughput'] / generated * 100) if generated > 0 else 0
        
        free_flow_time = 300.0 / 13.8
        tti = (avg_wait + free_flow_time) / free_flow_time
        
        if avg_wait < 10: los, los_c = 'A', '#3fb950'
        elif avg_wait < 20: los, los_c = 'B', '#3fb950'
        elif avg_wait < 35: los, los_c = 'C', '#d29922'
        elif avg_wait < 55: los, los_c = 'D', '#ff7b72'
        else: los, los_c = 'F', '#ff3333'
        
        perf = [
            ("Efficiency", f"{efficiency:.1f}%", "#3fb950" if efficiency > 40 else "#ff7b72"),
            ("TTI", f"{tti:.2f}", "#d29922" if tti > 2 else "#3fb950"),
            ("LOS", f"Grade {los}", los_c),
        ]
        for label, val, vc in perf:
            self.canvas.create_text(PX + 4, y, text=f"{label}:", fill="#6e7681", font=("Helvetica", 9), anchor="w", tags="dyn")
            self.canvas.create_text(PX + 80, y, text=val, fill=vc, font=("Helvetica", 10, "bold"), anchor="w", tags="dyn")
            y += 17
        
        # CO2
        idle_time_total = state['cum_wait']
        emission_g = (state['throughput'] * 150) + (idle_time_total * 10)
        self.canvas.create_text(PX + 4, y, text="CO₂:", fill="#6e7681", font=("Helvetica", 9), anchor="w", tags="dyn")
        self.canvas.create_text(PX + 80, y, text=f"{emission_g/1000:.2f} kg", fill="#ff7b72",
                                font=("Helvetica", 10, "bold"), anchor="w", tags="dyn")
        
        # ─── Divider ───
        y += 22
        self.canvas.create_line(PX, y, PW, y, fill="#1a2332", width=1, tags="dyn")
        y += 10
        
        # ─── Little's Law ───
        self.canvas.create_text(PX, y, text="Little's Law  L = λW", fill="#8b949e",
                                font=("Helvetica", 10, "bold"), anchor="w", tags="dyn")
        y += 18
        self.canvas.create_text(PX + 4, y, text=f"Measured: {L_measured:.0f}", fill="#c8d0e0",
                                font=("Helvetica", 9), anchor="w", tags="dyn")
        self.canvas.create_text(PX + 120, y, text=f"Theory: {L_theoretical:.1f}", fill="#c8d0e0",
                                font=("Helvetica", 9), anchor="w", tags="dyn")
        y += 16
        
        if err < 10:
            st_text, st_col = "✓ STABLE", "#3fb950"
        else:
            st_text, st_col = "✗ CONGESTED", "#ff3333"
        self.canvas.create_text(PX + 4, y, text=st_text, fill=st_col,
                                font=("Helvetica", 11, "bold"), anchor="w", tags="dyn")
        
        # ─── Divider ───
        y += 24
        self.canvas.create_line(PX, y, PW, y, fill="#1a2332", width=1, tags="dyn")
        y += 10
        
        # ─── Queue Length Mini Bars ───
        self.canvas.create_text(PX, y, text="Queue Lengths", fill="#8b949e",
                                font=("Helvetica", 10, "bold"), anchor="w", tags="dyn")
        y += 18
        
        bar_colors = {'N': '#58a6ff', 'S': '#f0883e', 'E': '#3fb950', 'W': '#ff7b72'}
        dir_labels = {'N': 'North', 'S': 'South', 'E': 'East', 'W': 'West'}
        max_q = max(max(state['q_lens'].values()), 1)
        bar_max_w = 140
        
        for d_key in ['N', 'S', 'E', 'W']:
            q_len = state['q_lens'][d_key]
            self.canvas.create_text(PX + 4, y, text=dir_labels[d_key], fill="#6e7681",
                                    font=("Helvetica", 8), anchor="w", tags="dyn")
            # Bar background
            bx = PX + 50
            self.canvas.create_rectangle(bx, y - 5, bx + bar_max_w, y + 5,
                                         fill="#161b22", outline="#21262d", tags="dyn")
            # Bar fill
            fill_w = max(2, (q_len / max_q) * bar_max_w)
            self.canvas.create_rectangle(bx, y - 5, bx + fill_w, y + 5,
                                         fill=bar_colors[d_key], outline="", tags="dyn")
            # Count label
            self.canvas.create_text(bx + bar_max_w + 8, y, text=str(q_len), fill="#c8d0e0",
                                    font=("Helvetica", 9, "bold"), anchor="w", tags="dyn")
            y += 18
        
        # ─── Playback Controls ───
        y += 8
        self.canvas.create_text(PX, y, text=f"[Space] Pause   [← →] Speed ×{self.speed_mult}",
                                fill="#30363d", font=("Helvetica", 8), anchor="w", tags="dyn")

    def run(self):
        self.update_frame()
        self.root.mainloop()

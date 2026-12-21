import random
import time
import tkinter as tk

WIDTH = 680
HEIGHT = 680
HUD_HEIGHT = 96
ROAD_LEFT = 160
ROAD_RIGHT = 520
LANE_XS = [220, 340, 460]
BIKE_Y = 565
FPS_MS = 16  # ~60 FPS

GEARS: list[str | int] = ["N", 1, 2, 3, 4, 5]
GEAR_SPEEDS: dict[str | int, float] = {
    "N": 0.0,
    1: 22.0,
    2: 44.0,
    3: 66.0,
    4: 88.0,
    5: 110.0,
}
CLUTCH_WINDOW_SEC = 0.75


class BikeGame:
    """2D vertical-scrolling motorcycle game with clutch + forward-tap gear shifting."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("2D Vertical Bike Ride - Clutch & Gears")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#16a34a", highlightthickness=0)
        self.canvas.pack()

        self.keys_down: set[str] = set()
        self.root.bind("<KeyPress>", self._on_key_press)
        self.root.bind("<KeyRelease>", self._on_key_release)

        self.reset_game()
        self._tick()

    def reset_game(self) -> None:
        """Reset all ride state, roadside scenery, entities, and HUD metrics."""
        self.running = False
        self.game_over = False
        self.gear_index = 0  # Starts in Neutral ("N")
        self.speed = 0.0
        self.lane_index = 1
        self.bike_x = float(LANE_XS[self.lane_index])
        self.lean = 0.0

        self.clutch_until = 0.0
        self.distance_m = 0.0
        self.score = 0
        self.lives = 3
        self.invuln_ticks = 0
        self.start_time: float | None = None
        self.elapsed_sec = 0.0

        self.command = "stop"
        self.sound_text = "Press ENTER to start the engine!"

        self.road_offset = 0.0
        self.trees = [
            [side, y]
            for y in range(HUD_HEIGHT, HEIGHT + 80, 110)
            for side in (random.randint(35, 115), random.randint(565, 645))
        ]
        self.particles: list[dict[str, float]] = []
        self.entities: list[dict[str, float | str]] = []
        self.spawn_cooldown = 40

    @property
    def current_gear(self) -> str | int:
        return GEARS[self.gear_index]

    @property
    def clutch_engaged(self) -> bool:
        return "space" in self.keys_down or time.time() <= self.clutch_until

    def _on_key_press(self, event: tk.Event) -> None:
        key = event.keysym.lower()
        # Ignore OS auto-repeat so gear shifts require deliberate taps
        if key in self.keys_down:
            return
        self.keys_down.add(key)

        if key == "r" and self.game_over:
            self.reset_game()
            return
        if self.game_over:
            return

        if key in ("return", "e"):
            self.apply_command("stop" if self.running else "start")
            return

        if key == "space":
            self.clutch_until = time.time() + CLUTCH_WINDOW_SEC
            return

        if not self.running:
            if key in ("up", "w", "down", "s", "left", "a", "right", "d"):
                self.sound_text = "Engine is OFF! Press ENTER to start first."
            return

        if key in ("left", "a"):
            self.lane_index = max(0, self.lane_index - 1)
        elif key in ("right", "d"):
            self.lane_index = min(len(LANE_XS) - 1, self.lane_index + 1)
        elif key in ("up", "w"):
            self._handle_forward_tap()
        elif key in ("down", "s"):
            self._handle_down_tap()

    def _on_key_release(self, event: tk.Event) -> None:
        self.keys_down.discard(event.keysym.lower())

    def _handle_forward_tap(self) -> None:
        if self.clutch_engaged:
            if self.gear_index < len(GEARS) - 1:
                self.gear_index += 1
                self.clutch_until = 0.0
                self.apply_command("accelerate")
            else:
                self.sound_text = "Already in top Gear 5! Speed steady."
        else:
            # No clutch: speed stays steady in the current gear
            self.sound_text = f"Hold SPACE (Clutch) + tap W/↑ to shift! Steady in Gear {self.current_gear}."

    def _handle_down_tap(self) -> None:
        if self.clutch_engaged and self.gear_index > 0:
            self.gear_index -= 1
            self.clutch_until = 0.0
            self.apply_command("slow")

    def apply_command(self, command: str) -> None:
        """Process a bike command with match/case and update sound/state."""
        self.command = command
        match command:
            case "start":
                self.running = True
                self.gear_index = 0
                self.speed = 0.0
                if self.start_time is None:
                    self.start_time = time.time()
                self.sound_text = "Bhrummm! bhrumm! Bhrummm! (Hold SPACE + tap W/↑ for Gear 1)"
                self._emit_exhaust(count=6, boost=True)
            case "accelerate":
                if not self.running:
                    self.sound_text = "Start the bike first! (Press ENTER)"
                    return
                self.sound_text = (
                    f"Gear {self.current_gear}! Bhuuuuuuuuuuu! Bhuuuuuuuuuuuuuuuuuuuuuuuuuuuu!"
                )
                self._emit_exhaust(count=4, boost=True)
            case "cruise":
                self.sound_text = f"Steady at {self.speed:.0f} km/h (Gear {self.current_gear})"
            case "slow":
                self.sound_text = "Bhuuuuuuuuuuu! Chi chi chi chiiii, Bhuuu"
            case "stop":
                self.gear_index = 0
                self.speed = 0.0
                self.running = False
                self.sound_text = "Chi chi chi chiiii, thi-thi-thi-clickk!"
            case _:
                self.sound_text = "..."

    def _emit_exhaust(self, count: int, boost: bool) -> None:
        for _ in range(count):
            self.particles.append(
                {
                    "x": self.bike_x + 12.0 + random.uniform(-2, 2),
                    "y": BIKE_Y + 34.0,
                    "vx": random.uniform(-0.4, 0.5),
                    "vy": 2.0 + self.speed * 0.05 + (1.6 if boost else 0.0),
                    "r": random.uniform(4.0, 7.5),
                    "life": 1.0,
                }
            )

    def _update_physics(self) -> None:
        if self.game_over:
            return

        if self.running:
            if self.start_time is not None:
                self.elapsed_sec = time.time() - self.start_time

            target_speed = GEAR_SPEEDS[self.current_gear]
            braking = ("down" in self.keys_down or "s" in self.keys_down) and not self.clutch_engaged

            if braking and self.speed > 0:
                self.speed = max(0.0, self.speed - 1.8)
                self.apply_command("slow")
            else:
                # Smoothly reach and stay steady at the current gear's speed
                diff = target_speed - self.speed
                if abs(diff) < 0.25:
                    self.speed = target_speed
                    if self.command in ("accelerate", "slow") and self.speed > 0:
                        self.apply_command("cruise")
                elif diff > 0:
                    self.speed += min(diff, 0.85)
                else:
                    self.speed -= min(-diff, 0.95)

            if self.speed > 0 and random.random() < 0.18:
                self._emit_exhaust(count=1, boost=False)

        # Smooth horizontal lane change and bike lean
        target_x = float(LANE_XS[self.lane_index])
        dx = target_x - self.bike_x
        self.bike_x += dx * 0.24
        self.lean = max(-8.0, min(8.0, dx * 0.12))

        # Scroll road downward proportional to forward speed
        world_px = self.speed * 0.16
        self.road_offset = (self.road_offset + world_px) % 80
        self.distance_m += self.speed * (FPS_MS / 1000.0) / 3.6
        if self.speed > 5:
            self.score += int(world_px * 0.1)

        # Scroll roadside trees downward
        for tree in self.trees:
            tree[1] += world_px
            if tree[1] > HEIGHT + 40:
                tree[1] = HUD_HEIGHT - random.randint(20, 70)

        # Exhaust smoke particles
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["r"] += 0.3
            p["life"] -= 0.05
        self.particles = [p for p in self.particles if p["life"] > 0]

        # Spawn and move obstacles / pickups
        if self.running and self.speed > 6:
            self.spawn_cooldown -= 1
            if self.spawn_cooldown <= 0:
                self._spawn_entity()
                min_gap = max(22, int(66 - self.speed * 0.34))
                self.spawn_cooldown = random.randint(min_gap, min_gap + 26)

        if self.invuln_ticks > 0:
            self.invuln_ticks -= 1

        self._update_entities(world_px)

    def _spawn_entity(self) -> None:
        lane = random.randint(0, len(LANE_XS) - 1)
        roll = random.random()
        if roll < 0.24:
            kind = "coin"
        elif roll < 0.34:
            kind = "fuel"
        elif roll < 0.60:
            kind = "cone"
        elif roll < 0.82:
            kind = "barrier"
        else:
            kind = "rock"

        self.entities.append(
            {"kind": kind, "lane": lane, "x": float(LANE_XS[lane]), "y": float(HUD_HEIGHT - 25)}
        )

    def _update_entities(self, world_px: float) -> None:
        kept: list[dict[str, float | str]] = []
        for ent in self.entities:
            ent["y"] = float(ent["y"]) + world_px
            ex = float(ent["x"])
            ey = float(ent["y"])
            if ey > HEIGHT + 50:
                continue

            hit_x = abs(ex - self.bike_x) < 28
            hit_y = abs(ey - BIKE_Y) < 38
            if hit_x and hit_y:
                kind = str(ent["kind"])
                if kind == "coin":
                    self.score += 30
                    self.sound_text = "Ding! +30 bonus points!"
                    continue
                if kind == "fuel":
                    self.score += 20
                    self.sound_text = "Fuel pickup! +20 bonus points!"
                    continue
                if self.invuln_ticks == 0:
                    self.lives -= 1
                    self.invuln_ticks = 55
                    self.speed = max(self.speed * 0.4, 0.0)
                    self.sound_text = "CRASH! Chi chi chi chiiii!"
                    if self.lives <= 0:
                        self.lives = 0
                        self.game_over = True
                        self.apply_command("stop")
                        self.sound_text = "Bike wrecked! Press R to ride again."
                    continue

            kept.append(ent)
        self.entities = kept

    def _draw(self) -> None:
        c = self.canvas
        c.delete("all")

        # Grass shoulders & trees
        c.create_rectangle(0, HUD_HEIGHT, WIDTH, HEIGHT, fill="#16a34a", outline="")
        for tx, ty in self.trees:
            c.create_oval(tx - 24, ty - 24, tx + 24, ty + 24, fill="#15803d", outline="#14532d", width=2)
            c.create_oval(tx - 12, ty - 14, tx + 10, ty + 8, fill="#22c55e", outline="")

        # Vertical 3-lane highway
        c.create_rectangle(ROAD_LEFT - 10, HUD_HEIGHT, ROAD_LEFT, HEIGHT, fill="#eab308", outline="")
        c.create_rectangle(ROAD_RIGHT, HUD_HEIGHT, ROAD_RIGHT + 10, HEIGHT, fill="#eab308", outline="")
        c.create_rectangle(ROAD_LEFT, HUD_HEIGHT, ROAD_RIGHT, HEIGHT, fill="#334155", outline="")

        for lane_div_x in (280, 400):
            y = HUD_HEIGHT - 80 + self.road_offset
            while y < HEIGHT:
                c.create_rectangle(lane_div_x - 3, y, lane_div_x + 3, y + 44, fill="#f8fafc", outline="")
                y += 80

        # Exhaust smoke particles
        for p in self.particles:
            shade = "#e2e8f0" if p["life"] > 0.5 else "#cbd5e1"
            r = p["r"]
            c.create_oval(p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r, fill=shade, outline="")

        # Obstacles & pickups
        for ent in self.entities:
            self._draw_entity(ent)

        # Player motorcycle
        if self.invuln_ticks % 6 < 4:
            self._draw_bike()

        # HUD & overlays
        self._draw_hud()
        if not self.running and not self.game_over:
            self._draw_banner(
                "Press ENTER to START engine!",
                "SPACE (Clutch) + tap W/↑ = Gear Up  |  SPACE + S/↓ = Gear Down  |  A/D or ←/→ = Lanes",
            )
        elif self.game_over:
            self._draw_banner(
                f"RIDE OVER!  Score: {self.score}  |  Distance: {self.distance_m:.0f} m",
                "Press R to Ride Again",
            )

    def _draw_entity(self, ent: dict[str, float | str]) -> None:
        c = self.canvas
        x = float(ent["x"])
        y = float(ent["y"])
        kind = str(ent["kind"])

        if kind == "cone":
            c.create_oval(x - 15, y - 15, x + 15, y + 15, fill="#f97316", outline="#ea580c", width=2)
            c.create_oval(x - 7, y - 7, x + 7, y + 7, fill="#ffffff", outline="")
            c.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#f97316", outline="")
        elif kind == "barrier":
            c.create_rectangle(x - 28, y - 10, x + 28, y + 10, fill="#facc15", outline="#1e293b", width=2)
            c.create_rectangle(x - 16, y - 10, x - 4, y + 10, fill="#1e293b", outline="")
            c.create_rectangle(x + 4, y - 10, x + 16, y + 10, fill="#1e293b", outline="")
        elif kind == "rock":
            c.create_oval(x - 18, y - 14, x + 18, y + 14, fill="#64748b", outline="#475569", width=2)
        elif kind == "coin":
            c.create_oval(x - 13, y - 13, x + 13, y + 13, fill="#facc15", outline="#ca8a04", width=2)
            c.create_text(x, y, text="$", fill="#854d0e", font=("Segoe UI", 11, "bold"))
        elif kind == "fuel":
            c.create_rectangle(x - 12, y - 14, x + 12, y + 14, fill="#ef4444", outline="#991b1b", width=2)
            c.create_text(x, y + 1, text="F", fill="#ffffff", font=("Segoe UI", 10, "bold"))

    def _draw_bike(self) -> None:
        c = self.canvas
        x = self.bike_x
        y = BIKE_Y
        lean = self.lean

        # Headlight beam shining upward
        if self.running:
            c.create_polygon(
                x - 6 + lean, y - 32,
                x + 6 + lean, y - 32,
                x + 36 + lean * 2, y - 180,
                x - 36 + lean * 2, y - 180,
                fill="#fef9c3",
                stipple="gray25",
                outline="",
            )

        # Top-down tires
        c.create_rectangle(x - 5 + lean, y - 36, x + 5 + lean, y - 14, fill="#0f172a", outline="#475569")
        c.create_rectangle(x - 6, y + 12, x + 6, y + 34, fill="#0f172a", outline="#475569")

        # Exhaust pipe
        c.create_rectangle(x + 7, y + 6, x + 12, y + 32, fill="#cbd5e1", outline="#64748b")

        # Handlebars & headlight
        c.create_line(x - 18 + lean, y - 18, x + 18 + lean, y - 18, fill="#e2e8f0", width=4)
        c.create_oval(x - 5 + lean, y - 27, x + 5 + lean, y - 19, fill="#fef08a", outline="#ca8a04")

        # Bike body & red fuel tank
        c.create_polygon(
            x - 9 + lean, y - 14,
            x + 9 + lean, y - 14,
            x + 10, y + 20,
            x - 10, y + 20,
            fill="#dc2626",
            outline="#7f1d1d",
            width=2,
        )

        # Rider shoulders & helmet (top-down)
        c.create_oval(x - 14 + lean * 0.5, y - 8, x + 14 + lean * 0.5, y + 14, fill="#1e293b", outline="")
        c.create_oval(x - 9 + lean * 0.6, y - 12, x + 9 + lean * 0.6, y + 6, fill="#f8fafc", outline="#0f172a", width=2)
        c.create_arc(x - 7 + lean * 0.6, y - 11, x + 7 + lean * 0.6, y - 1, start=20, extent=140, fill="#0284c7", outline="")

    def _draw_hud(self) -> None:
        c = self.canvas
        c.create_rectangle(0, 0, WIDTH, HUD_HEIGHT, fill="#0f172a", outline="")
        c.create_line(0, HUD_HEIGHT, WIDTH, HUD_HEIGHT, fill="#38bdf8", width=2)

        hearts = "♥ " * self.lives + "♡ " * (3 - self.lives)
        clutch_label = "IN" if self.clutch_engaged else "OUT"
        clutch_color = "#22d3ee" if self.clutch_engaged else "#94a3b8"

        stats = (
            f"SPEED: {self.speed:5.1f} km/h  |  "
            f"GEAR: {self.current_gear}  |  "
            f"DIST: {self.distance_m:5.1f} m  |  "
            f"TIME: {self.elapsed_sec:4.1f} s  |  "
            f"SCORE: {self.score}  |  "
            f"{hearts.strip()}"
        )
        c.create_text(16, 22, anchor="w", text=stats, fill="#f8fafc", font=("Consolas", 10, "bold"))
        c.create_text(16, 48, anchor="w", text=f"CLUTCH (SPACE): {clutch_label}", fill=clutch_color, font=("Consolas", 10, "bold"))
        c.create_text(
            16,
            74,
            anchor="w",
            text=f"[{self.command.upper()}]  {self.sound_text}",
            fill="#fde047",
            font=("Consolas", 10, "bold"),
        )

    def _draw_banner(self, title: str, subtitle: str) -> None:
        c = self.canvas
        c.create_rectangle(45, 290, WIDTH - 45, 395, fill="#0f172a", outline="#38bdf8", width=2)
        c.create_text(WIDTH // 2, 325, text=title, fill="#fde047", font=("Segoe UI", 14, "bold"))
        c.create_text(WIDTH // 2, 362, text=subtitle, fill="#e2e8f0", font=("Segoe UI", 10))

    def _tick(self) -> None:
        self._update_physics()
        self._draw()
        self.root.after(FPS_MS, self._tick)


def main() -> None:
    root = tk.Tk()
    BikeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()

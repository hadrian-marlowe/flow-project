"""Physics engine for a ball flying under gravity, with or without air.

This is a *time-stepping* simulation. Instead of plugging numbers into the
parabola formulas, we move the ball forward in tiny slices of time. In each
slice the forces (gravity, and air drag if it is on) nudge the velocity, then
the velocity nudges the position.

Air resistance is one number in the loop, `drag` = ½·ρ·C_d·A / m. With
drag = 0 this is the no-air ball from project 1, exactly.

Every line that does physics is marked with a `# PHYSICS:` comment.

The exact formulas (`exact_*` functions) are the textbook answers. They are
used by the tests to prove the simulation is right, and on screen to draw the
small cross where the equation says the ball should be.
"""

import math
from dataclasses import dataclass
from typing import Tuple

import numpy as np


@dataclass
class Flight:
    """The stored result of one simulated flight.

    Every array has the same length; index i is one moment in time.
    """

    t: np.ndarray  # time, s
    x: np.ndarray  # sideways position, m
    y: np.ndarray  # height, m
    vx: np.ndarray  # sideways velocity, m/s
    vy: np.ndarray  # up/down velocity, m/s (negative = falling)
    drag: float = 0.0  # the drag number ½·ρ·C_d·A / m this flight used (0 = no air)
    dt: float = 0.0  # the time slice this flight used, s

    @property
    def speed(self) -> np.ndarray:
        """Total speed at every moment (length of the velocity arrow)."""
        return np.hypot(self.vx, self.vy)  # PHYSICS: speed = sqrt(vx² + vy²)

    @property
    def flight_time(self) -> float:
        """Time when the ball lands, s."""
        return float(self.t[-1])

    @property
    def max_height(self) -> float:
        """Highest point reached, m."""
        return float(self.y.max())

    @property
    def x0(self) -> float:
        """Where the ball started sideways, m."""
        return float(self.x[0])

    @property
    def range(self) -> float:
        """How far sideways the ball travelled before landing, m.

        Negative for a throw to the left.
        """
        return float(self.x[-1] - self.x[0])

    def index_at_time(self, t: float) -> int:
        """Index of the stored sample closest to time t (clamped to the ends)."""
        i = int(np.argmin(np.abs(self.t - t)))
        return max(0, min(i, len(self.t) - 1))


def step(
    x: float, y: float, vx: float, vy: float, dt: float, g: float, drag: float = 0.0
) -> Tuple[float, float, float, float]:
    """Move the ball forward by one tiny slice of time `dt`.

    Gravity pulls down. Air drag (when drag > 0) pushes straight against the
    motion, harder the faster the ball goes. We update the velocity first and
    then use the *new* velocity to move the position (this is called
    "semi-implicit Euler" and is a little more accurate than the other order).

    `drag` is ½·ρ·C_d·A / m. With drag = 0 there is no air and vx never changes.
    """
    speed = math.sqrt(vx * vx + vy * vy)  # PHYSICS: speed = √(vx² + vy²)
    ax = -drag * speed * vx  # PHYSICS: drag pushes back against the sideways motion
    ay = -g - drag * speed * vy  # PHYSICS: gravity pulls down, drag pushes against up/down motion
    vx_new = vx + ax * dt  # PHYSICS: acceleration changes the sideways velocity
    vy_new = vy + ay * dt  # PHYSICS: acceleration changes the up/down velocity
    x_new = x + vx_new * dt  # PHYSICS: sideways position moves by the (new) sideways velocity
    y_new = y + vy_new * dt  # PHYSICS: height moves by the (new) vertical velocity
    return x_new, y_new, vx_new, vy_new


def _check_gravity(g: float) -> None:
    if g <= 0:
        raise ValueError("gravity must be a positive number (like 9.8)")


def _launch_velocity(speed: float, angle_deg: float) -> Tuple[float, float]:
    """Split a launch speed and angle into sideways and upward parts."""
    angle = math.radians(angle_deg)
    vx = speed * math.cos(angle)  # PHYSICS: sideways part of the launch velocity
    vy = speed * math.sin(angle)  # PHYSICS: upward part of the launch velocity
    return vx, vy


def simulate(
    speed: float,
    angle_deg: float,
    g: float = 9.8,
    start_height: float = 0.0,
    dt: float = 0.001,
    start_x: float = 0.0,
    max_steps: int = 5_000_000,
    drag: float = 0.0,
) -> Flight:
    """Run the whole flight in tiny time slices and return the stored samples.

    The loop runs until the ball comes back down to the ground (y = 0). The
    last sample is clipped so it sits exactly on the ground. A flight that
    would need more than `max_steps` slices is refused instead of filling up
    the computer's memory.

    `drag` is ½·ρ·C_d·A / m (see `Air.drag_per_mass`). 0 means no air.
    """
    if not all(math.isfinite(v) for v in (speed, angle_deg, g, start_height, dt, start_x, drag)):
        raise ValueError("every number must be an ordinary finite number")
    _check_gravity(g)
    if drag < 0:
        raise ValueError("drag can't be negative")
    vx, vy = _launch_velocity(speed, angle_deg)
    t, x, y = 0.0, start_x, start_height

    ts, xs, ys, vxs, vys = [t], [x], [y], [vx], [vy]

    # Already on the ground and not going up: there is no flight at all.
    if y <= 0 and vy <= 0:
        return _make_flight(ts, xs, ys, vxs, vys, drag, dt)

    while True:
        if len(ts) > max_steps:
            raise ValueError("flight too long to simulate")
        x_new, y_new, vx_new, vy_new = step(x, y, vx, vy, dt, g, drag)  # PHYSICS: one time slice
        t_new = t + dt
        if y_new < 0:
            # The ball crossed below the ground during this slice. Find the
            # fraction of the slice where it hit y = 0 and clip to that point.
            fraction = y / (y - y_new)  # 0 = start of slice, 1 = end of slice
            t_hit = t + fraction * dt
            x_hit = x + fraction * (x_new - x)
            vy_hit = vy + fraction * (vy_new - vy)
            ts.append(t_hit)
            xs.append(x_hit)
            ys.append(0.0)
            vxs.append(vx_new)
            vys.append(vy_hit)
            break
        t, x, y, vx, vy = t_new, x_new, y_new, vx_new, vy_new
        ts.append(t)
        xs.append(x)
        ys.append(y)
        vxs.append(vx)
        vys.append(vy)

    return _make_flight(ts, xs, ys, vxs, vys, drag, dt)


def _make_flight(ts, xs, ys, vxs, vys, drag: float, dt: float) -> Flight:
    """Pack the lists of samples into a Flight."""
    arrays = [np.array(v) for v in (ts, xs, ys, vxs, vys)]
    return Flight(*arrays, drag=drag, dt=dt)


def exact_position(
    t: float,
    speed: float,
    angle_deg: float,
    g: float = 9.8,
    start_height: float = 0.0,
    start_x: float = 0.0,
) -> Tuple[float, float]:
    """Textbook position at time t (no air)."""
    vx, vy = _launch_velocity(speed, angle_deg)
    x = start_x + vx * t  # PHYSICS: x = x0 + vx · t
    y = start_height + vy * t - 0.5 * g * t * t  # PHYSICS: y = h + vy·t − ½·g·t²
    return x, y


def exact_velocity(
    t: float, speed: float, angle_deg: float, g: float = 9.8
) -> Tuple[float, float]:
    """Textbook velocity at time t (no air)."""
    vx, vy = _launch_velocity(speed, angle_deg)
    return vx, vy - g * t  # PHYSICS: vx stays the same; vy = vy0 − g·t


def exact_flight_time(
    speed: float, angle_deg: float, g: float = 9.8, start_height: float = 0.0
) -> float:
    """Textbook time until the ball lands (solves y = 0 for t)."""
    _check_gravity(g)
    _, vy = _launch_velocity(speed, angle_deg)
    # PHYSICS: 0 = h + vy·t − ½·g·t²  →  t = (vy + sqrt(vy² + 2·g·h)) / g
    return (vy + math.sqrt(vy * vy + 2 * g * start_height)) / g


# ---------------------------------------------------------------------------
# Air resistance settings
# ---------------------------------------------------------------------------


def area_from_diameter_cm(d_cm: float) -> float:
    """Cross-section area (m²) of a ball whose diameter is d_cm centimetres."""
    radius_m = d_cm / 100 / 2  # PHYSICS: cm → m, then half the diameter is the radius
    return math.pi * radius_m * radius_m  # PHYSICS: area of a circle = π·r²


def diameter_cm_from_area(area: float) -> float:
    """Diameter (cm) of a ball whose cross-section area is `area` m²."""
    return 2 * math.sqrt(area / math.pi) * 100  # PHYSICS: d = 2·√(A/π), then m → cm


AREA_BASEBALL = area_from_diameter_cm(7.4)  # m², a baseball is 7.4 cm across


@dataclass
class Air:
    """One path's air settings: the fluid and the ball.

    rho  = fluid density, kg/m³ (sea-level air 1.2)
    area = the ball's cross-section area, m²
    cd   = drag coefficient, no units (a smooth ball is about 0.47)
    mass = the ball's mass, kg
    on   = False means no air at all for this path
    """

    on: bool = False
    rho: float = 1.2
    area: float = AREA_BASEBALL
    cd: float = 0.47
    mass: float = 0.145

    @property
    def diameter_cm(self) -> float:
        """The ball's diameter in cm, worked out from its area."""
        return diameter_cm_from_area(self.area)

    def set_diameter_cm(self, d: float) -> None:
        """Change the ball's size by giving its diameter in cm."""
        self.area = area_from_diameter_cm(d)

    def drag_constant(self) -> float:
        """½·ρ·C_d·A: multiply by v² to get the drag force in newtons."""
        return 0.5 * self.rho * self.cd * self.area  # PHYSICS: the part of ½ρC_dA·v² that isn't speed

    def weight(self, g: float) -> float:
        """The ball's weight (gravity's pull on it), in newtons."""
        return self.mass * g  # PHYSICS: weight = m·g

    def drag_per_mass(self) -> float:
        """The drag number the engine needs: ½·ρ·C_d·A / m (0 when air is off)."""
        if not self.on:
            return 0.0
        return self.drag_constant() / self.mass  # PHYSICS: drag = ½ρC_dA / m

    def terminal_speed(self, g: float) -> float:
        """The fastest the ball can fall in this fluid, m/s (infinite with no drag)."""
        drag = self.drag_per_mass()
        if drag == 0:
            return math.inf
        return math.sqrt(g / drag)  # PHYSICS: falling stops speeding up when drag·v² = g


def drag_force(air: Air, speed: float) -> float:
    """Size of the air's push on the ball at this speed, in newtons."""
    if not air.on:
        return 0.0
    return air.drag_constant() * speed * speed  # PHYSICS: F = ½·ρ·C_d·A·v²


def choose_dt(dt: float, drag: float, v0: float, g: float) -> float:
    """Pick a time slice small enough for this fluid.

    In one slice, drag may change the velocity by at most 5%. The ball never
    goes faster than the larger of its launch speed and its terminal speed, so
    that sets the slice. Thin air keeps `dt`; thick fluids get finer slices.
    """
    if drag <= 0:
        return dt
    terminal = math.sqrt(g / drag)  # PHYSICS: terminal speed v_t = √(g / drag)
    fastest = max(abs(v0), terminal)
    return min(dt, 0.05 / (drag * fastest))  # PHYSICS: drag·v·dt ≤ 5% of the velocity

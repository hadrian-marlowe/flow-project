"""Simulation 2: a ball thrown with air resistance, two paths at once.

Run it with:  make run

A window opens with:
  - the path equation across the top, with your numbers in it
    (click a number to jump to its box)
  - the plot, with a time slider and Play / Step / pause-every / jump-to-t
    controls underneath
  - fold-out sections on the right: Launch, Air resistance, Gravity, View
    and Readout (click a section's title to open or close it)
  - each path has its own air settings; a × in the path's colour shows
    where the ball would be with no air

Type new numbers and press Enter, then press Play ("Launch") to use them.
Space = Play / Pause. Right arrow = Step.

The numbers below are only what the boxes start with. You can change
everything on screen, so you never have to edit this file to experiment.

Where the physics is:
  - src/flow_project/projectile.py   lines marked `# PHYSICS:` (the time-slice
                                     loop with gravity and drag, and the Air class)
  - src/flow_project/launch.py       lines marked `# PHYSICS:` (vx, vy <-> v0, θ)
"""

from src.flow_project.launch import Launch
from src.flow_project.launch_window import LaunchWindow
from src.flow_project.projectile import Air, area_from_diameter_cm

# ---------------------------------------------------------------------------
# SETTINGS — what the boxes show when the window opens
# ---------------------------------------------------------------------------

# Path A (blue). x0, y0 in m; v0 in m/s; angle_deg in degrees above the ground.
PATH_A = dict(x0=0.0, y0=0.0, v0=20.0, angle_deg=45.0)

# Path B (orange). Same meaning as Path A.
PATH_B = dict(x0=0.0, y0=5.0, v0=20.0, angle_deg=30.0)
PATH_B_ON = True  # False = start with only Path A showing

GRAVITY = 9.8  # m/s². Earth 9.8, Moon 1.6, Mars 3.7, Jupiter 24.8

# Air resistance for each path. Starting values: a baseball in sea-level air.
#   on          True = this path flies with air, False = no air at all
#   rho         density of the air (or other fluid), kg/m³. Sea-level air 1.2, water 1000
#   diameter_cm the ball's diameter in centimetres (a baseball is 7.4)
#   cd          drag coefficient, no units. A smooth ball is about 0.47
#   mass        the ball's mass, kg (a baseball is 0.145)
AIR_A = dict(on=False, rho=1.2, diameter_cm=7.4, cd=0.47, mass=0.145)  # Path A: no air
AIR_B = dict(on=True, rho=1.2, diameter_cm=7.4, cd=0.47, mass=0.145)  # Path B: with air

# Which fold-out sections on the right start open.
# Choose from "launch", "air", "gravity", "view", "readout".
SECTIONS_OPEN = ["launch", "air", "readout"]

# How the simulation runs
DT = 0.001  # s. Size of each tiny time slice. Smaller = more accurate.

# How the animation plays
FRAME_DT = 0.02  # s of simulated time shown per animation frame
PAUSE_INTERVAL = 0.5  # s. Spacing for "pause every" and for Step
AUTO_PAUSE = False  # True = start with "pause every" ticked
PLAYBACK_SPEED = 0.5  # 0.25, 0.5 or 1.0 (1.0 = real time)

# ---------------------------------------------------------------------------
# End of settings.
# ---------------------------------------------------------------------------


def _make_air(settings: dict) -> Air:
    """Turn one of the AIR_ settings above into the engine's Air object."""
    return Air(
        on=settings["on"],
        rho=settings["rho"],
        area=area_from_diameter_cm(settings["diameter_cm"]),
        cd=settings["cd"],
        mass=settings["mass"],
    )


def build_window() -> LaunchWindow:
    """Make the window from the settings above (without showing it)."""
    return LaunchWindow(
        [Launch(**PATH_A), Launch(**PATH_B)],
        airs=[_make_air(AIR_A), _make_air(AIR_B)],
        g=GRAVITY,
        dt=DT,
        frame_dt=FRAME_DT,
        pause_interval=PAUSE_INTERVAL,
        auto_pause=AUTO_PAUSE,
        playback_speed=PLAYBACK_SPEED,
        path_b_on=PATH_B_ON,
        sections_open=SECTIONS_OPEN,
        title="Ball with air",
    )


def main(show: bool = True) -> LaunchWindow:
    """Build the window and, unless show is False, open it."""
    window = build_window()
    if show:
        window.run()
    return window


if __name__ == "__main__":
    main()

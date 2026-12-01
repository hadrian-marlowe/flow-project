# Ball with air

A ball thrown with gravity and air resistance. Two paths, A (blue) and B
(orange), fly at the same time so you can compare them. Each path has its own
air: fly A with no air and B with air, or B in thicker air than A, and watch
the paths split apart.

## Run it

```
make run
```

## The window

| Area | What it does |
|---|---|
| Equation banner (top) | `r(t)` with the selected path's numbers in it. Click a number to jump to its box. The A / B buttons pick which path it shows. When that path has air on, a second line shows the drag force with its numbers: `F_drag = ½ · ρ · C_d · A · v²`. Click ρ, C_d or A to jump to its box. |
| Plot | Balls, dotted trails, velocity arrows, numbers next to each ball, and a × in each path's colour: the **no-air ghost**, where the no-air equation puts that ball. |
| Ghost × | It flies the whole no-air parabola on its own clock and stops on its no-air landing spot. With air on, the real ball lands short of it; the gap between the two landing spots is the range lost to air. With air off, the × sits on the ball. Playback runs until every ball *and* every × has landed. |
| Time slider | Drag to any moment. Doesn't leave markers. |
| Play / Pause | Starts and pauses. Says **Launch** when you've typed new numbers; press it to use them. |
| Step › | Jumps to the next multiple of the "pause every" time. |
| pause every __ s | Tick it to make the flight stop by itself at that spacing. Off by default. |
| jump to t + Go | Lands on an exact time. |
| Clear markers | Removes the grey ghost circles. |
| speed | 0.25×, 0.5× or real time. |
| Fold-out sections (right) | Click a section's title (▾ open, ▸ closed) to open or close it. If there isn't room, the section that has been open longest closes, and the status line says which. Starts with Launch, Air resistance and Readout open. |
| Launch | x₀, y₀, v₀, θ, vₓ, v_y for each path. v₀/θ and vₓ/v_y are the same arrow two ways: change one pair and the other updates. Press Enter to confirm a box. **show path B** turns the second path off. |
| Air resistance | For each path: an **air on** tick box, then ρ (fluid density, kg/m³), d (ball diameter, cm), A (cross-section area, m²), C_d (drag coefficient) and m (mass, kg). d and A are linked: type one and the other updates. Unticking **air on** greys the boxes but keeps your numbers. Starts as a baseball in sea-level air, with A off and B on. |
| Gravity | Gravity box and Earth / Moon / Mars / Jupiter buttons. |
| View | x and y axis min / max; Auto-fit; show/hide arrows, numbers and the ×. |
| Readout | Both balls' x, y, vx, vy, speed, range, max height and flight time, then the air rows: `drag N` (the drag force right now), `drag/wt` (drag ÷ weight: how big the air is compared with gravity), `lost m` (no-air range minus real range, and as a %), `dt s` (the time slice used), and `sim−eq m` (the distance between the ball and its ×). |

Keys: **space** = Play / Pause, **right arrow** = Step. Keys are ignored while you're typing in a box.

Every pause (space, Step, jump, or auto-pause) leaves a grey ghost circle with its time.

## Any fluid you like

Type any density. Thin air uses the normal time slice (0.001 s). Thick fluids
automatically get a smaller slice, so the flight stays correct; the `dt s` row
shows it shrink. A fluid so thick that the flight would need millions of slices
is refused with a message in the status line, and the old flight stays.

There is **no buoyancy** (the fluid pushing the ball up). So in water
(ρ = 1000) the ball still sinks, even a ball that would really float.

Even with no air, `sim−eq` isn't exactly 0: time slices make a tiny error that
grows to about a centimetre by the time the ball lands. With air on, `sim−eq`
is mostly the effect of the air.

## Starting values

The settings at the top of `ball_with_air.py` are only what the boxes show when
the window opens. You can change everything on screen.

## Where the physics is

- `src/flow_project/projectile.py`: the time-slice loop (`step` and `simulate`). In `step`, gravity and drag are two forces in the same slice: `ax = −drag·speed·vx` and `ay = −g − drag·speed·vy`, where `drag = ½·ρ·C_d·A / m`. The `Air` class (drag number, terminal speed, d ↔ A), `drag_force` and `choose_dt` (the time slice for thick fluids) are there too. All lines marked `# PHYSICS:`.
- `src/flow_project/launch.py`: splitting v₀ and θ into vₓ and v_y and back, lines marked `# PHYSICS:`.

The rest is playback (`player.py`), drawing (`animate.py`), the fold-out sections (`sections.py`) and the window (`launch_window.py`).

Design: `docs/superpowers/specs/2026-11-19-air-resistance-design.md` (builds on `2026-11-16-two-path-launch-window-design.md`)

Earlier drafts of this simulation are in `simulations/prototypes/`.

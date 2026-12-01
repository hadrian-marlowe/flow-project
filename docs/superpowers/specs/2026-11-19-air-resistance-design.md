# Ball with air: air resistance and fold-out sections — design

Date: 2026-11-19
Status: approved by the student in chat (2026-11-19).
Builds on: `2026-11-16-two-path-launch-window-design.md` (the two-path launch window).
Mockup: `simulations/prototypes/mockups/mockup_v3_air.html` (student picked Option 1,
fold-out sections, on 2026-11-19).

## Why

Project 2 of the series (no air → air resistance → fluid flow). The student wants to see
**how much air resistance changes a ball's path**, and **how settings like air density
change the drag**. They learn by comparing, so each of the two paths gets its own air
settings: fly A with no air and B with air, or B in thicker air than A, and watch the
paths split apart.

They also want the window to be **clearer**: the side panel is getting crowded, so it
becomes a stack of sections that open and close, and only the ones in use need to be open.

## Goals

1. **Drag force in the engine.** Each time slice adds the drag force to gravity:

       F_drag = ½ · ρ · C_d · A · v²      pointing straight against the velocity
       a = −g ĵ − (F_drag / m) · (v⃗ / |v|)

   ρ = fluid density (kg/m³), C_d = drag coefficient (no units), A = cross-sectional
   area (m²), m = ball mass (kg). With air off the drag is exactly zero and the flight is
   identical to today's.
2. **Per-path air settings, on screen.** An **Air resistance** section with a Path A
   column and a Path B column. Rows: `air on` checkbox, ρ, d, A, C_d, m. Starting values
   are a baseball in sea-level air: ρ 1.2, d 7.4 cm, A 0.0043, C_d 0.47, m 0.145.
   Starting state: A air off, B air on (so the first Play already shows the difference).
   **The student designs each ball** by typing its size, mass and C_d; there are no ball
   presets (student declined them 2026-11-19: "I'll just be able to plug in the features
   of any ball I want").
   **Diameter and area are linked** (student asked 2026-11-19), the same way v0/θ and
   vx/vy are: typing d and pressing Enter rewrites A = π·(d/2)², and typing A rewrites
   d = 2·√(A/π). The diameter box is in **centimetres** (a baseball is 7.4 cm, easier to
   picture than 0.0043 m²); the conversion to metres is one `# PHYSICS:` line. (Unit
   choice is my call.)
3. **Any environment, typed in. No density presets.** The student types whatever density
   they want for each path (student declined presets 2026-11-19: "I should be able to
   simulate any environment so those presets are useless"). Every positive density must
   produce a correct flight, from near-vacuum to far thicker than air.
4. **Fold-out sections.** The right-hand side becomes five sections, each with a clickable
   header (`▸` closed / `▾` open). Several can be open at once; open sections stack top
   to bottom and the ones below slide up or down when one opens or closes.
   - **Launch**: x0, y0, v0, θ, vx, vy for A and B, `show path B` (same as today).
   - **Air resistance**: goal 2.
   - **Gravity**: g box and Earth / Moon / Mars / Jupiter buttons.
   - **View**: x / y axis min–max, Auto-fit, show arrows / numbers / ×.
   - **Readout**: the table (goal 6).
   Open at start: Launch, Air resistance, Readout. Closed at start: Gravity, View.
5. **A no-air "ghost" × for each path.** Path A and Path B each have their own ×, in the
   path's colour, showing where the no-air equation puts that ball at the current time.
   (Student chose this "option A" on 2026-11-19.)
   - The × flies the whole no-air parabola on its own clock. When it reaches the ground
     it stops on its no-air landing spot and stays there. It never goes below y = 0.
   - The real ball also stops on its own landing spot. At the end the student sees both
     landing spots, and the gap between them is the range lost to air.
   - **Playback runs until every visible ball *and* every visible × has landed.** The time
     slider, Step and jump-to-t cover that whole span.
   - With air off the × sits on the ball the whole way, as today.
   - `sim−eq` is the distance between the ball and its × at the current time, both frozen
     once landed. At the end it is the distance between the two landing spots.
   - The `equation ×` checkbox in View shows or hides both ×s.
6. **Readout gains four rows** for each path: `drag N` (drag force right now),
   `drag/wt` (drag ÷ weight m·g, so "how big is the air compared with gravity"), and
   `lost m` (no-air range minus actual range, with the percentage). All show `—` for a
   path with air off, except `lost` which shows `0.0`. A fourth row, `dt s`, shows the
   time slice each path's flight used (see "Time-slice stability").
7. **The equation banner** keeps the no-air r(t) line (that is what the × is) and, when
   the selected path has air on, adds a second line with that path's numbers plugged in:

       F_drag = ½ · 1.2 · 0.47 · 0.0043 · v² = 0.00121 · v²  N

   Clicking ρ, C_d or A in that line jumps to its box, like the numbers in the first line.
8. **Renaming and keeping the old version.**
   - Today's `simulations/final/ball_no_air/` is copied, frozen, to
     `simulations/prototypes/ball_no_air_v2/` (its own copies of `projectile.py`,
     `launch.py`, `player.py`, `animate.py`, `launch_window.py`, imports pointing at the
     prototype folder; main file renamed `ball_no_air_v2.py`). Row added to the
     prototypes README. `make run SIM=prototypes/ball_no_air_v2` opens today's window.
   - The final folder is renamed `simulations/final/ball_with_air/` (`ball_with_air.py`)
     and gets the new features. `make run` and `main.py`'s default point at it.
   - This all merges to `main` as one squash commit only after the teacher approves.
9. `make test` passes without opening a window; `make run` opens the new window.

## Non-goals

- **No buoyancy** and **no liquids** (water, honey). The student chose drag only for now
  (2026-11-19). Typing a liquid's density (e.g. 1000 for water) is allowed and simulates
  drag in that fluid, but without buoyancy, so a ball that would really float still sinks.
- No wind, spin (Magnus), bounce, or drag that changes with speed (C_d is constant).
- No ball presets (Ping-pong, Baseball…): offered and declined. Mass is not worked out from
  size; the student types both.
- No more than two paths. No saving images.

## Anti-goals

- **Physics hidden in UI code.** Drag lives in `projectile.py`, marked `# PHYSICS:`, next
  to gravity in the same `step()`. The window only passes numbers in.
- **A broken no-air case.** With air off (or ρ = 0), every existing no-air test must still
  pass unchanged, and `sim−eq` stays at 0.000.
- **Nonsense from bad numbers.** A box with text that isn't a number, ρ < 0, A < 0,
  C_d < 0, m ≤ 0 shows a plain message in the status line and keeps the last good values.
  Thick fluids are never drawn wrong because the time slice was too coarse (see below).
- **A cluttered screen.** Nothing overlaps at the default window size, whatever mix of
  sections is open.

## Constraints

- Python 3.9, numpy, matplotlib, pytest. No new packages. No tkinter (aborts on this Mac;
  see the previous design). Window is matplotlib widgets on `macosx`, tested on `Agg`.
- **Fold-outs in matplotlib.** The previous design said "no fold-away sections" because
  matplotlib has no such widget. They are built by hand: each section owns its widgets'
  Axes and its `Text` labels; closing sets them invisible (and inactive, so hidden boxes
  can't be clicked or typed in); opening or closing re-positions every section below with
  `Axes.set_position` / `Text.set_position`.
- **Fitting.** If opening a section would push content off the bottom of the window, the
  section that has been open longest (other than the one just clicked) closes, and the
  status line says which. (Builder's call; flag if you disagree.)
- **Time-slice stability.** The engine keeps semi-implicit Euler with the *plain* drag
  formula, so the code matches the equation the student reads. That method goes wrong if
  drag changes the velocity by a big fraction in one slice. During a flight the speed
  never exceeds the larger of the launch speed and the terminal speed
  v_t = √(m·g / (½ρC_dA)). So for each flight the window picks its time slice as the
  smaller of DT and 0.05 / ((½ρC_dA / m) · max(v0, v_t)), so drag never changes the
  velocity by more than 5% in one slice. Thin air uses DT unchanged; thick fluids
  automatically get finer slices. The readout shows the slice used (`dt s` row), so the
  student can see it shrink. If even that would need more than the engine's `max_steps`,
  the status line says so in plain English. (Builder's call, replacing the earlier
  "refuse thick air" rule because the student wants any environment to work.)
- **Flight size.** With drag, a ball dropped from high up falls slower than without, so
  the no-air flight-time estimate is not an upper bound any more. The engine's own
  `max_steps` limit stays the safety net; the window shows its error message as it does
  today.
- Layout rules from `CLAUDE.md`: engine in `src/flow_project/`, runnable file in
  `simulations/final/ball_with_air/ball_with_air.py` with every starting value at the top,
  commented; tests in `tests/` mirroring module names. Beginner-friendly code.
- Work on branch `feature/air-resistance`. Small commits. Code review before merge.

## Approaches considered

1. **Add drag to the existing engine and window (chosen).** `step()` gains drag; the window
   gains the air section, readout rows and fold-outs. One engine, the lesson is "a second
   force in the same loop".
2. **A separate drag-only engine.** Rejected: duplicates the time-slice loop and hides the
   point that drag just adds to gravity.
3. **A different window toolkit for real fold-outs.** Rejected: tkinter can't open a window
   on this Mac; matplotlib is what works.

Where it lives: first proposed changing `final/ball_no_air` in place, then a new prototype.
The student chose: put air into the final simulation, and move the original into
`prototypes/` as a frozen copy (2026-11-19). This is a deliberate, one-off exception to the
CLAUDE.md rule that new simulations start in `prototypes/`: the student was shown both
options and the rule, and picked this. The other half of the rule still holds: nothing
reaches `main` until the teacher approves.

## How it works (decided)

### Pieces and files

| File | Change | Tested how |
|---|---|---|
| `src/flow_project/projectile.py` | `step()` and `simulate()` gain a `drag` argument: the number k/m = ½ρC_dA / m (per metre), default 0 = no air. A small `Air` dataclass (ρ, A, C_d, m, on) with `drag_per_mass()` and `terminal_speed(g)` lives here too, all marked `# PHYSICS:`. `Flight` gains `drag_per_mass` so the readout can work out the drag force. | exact unit tests |
| `src/flow_project/launch.py` | `validate_air(air)` and `validate_drag_step(launch, air, g, dt)` return plain-English messages or None. | exact unit tests |
| `src/flow_project/player.py` | `Playback.end_time` becomes the latest landing among visible balls and their no-air ghosts (the no-air flight time comes from `exact_flight_time`). | exact unit tests |
| `src/flow_project/animate.py` | `format_readout_table` gains the three rows. `FlightPlot` draws one × per visible path in that path's colour, clamped to its no-air landing spot once that flight time has passed. | Agg tests |
| `src/flow_project/sections.py` (new) | `Section` and `SectionStack`: a header you click, a list of Axes/Text it owns, open/close, and re-layout of the stack. No physics. | Agg tests |
| `src/flow_project/launch_window.py` | Side panel rebuilt from `SectionStack`; new Air section; banner second line; launch reads air boxes and passes `drag` into `simulate`. | Agg tests |
| `simulations/final/ball_with_air/ball_with_air.py` | renamed from `ball_no_air`; new settings `AIR_A`, `AIR_B` (dicts of ρ, A, C_d, m, on), `SECTIONS_OPEN`. | existing style |
| `simulations/prototypes/ball_no_air_v2/` | frozen copy of today's version. | one load test in `test_main.py`, like v1 |
| `src/flow_project/main.py`, `Makefile` | default simulation becomes `ball_with_air`. | `test_main.py` |

### The physics, line by line (what the student will read)

    speed   = √(vx² + vy²)
    ax      = −drag · speed · vx          # drag = ½ρC_dA / m; pushes against motion
    ay      = −g − drag · speed · vy
    vx_new  = vx + ax · dt
    vy_new  = vy + ay · dt
    x_new   = x + vx_new · dt
    y_new   = y + vy_new · dt

(drag · speed · vx is (F_drag/m) · (vx/speed), written without dividing by speed so a ball
momentarily at rest doesn't divide by zero.)

### Builder's calls (mine; flag if you disagree)

- When a path's `air on` is unticked, its air boxes stay visible but greyed, so numbers
  aren't lost (same as Path B's launch boxes today).
- Air-box changes, like launch-box changes, take effect on the next Launch, never mid-flight.
- The banner's drag line uses 3 significant figures for the combined constant.
- `lost m` uses the exact no-air range for the same launch and gravity.

### Tests (must pass before done)

- **Drag off = old physics:** `simulate(..., drag=0)` matches every existing exact-formula
  test; all old projectile tests run unchanged.
- **Straight drop reaches terminal speed:** dropped from high enough, vy approaches
  −v_t = −√(g / drag) within 0.5%, and matches v(t) = v_t · tanh(g·t / v_t) along the way.
- **Drag only slows things:** with drag > 0, range and max height are smaller than no-air,
  vx is smaller at every matching time, and speed is smaller while both balls are still
  rising; more density → shorter range. (Not "speed smaller at every time": a ball thrown
  straight up with air tops out sooner and is already falling when the no-air ball is at
  rest. Builder-check finding, my call.)
- **Direction:** a horizontal throw with g tiny still loses vx; drag force on the readout
  is ½ρC_dA·v² at the current speed.
- **Diameter ↔ area:** d 7.4 cm gives A ≈ 0.0043 m²; A → d → A round-trips within 1e-9;
  in the window, submitting d rewrites the A box and back.
- **Validation:** non-numbers, negative ρ/d/A/C_d, and m ≤ 0 give
  the expected messages.
- **Any environment:** thin air keeps dt = DT; a baseball in ρ = 1000 gets a smaller slice
  automatically, launches without error, and its terminal speed matches √(g / drag) within
  1%; halving the chosen slice changes the range by under 1% (the answer has settled).
- **Sections:** closing a section hides and deactivates its widgets and moves the ones below
  up by its height; reopening restores positions; the overflow rule closes the oldest.
- **Ghost ×:** with air on, after the no-air flight time the × sits exactly on the no-air
  landing spot (y = 0) and never below it; a dropped ball on Venus (lands after its ghost)
  still ends with its × on the ground; playback end time = latest landing of balls and
  ghosts; at the end `sim−eq` equals the distance between the two landing spots; with air
  off `sim−eq` stays 0.000 throughout; each × uses its path's colour.
- **Window:** builds with the starting sections open; ticking B's air and Launch gives B a
  shorter range than A; banner shows
  the drag line only when the selected path has air on; clicking ρ in the banner begins
  typing in that path's ρ box; invalid mass shows the status message.
- **Files:** `ball_with_air.main(show=False)` returns the window; `load_simulation` default
  is `ball_with_air`; `prototypes/ball_no_air_v2` loads.

## Left to the builder

- Exact figure-coordinate rectangles, fonts and header styling, keeping nothing
  overlapping at about 1300 × 820 px.
- Whether `Air` lives in `projectile.py` or `launch.py` (as long as the physics formulas
  are in `projectile.py`).
- Wording of status messages, as long as they are plain English and say what to change.

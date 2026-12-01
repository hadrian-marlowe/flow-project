# Ball with Air Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add per-path air resistance (drag) to the two-path launch window, rebuild its side panel as fold-out sections, add a no-air "ghost ×" per path, rename the finished sim to `ball_with_air`, and keep today's version as a frozen prototype.

**Architecture:** Drag is a second force inside the existing `step()` time-slice loop in `projectile.py` (with drag = 0 it is today's physics, bit for bit). An `Air` settings object (ρ, area, C_d, mass, on) lives next to it and supplies the single number the loop needs, `drag = ½ρC_dA / m`. The window gains a hand-built `SectionStack` (new `sections.py`) for fold-outs, an Air section with linked diameter/area boxes, ghost-× drawing, and new readout rows. The physics stays in `projectile.py`; everything else only passes numbers.

**Tech Stack:** Python 3.9, numpy, matplotlib 3.9 widgets (`macosx` backend to run, `Agg` in tests), pytest.

**Spec:** `docs/superpowers/specs/2026-11-19-air-resistance-design.md` (read it before any task).

## Global Constraints

- Python 3.9 compatible. No new packages. No tkinter.
- Physics only in `src/flow_project/projectile.py`; every physics line ends with a `# PHYSICS:` comment explaining it in plain words.
- Beginner-friendly code: plain names, short functions, comments for a high-school reader.
- Settings the student might change live at the top of each file, commented.
- Tests in `tests/test_<module>.py`; every new function gets tests in the same commit. `make test` must pass at the end of every task.
- Work on branch `feature/air-resistance` in this one folder. Never use git worktrees. Never commit to `main`.
- Starting values (spec goal 2): ρ 1.2 kg/m³, d 7.4 cm, A = π·(0.037)² ≈ 0.0043 m², C_d 0.47, m 0.145 kg. Path A air off, Path B air on.
- No presets for air density or ball. Gravity presets stay as they are.
- Time slice per flight: `min(DT, 0.05 / (drag · max(v0, v_t)))`, v_t = √(g / drag); drag = 0 → DT.
- Sections, in order: Launch, Air resistance, Gravity, View, Readout. Open at start: Launch, Air resistance, Readout.
- Diameter box is in centimetres; area box in m².
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Air on with ρ = 0 (or C_d = 0, or A = 0):** drag is 0, so v_t is infinite. Expect the no-air flight and dt = DT, no division by zero. Test in Task 3.
2. **A drop with air (v0 = 0, y0 > 0):** speed starts at 0. Expect no division by zero; the time slice uses v_t. Test in Task 3.
3. **Hidden Path B with air on:** its ghost must not stretch the playback end time or the slider. Test in Task 5.
4. **Clicking ρ / C_d / A in the banner while the Air section is closed:** expect the section to open and the box to start typing. Hidden boxes must never capture keys. Test in Task 9.
5. **A fluid so thick the flight needs too many slices** (e.g. ρ = 1e6 with a drop from 10 m): expect a plain status message, the old flight kept, and no crash or freeze. Test in Task 8.

---

### Task 1: Freeze today's version as `prototypes/ball_no_air_v2`

**Files:**
- Create: `simulations/prototypes/ball_no_air_v2/{__init__.py, ball_no_air_v2.py, projectile.py, launch.py, player.py, animate.py, launch_window.py}`
- Modify: `simulations/prototypes/README.md`, `tests/test_main.py`

**Interfaces:**
- Produces: `simulations.prototypes.ball_no_air_v2.ball_no_air_v2.main(show: bool = True)`, loadable via `load_simulation("prototypes/ball_no_air_v2")`.

- [ ] **Step 1: Write the failing test** in `tests/test_main.py`:

```python
def test_frozen_no_air_v2_loads():
    module = load_simulation("prototypes/ball_no_air_v2")
    assert module.__name__ == "simulations.prototypes.ball_no_air_v2.ball_no_air_v2"
    w = module.main(show=False)
    assert w.launches[0].v0 == pytest.approx(20.0)
    import matplotlib.pyplot as plt
    plt.close(w.fig)
```

- [ ] **Step 2: Run it.** `.venv/bin/pytest tests/test_main.py -v`. Expected: FAIL with ModuleNotFoundError.
- [ ] **Step 3: Copy the files.** Copy the five `src/flow_project/` modules and `simulations/final/ball_no_air/ball_no_air.py` (renamed `ball_no_air_v2.py`) into the new folder unchanged. Then rewrite every `from src.flow_project.X` import to `from simulations.prototypes.ball_no_air_v2.X`. Add an empty `__init__.py`. Add a docstring line to `ball_no_air_v2.py`: "Frozen copy of the approved no-air window (2026-11-17). Run: make run SIM=prototypes/ball_no_air_v2".
- [ ] **Step 4: Check nothing still points at the shared engine.** `grep -rn "src.flow_project" simulations/prototypes/ball_no_air_v2`. Expected: no output.
- [ ] **Step 5: Add a README row** to `simulations/prototypes/README.md`: `ball_no_air_v2/` | 2026-11-17 | The approved two-path no-air window (checkpoint 1). | Air resistance and fold-out sections were added; the student kept this as the no-air version.
- [ ] **Step 6: Run `make test`.** Expected: all pass.
- [ ] **Step 7: Commit:** "Freeze the approved no-air window as prototypes/ball_no_air_v2".

### Task 2: Rename the final simulation to `ball_with_air`

**Files:**
- Move: `simulations/final/ball_no_air/` → `simulations/final/ball_with_air/` (`ball_with_air.py`), with `git mv`
- Move: `tests/test_ball_no_air.py` → `tests/test_ball_with_air.py`
- Modify: `src/flow_project/main.py` (`DEFAULT_SIMULATION = "ball_with_air"`, docstrings), `Makefile` (`SIM ?= ball_with_air`), `tests/test_main.py`, the moved README (title "Ball with air", run line), `CLAUDE.md` is **not** touched.

**Interfaces:**
- Produces: `simulations.final.ball_with_air.ball_with_air` with the same `build_window()` / `main(show)` as before.

- [ ] **Step 1: Update the tests first.** In `test_main.py`, the two tests that name `ball_no_air` now use `ball_with_air` and expect `"simulations.final.ball_with_air.ball_with_air"`. Add `test_default_simulation_is_ball_with_air` (asserts `main.DEFAULT_SIMULATION == "ball_with_air"`). In the moved test file, import `simulations.final.ball_with_air.ball_with_air as sim`.
- [ ] **Step 2: Run them.** Expected: FAIL (module not found).
- [ ] **Step 3: Do the moves and edits listed above.** Also pass `title="Ball with air"` from `build_window()`.
- [ ] **Step 4: Run `make test`.** Expected: all pass. Then `grep -rn "final.ball_no_air\|SIM ?= ball_no_air" --include=*.py --include=Makefile .` should show nothing outside `docs/` and `.venv`.
- [ ] **Step 5: Commit:** "Rename the finished simulation to ball_with_air".

### Task 3: Drag in the physics engine

**Files:**
- Modify: `src/flow_project/projectile.py`
- Test: `tests/test_projectile.py`

**Interfaces:**
- Produces:
  - `step(x, y, vx, vy, dt, g, drag=0.0) -> Tuple[float, float, float, float]`. The update order is the seven lines in the spec's "The physics, line by line".
  - `simulate(speed, angle_deg, g=9.8, start_height=0.0, dt=0.001, start_x=0.0, max_steps=5_000_000, drag=0.0) -> Flight`
  - `Flight` gains two defaulted fields: `drag: float = 0.0` and `dt: float = 0.0`. `simulate` fills both.
  - `@dataclass class Air: on: bool = False; rho: float = 1.2; area: float = AREA_BASEBALL; cd: float = 0.47; mass: float = 0.145`
    - `drag_per_mass() -> float`: ½·ρ·C_d·A/m, or 0.0 when `on` is False
    - `diameter_cm` (property) and `set_diameter_cm(d: float) -> None`
    - `terminal_speed(g: float) -> float`: √(g/drag), `math.inf` when drag is 0
  - `area_from_diameter_cm(d_cm: float) -> float` = π·(d_cm/100/2)²; `diameter_cm_from_area(area: float) -> float` = 2·√(area/π)·100
  - `drag_force(air: Air, speed: float) -> float` = ½·ρ·C_d·A·speed², or 0 when off
  - `choose_dt(dt: float, drag: float, v0: float, g: float) -> float`, per the Global Constraints formula
  - `AREA_BASEBALL = area_from_diameter_cm(7.4)` as a module constant

- [ ] **Step 1: Write the failing tests** in `tests/test_projectile.py`:

```python
def test_drag_zero_is_old_physics():
    a = simulate(20.0, 45.0)
    b = simulate(20.0, 45.0, drag=0.0)
    assert np.array_equal(a.x, b.x) and np.array_equal(a.y, b.y)

def test_drop_reaches_terminal_speed_and_follows_tanh():
    k, g = 0.05, 9.8
    vt = math.sqrt(g / k)
    f = simulate(0.0, 0.0, g=g, start_height=2000.0, dt=0.001, drag=k)
    for t in (0.5, 1.0, 2.0):
        i = f.index_at_time(t)
        assert f.vy[i] == pytest.approx(-vt * math.tanh(g * f.t[i] / vt), rel=5e-3)
    assert f.vy[-1] == pytest.approx(-vt, rel=5e-3)

def test_drag_only_slows_things():
    no = simulate(20.0, 45.0)
    air = simulate(20.0, 45.0, drag=0.02)
    thick = simulate(20.0, 45.0, drag=0.08)
    assert air.range < no.range and air.max_height < no.max_height
    assert thick.range < air.range
    n = min(len(no.t), len(air.t))
    assert np.all(air.vx[1:n] < no.vx[1:n])
    rising = (air.vy[:n] > 0) & (no.vy[:n] > 0)
    assert np.all(air.speed[:n][rising][1:] < no.speed[:n][rising][1:])

def test_horizontal_throw_loses_vx_even_with_tiny_gravity():
    f = simulate(10.0, 0.0, g=1e-6, start_height=1.0, drag=0.1)
    assert f.vx[1000] < 10.0

def test_air_numbers():
    air = Air(on=True)
    assert air.area == pytest.approx(0.0043008, rel=1e-4)
    assert air.diameter_cm == pytest.approx(7.4)
    assert air.drag_per_mass() == pytest.approx(0.5 * 1.2 * 0.47 * air.area / 0.145)
    assert Air(on=False).drag_per_mass() == 0.0
    assert drag_force(air, 10.0) == pytest.approx(0.5 * 1.2 * 0.47 * air.area * 100)
    assert diameter_cm_from_area(area_from_diameter_cm(3.3)) == pytest.approx(3.3, abs=1e-9)
    assert Air(on=True, rho=0.0).terminal_speed(9.8) == math.inf

def test_choose_dt():
    assert choose_dt(0.001, 0.0, 20.0, 9.8) == 0.001          # no air
    assert choose_dt(0.001, Air(on=True).drag_per_mass(), 20.0, 9.8) == 0.001  # baseball, sea-level air
    k = Air(on=True, rho=1000.0).drag_per_mass()
    assert choose_dt(0.001, k, 20.0, 9.8) == pytest.approx(0.05 / (k * 20.0))
    assert choose_dt(0.001, k, 0.0, 9.8) == pytest.approx(min(0.001, 0.05 / (k * math.sqrt(9.8 / k))))

def test_any_environment_settles():
    k = Air(on=True, rho=1000.0).drag_per_mass()
    dt = choose_dt(0.001, k, 20.0, 9.8)
    a = simulate(20.0, 45.0, start_height=3.0, dt=dt, drag=k)
    b = simulate(20.0, 45.0, start_height=3.0, dt=dt / 2, drag=k)
    assert a.range == pytest.approx(b.range, rel=0.01)
    assert a.vy[-1] == pytest.approx(-math.sqrt(9.8 / k), rel=0.01)

def test_drop_with_air_from_rest_has_no_division_by_zero():
    f = simulate(0.0, 0.0, start_height=5.0, drag=0.5)
    assert np.all(np.isfinite(f.vy)) and f.flight_time > simulate(0.0, 0.0, start_height=5.0).flight_time
```

- [ ] **Step 2: Run them.** `.venv/bin/pytest tests/test_projectile.py -v`. Expected: the new tests FAIL (ImportError or TypeError); the old ones PASS.
- [ ] **Step 3: Implement** the interfaces above. `step` writes drag as `drag * speed * vx` (no division by speed). Every physics line carries a `# PHYSICS:` comment. Update the module docstring: "with drag = 0 this is the no-air ball from project 1". `simulate` also validates `drag >= 0` and that it's finite.
- [ ] **Step 4: Run `make test`.** Expected: all pass, with every old projectile test unchanged.
- [ ] **Step 5: Commit:** "Add air drag to the time-slice engine".

### Task 4: Air validation

**Files:** Modify `src/flow_project/launch.py`. Test `tests/test_launch.py`.

**Interfaces:**
- Consumes: `Air` (Task 3).
- Produces: `validate_air(air: Air) -> Optional[str]`. It checks the numbers even when `on` is False, so bad numbers are caught when typed.

- [ ] **Step 1: Write the failing tests:** `validate_air(Air())` is None. `rho=-1` gives a message containing "density". `area=-0.01` gives "area". `cd=-0.1` gives "drag coefficient". `mass=0` and `mass=-1` give "mass". `rho=1e6` is None (any environment is allowed).
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement** with plain-English messages that say what to change, e.g. "mass must be bigger than 0 kg".
- [ ] **Step 4: Run `make test`.** Expected: pass.
- [ ] **Step 5: Commit:** "Check air settings for impossible numbers".

### Task 5: Playback runs until every ghost has landed too

**Files:** Modify `src/flow_project/player.py`. Test `tests/test_player.py`.

**Interfaces:**
- Produces: `Playback.__init__(..., ghost_times: Optional[List[float]] = None)` and `set_flights(flights, visible=None, ghost_times=None)`. `ghost_times[i]` is the no-air flight time of path i; it defaults to each flight's own `flight_time`. `end_time` = the max over **visible** paths of `max(flight_time, ghost_time)`. New `ghost_time(i) -> float`.

- [ ] **Step 1: Write the failing tests:**
  - `test_end_time_waits_for_the_ghost`: one flight with `flight_time` 2.0, `ghost_times=[2.9]` gives `end_time == 2.9`. After `advance(5)` the clock reads 2.9 and `state(0).landed` is True.
  - `test_ball_landing_after_its_ghost_sets_the_end`: flight time 4.0 with ghost 3.0 gives end time 4.0.
  - `test_hidden_path_ghost_does_not_stretch_end`: two flights (2.0, 2.0) with ghosts (2.0, 9.0) and `visible=[True, False]` give `end_time == 2.0`.
  - `test_no_ghost_times_means_old_behaviour`: end time = the max flight time.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Don't change how markers or `state()` work.
- [ ] **Step 4: Run `make test`.** Expected: pass.
- [ ] **Step 5: Commit:** "Playback runs until the no-air ghosts land".

### Task 6: Ghost × per path and the new readout rows

**Files:** Modify `src/flow_project/animate.py`. Test `tests/test_animate.py`.

**Interfaces:**
- Consumes: `Playback.ghost_time(i)` (Task 5), `Air`, `drag_force` (Task 3), `exact_flight_time` (existing).
- Produces:
  - `FlightPlot.exact_point(i)`: the no-air `exact_position` at `min(playback.t, playback.ghost_time(i))`, so it stops on the ground. Each cross is drawn in `PATH_COLORS[i]` (remove `CROSS_COLOR`).
  - `FlightPlot.gap(i)`: distance between `state(i)` and `exact_point(i)` (both frozen once landed).
  - `class AirReadout(NamedTuple): drag_n: Optional[float]; drag_per_weight: Optional[float]; lost_m: float; lost_pct: float; dt: float`
  - `air_readout(state: PathState, flight: Flight, air: Air, g: float, no_air_range: float) -> AirReadout`. `drag_n` and `drag_per_weight` are None when air is off. `lost_m = no_air_range − flight.range`. `lost_pct` = 100·lost/|no_air_range| (0 when no_air_range is 0). `dt = flight.dt`.
  - `format_readout_table(states, flights, gaps, extras: Optional[List[Optional[AirReadout]]] = None) -> str`. When `extras` is given, it adds rows `drag N` (3 decimals), `drag/wt` (2), `lost m` (shown as `7.3 18%`), and `dt s` (shown in `{:.0e}`-style short form, e.g. `1e-03`), after `flight s` and before `sim−eq m`. Keep the column width so `—` lines up.

- [ ] **Step 1: Write the failing tests:**
  - `test_ghost_cross_lands_and_stays_on_ground`: drag 0.05 with ghost times set from `exact_flight_time`. At t = end_time, `exact_point(i)` y is 0 (abs 1e-9) and x is `x0 + no-air range` (rel 1e-6). `gap(i)` equals |no-air landing x − air landing x| (rel 1e-6).
  - `test_ghost_never_below_ground_for_slow_drop`: a drop from 20 m with drag 0.5 (the ball lands after its ghost). At the end, the cross y is 0.
  - `test_air_off_gap_stays_zero`: at five times across the flight, `gap` < 1e-3.
  - `test_cross_uses_path_colour`: `crosses[1].get_color() == PATH_COLORS[1]`.
  - `test_air_readout_values`: baseball with air on at speed 20 gives `drag_n == pytest.approx(0.5*1.2*0.47*A*400)` and `drag_per_weight == drag_n/(0.145*9.8)`. Air off gives `drag_n is None` and `lost_m == 0`.
  - `test_readout_table_has_new_rows_in_order`: row names in the order `… flight s, drag N, drag/wt, lost m, dt s, sim−eq m`; an off path shows `—` for drag.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run `make test`.** Expected: pass. Fix any old animate tests that hard-coded `CROSS_COLOR`, and nothing else.
- [ ] **Step 5: Commit:** "Ghost no-air cross per path; drag rows in the readout".

### Task 7: Fold-out sections (`sections.py`) and the side panel rebuilt with them

**Files:**
- Create: `src/flow_project/sections.py`; test `tests/test_sections.py`
- Modify: `src/flow_project/launch_window.py` (`_build_side_panel`, layout constants, `_all_boxes`); `tests/test_launch_window.py`

**Interfaces:**
- Produces in `sections.py`:
  - `class Section`: `__init__(self, fig, name: str, title: str, height: float)`. `height` is the body height in figure fractions.
    - `add(self, item, dx: float, dy: float) -> item`: registers a matplotlib `Axes` or `Text` at an offset from the section's top-left. An Axes keeps its width and height.
    - `add_widget(self, widget) -> widget`: registers a widget so it is deactivated while the section is closed. A `TextBox` also gets `stop_typing()`.
    - `is_open: bool`; `header` (a pickable `Text` reading `▾ Title` or `▸ Title`).
  - `class SectionStack`: `__init__(self, fig, x: float, top: float, bottom: float, gap: float = 0.008, header_h: float = 0.03)`
    - `add(self, section: Section, open: bool) -> Section`
    - `toggle(self, name: str) -> Optional[str]`, `open(self, name)`, `close(self, name)`. `toggle` and `open` return the name of any section closed to make room, else None.
    - `layout(self)`: places headers and members top to bottom, hides members of closed sections, and moves everything below.
    - `section_for_header(self, artist) -> Optional[Section]`, used by the window's `on_pick`.
  - Overflow rule: if opening a section would put anything below `bottom`, close the open section that was opened longest ago (not the one being opened), repeating until it fits.
- Produces in `launch_window.py`: `self.sections: SectionStack` with the five sections, named `launch`, `air` (an empty body for now, filled in Task 8), `gravity`, `view` and `readout`. `on_pick` toggles a section when its header is clicked, then redraws. The overflow message goes into the status line: "closed Gravity to make room".

- [ ] **Step 1: Write the failing tests** in `tests/test_sections.py` (Agg backend, a bare figure, two or three sections with a TextBox each):
  - `test_closing_hides_and_moves_sections_below_up`: closing section 1 sets its box Axes invisible, and section 2's header y goes up by exactly section 1's body height.
  - `test_reopening_restores_positions`: positions after close and then open equal the original positions (abs 1e-12).
  - `test_hidden_box_cannot_type`: a typing box in a section that gets closed has `capturekeystrokes` False, and `begin_typing` via a simulated click on its Axes does nothing because the widget is inactive.
  - `test_overflow_closes_oldest_open`: with a stack too short for all three, opening the third closes the first-opened, and `toggle` returns its name.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement `sections.py`.**
- [ ] **Step 4: Rebuild `_build_side_panel`** with the stack. Same widgets and handlers as today, regrouped as the spec's goal 4 lists them: Launch, Gravity (g box plus preset buttons) and View (axes, Auto-fit, show checks) instead of "World & view", and Readout. The side panel runs from y 0.92 down to 0.01. Use row step 0.036 and box height 0.03 so Launch, Air (six rows plus checkbox) and Readout (14 lines) all fit while open together. Window tests to add:
  - `test_starting_sections` asserts the open set is `{"launch", "air", "readout"}` and that nothing was auto-closed.
  - `test_all_starting_widgets_inside_window` asserts every visible Axes bbox is inside [0, 1].
  - `test_clicking_a_header_toggles_it` uses a real `PickEvent` on `sections["gravity"].header`. Afterwards `g_box.ax.get_visible()` is True.
- [ ] **Step 5: Run `make test`.** Expected: all old window tests still pass (the handlers didn't change).
- [ ] **Step 6: Commit** in two commits: "Fold-out sections helper" and then "Side panel as fold-out sections".

### Task 8: Air section, linked diameter/area, and flights with drag

**Files:** Modify `src/flow_project/launch_window.py`, `simulations/final/ball_with_air/ball_with_air.py`. Test `tests/test_launch_window.py`, `tests/test_ball_with_air.py`.

**Interfaces:**
- Consumes: `Air`, `choose_dt`, `exact_flight_time` (Task 3), `validate_air` (Task 4), `Playback(ghost_times=…)` (Task 5), `air_readout` / `format_readout_table(extras=…)` (Task 6), `SectionStack` (Task 7).
- Produces:
  - `LaunchWindow.__init__(launches, airs: Optional[List[Air]] = None, …existing args…, sections_open: Optional[List[str]] = None, title="Ball with air")`. `airs` defaults to `[Air(on=False), Air(on=True)]`.
  - `self.airs: List[Air]`, `self.air_boxes: Dict[Tuple[int, str], TextBox]` with keys `"rho", "d", "area", "cd", "mass"`, and `self.air_checks: List[CheckButtons]`.
  - `on_air_submit(path: int, key: str, text: str) -> None`. Same rules as `on_box_submit`: empty restores, not-a-number gives a status message, `validate_air` failure gives a status message and restores. Submitting `d` rewrites `area` and the other way round. Every change marks Launch.
  - `set_air_on(path: int, on: bool) -> None`: greys or ungreys that column, keeps the numbers, and marks Launch.
  - `_build_flights(launches, g)` now uses each path's air: `drag = air.drag_per_mass()`, `dt = choose_dt(self.dt, drag, abs(v0), g)`, `max_steps=MAX_SAMPLES`. Ghost times come from `exact_flight_time` and are passed to `Playback`. `_refresh` passes `extras` built with `air_readout`.
  - `ball_with_air.py` settings at the top: `AIR_A = dict(on=False, rho=1.2, diameter_cm=7.4, cd=0.47, mass=0.145)`, the same for `AIR_B` with `on=True`, and `SECTIONS_OPEN = ["launch", "air", "readout"]`, each with a comment. `build_window()` turns them into `Air` objects using `area_from_diameter_cm`.

- [ ] **Step 1: Write the failing tests:**
  - `test_air_starts_off_for_a_on_for_b`: B's range is less than the no-air range for B's launch, and A's `gap` is under 1e-3.
  - `test_diameter_rewrites_area_and_back`: `on_air_submit(1, "d", "10")` makes the area box read `0.007854`. Then `on_air_submit(1, "area", "0.0043")` makes the d box read `7.4`. (The area box shows 4 significant figures and the d box shows 3. `_fmt` rounds to 3 decimals, which would turn 0.0043 into 0.004, so these two boxes use their own format.)
  - `test_denser_air_shortens_range`: setting B's ρ to 5 and pressing Play gives a range smaller than before.
  - `test_air_changes_wait_for_launch`: `on_air_submit(1, "rho", "5")` leaves the flight unchanged and the button reads "Launch".
  - `test_bad_mass_shows_status`: entering "0" gives a status message mentioning "mass", and `airs[1].mass` stays 0.145.
  - `test_thick_fluid_uses_smaller_slice`: ρ 1000 on B, then Play, gives no status message and `flights[1].dt < 0.001`.
  - `test_too_thick_drop_shows_message_and_keeps_old_flight`: y0 10 m, v0 0, ρ 1e6 on B, then Play. The status line reads like "too many time slices", the old flight object is unchanged, and nothing raises.
  - `test_air_off_greys_but_keeps_numbers`: `set_air_on(1, False)` leaves the ρ box text unchanged and its colour is `OFF_COLOR`.
  - `test_readout_shows_drag_rows`: the readout text contains `drag N` and `dt s`.
  - In `test_ball_with_air.py`: the settings sanity test covers `AIR_A`/`AIR_B` (mass > 0, ρ ≥ 0, d > 0, cd ≥ 0, `on` is bool) and `SECTIONS_OPEN` ⊆ the five names.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Layout of the Air section: a header row "Path A / Path B" in the path colours, then `air on` checkboxes, then rows ρ (kg/m³), d (cm), A (m²), C_d, m (kg), and a small grey note "d and A are linked". Add the air boxes to `_all_boxes()`. Catch `ValueError` from `simulate` and turn the engine's "flight too long" into: "Path B: that flight needs too many time slices: the fluid is very thick for this ball. Try less density, a heavier ball, or a lower start".
- [ ] **Step 4: Run `make test`.** Expected: pass.
- [ ] **Step 5: Commit:** "Air resistance section: per-path drag settings and linked diameter/area".

### Task 9: Drag line in the equation banner

**Files:** Modify `src/flow_project/launch_window.py`. Test `tests/test_launch_window.py`.

**Interfaces:**
- Consumes: `self.airs`, `self.air_boxes`, `self.sections` (Tasks 7–8).
- Produces: a second banner row of `Text` pieces at `BANNER_Y - 0.045`, laid out like the first: `F_drag = ½ ·` [ρ] `·` [C_d] `·` [A] `· v² =` [k, 3 significant figures] `· v²  N`. ρ, C_d and A are pickable with keys `"air:rho"`, `"air:cd"`, `"air:area"`. The k piece is not pickable. The row is visible only when the selected path's air is on. Move the "click a number…" hint and shrink `PLOT_RECT` top so nothing overlaps (plot top ≤ 0.875).

- [ ] **Step 1: Write the failing tests:**
  - `test_drag_line_only_when_air_on`: `select_path(0)` hides the line and `select_path(1)` shows it. The ρ piece reads `1.2` and the k piece reads `0.00121`.
  - `test_drag_line_updates_before_launch`: `on_air_submit(1, "rho", "2.4")` makes the ρ piece read `2.4`.
  - `test_click_rho_opens_air_section_and_types`: close `air`, then pick `equation_pieces["air:rho"]`. The `air` section is now open and `air_boxes[(1, "rho")].capturekeystrokes` is True. Any other box that was typing has stopped.
  - `test_banner_does_not_overlap_plot`: the bottom of the drag-line text's window extent is above the plot Axes' top.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Extend `_refresh_banner` and `on_pick` (the `air:` keys map to `air_boxes[(selected_path, key)]`; open the `air` section first if it's closed).
- [ ] **Step 4: Run `make test`.** Expected: pass.
- [ ] **Step 5: Commit:** "Show the drag force with your numbers in the equation banner".

### Task 10: Docs, a look at the real window, and wrap-up

**Files:** Modify `simulations/final/ball_with_air/README.md` and the module docstrings that still say "no air" in `launch_window.py` / `animate.py`.

- [ ] **Step 1: Update the README.** Add the Air section rows, the ghost × behaviour, the new readout rows, and "Where the physics is" (the drag lines in `projectile.py`). Note that no buoyancy means liquids sink.
- [ ] **Step 2: Run `make test`.** Expected: all pass. Record the count.
- [ ] **Step 3: Open the real window** with `make run`, using the `run_in_background` Bash option, and ask the student to look. Check that the sections fold, B's path falls short of its ×, and typing ρ 65 and pressing Launch shortens B.
- [ ] **Step 4: Commit:** "README and docstrings for ball_with_air".
- [ ] **Step 5:** Hand over to `superpowers:requesting-code-review` before any merge. The merge waits for the teacher's approval.

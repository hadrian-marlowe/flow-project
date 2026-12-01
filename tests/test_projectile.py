"""Tests for the projectile physics engine.

The big idea: the simulation steps forward in tiny time slices, and we check
it against the exact textbook formulas for a ball under gravity.
"""

import math

import numpy as np
import pytest

from src.flow_project.projectile import (
    Air,
    Flight,
    area_from_diameter_cm,
    choose_dt,
    diameter_cm_from_area,
    drag_force,
    exact_flight_time,
    exact_position,
    exact_velocity,
    simulate,
    step,
)


def test_step_changes_velocity_then_position():
    # one slice: vy drops by g*dt, then position moves with the NEW velocity
    x, y, vx, vy = step(0.0, 0.0, 3.0, 4.0, dt=0.1, g=10.0)
    assert vx == pytest.approx(3.0)
    assert vy == pytest.approx(3.0)
    assert x == pytest.approx(0.3)
    assert y == pytest.approx(0.3)


def test_exact_formulas_at_known_point():
    # 20 m/s at 45°: vx = vy = 14.142...; after 1 s with g=9.8
    x, y = exact_position(1.0, 20.0, 45.0, g=9.8)
    vx, vy = exact_velocity(1.0, 20.0, 45.0, g=9.8)
    assert x == pytest.approx(14.1421, abs=1e-3)
    assert y == pytest.approx(14.1421 - 4.9, abs=1e-3)
    assert vx == pytest.approx(14.1421, abs=1e-3)
    assert vy == pytest.approx(14.1421 - 9.8, abs=1e-3)


def test_exact_flight_time_flat_ground():
    # t = 2 v sin(a) / g
    assert exact_flight_time(20.0, 45.0, g=9.8) == pytest.approx(
        2 * 20 * math.sin(math.radians(45)) / 9.8
    )


def test_exact_flight_time_with_start_height():
    # dropped from 10 m with no speed: t = sqrt(2h/g)
    assert exact_flight_time(0.0, 0.0, g=9.8, start_height=10.0) == pytest.approx(
        math.sqrt(20 / 9.8)
    )


def test_simulate_matches_exact_formulas():
    flight = simulate(20.0, 45.0, g=9.8, start_height=0.0, dt=0.001)
    tol = 0.01 * flight.range
    for t_check in (0.5, 1.0, 1.5, 2.0):
        i = flight.index_at_time(t_check)
        ex, ey = exact_position(flight.t[i], 20.0, 45.0)
        evx, evy = exact_velocity(flight.t[i], 20.0, 45.0)
        assert flight.x[i] == pytest.approx(ex, abs=tol)
        assert flight.y[i] == pytest.approx(ey, abs=tol)
        assert flight.vx[i] == pytest.approx(evx, abs=1e-6)
        assert flight.vy[i] == pytest.approx(evy, abs=1e-6)


def test_vx_never_changes():
    flight = simulate(20.0, 30.0)
    assert np.allclose(flight.vx, flight.vx[0])


def test_range_and_max_height_match_formulas():
    flight = simulate(20.0, 45.0, g=9.8)
    exact_range = 20.0 ** 2 * math.sin(math.radians(90)) / 9.8
    exact_hmax = (20.0 * math.sin(math.radians(45))) ** 2 / (2 * 9.8)
    assert flight.range == pytest.approx(exact_range, rel=0.01)
    assert flight.max_height == pytest.approx(exact_hmax, rel=0.01)
    assert flight.flight_time == pytest.approx(exact_flight_time(20.0, 45.0), rel=0.01)


def test_simulate_stops_at_ground():
    flight = simulate(20.0, 45.0)
    assert flight.y[-1] == pytest.approx(0.0, abs=1e-9)
    assert (flight.y >= -1e-9).all()
    assert len(flight.t) == len(flight.x) == len(flight.y) == len(flight.vx) == len(flight.vy)


def test_simulate_from_height_lands_on_ground():
    flight = simulate(10.0, 0.0, start_height=5.0)
    assert flight.y[0] == pytest.approx(5.0)
    assert flight.y[-1] == pytest.approx(0.0, abs=1e-9)
    assert flight.flight_time == pytest.approx(
        exact_flight_time(10.0, 0.0, start_height=5.0), rel=0.01
    )


def test_higher_gravity_shorter_range():
    assert simulate(20.0, 45.0, g=20.0).range < simulate(20.0, 45.0, g=9.8).range


def test_45_degrees_goes_farthest_on_flat_ground():
    r45 = simulate(20.0, 45.0).range
    assert r45 > simulate(20.0, 30.0).range
    assert r45 > simulate(20.0, 60.0).range


def test_straight_up_has_zero_vx():
    flight = simulate(20.0, 90.0)
    assert np.allclose(flight.vx, 0.0)
    assert flight.range == pytest.approx(0.0, abs=1e-6)
    assert flight.max_height > 0


def test_zero_length_flight_is_single_sample():
    flight = simulate(20.0, 0.0, start_height=0.0)
    assert len(flight.t) == 1
    assert flight.flight_time == 0.0


def test_bad_gravity_raises():
    with pytest.raises(ValueError):
        simulate(20.0, 45.0, g=0.0)
    with pytest.raises(ValueError):
        exact_flight_time(20.0, 45.0, g=-9.8)


def test_speed_property_and_index_at_time():
    flight = simulate(20.0, 45.0, dt=0.001)
    assert isinstance(flight, Flight)
    assert flight.speed[0] == pytest.approx(20.0)
    assert flight.index_at_time(-5.0) == 0
    assert flight.index_at_time(1e9) == len(flight.t) - 1
    i = flight.index_at_time(1.25)
    assert flight.t[i] == pytest.approx(1.25, abs=0.0005)


# --- version 2: paths that start away from the origin, any direction ---------


def test_simulate_start_x_shifts_the_whole_path():
    base = simulate(20.0, 45.0)
    shifted = simulate(20.0, 45.0, start_x=5.0)
    assert shifted.x[0] == pytest.approx(5.0)
    assert shifted.x0 == pytest.approx(5.0)
    assert shifted.range == pytest.approx(base.range, rel=1e-6)
    assert shifted.x[-1] == pytest.approx(base.x[-1] + 5.0, rel=1e-6)
    ex, _ = exact_position(1.0, 20.0, 45.0, start_x=5.0)
    assert ex == pytest.approx(5.0 + 20.0 * math.cos(math.radians(45)))


def test_leftward_and_downward_throws():
    left = simulate(20.0, 135.0)  # thrown up and to the left
    assert left.x[-1] < 0 and left.range < 0
    down = simulate(10.0, -30.0, start_height=10.0)  # thrown downward off a roof
    assert down.vy[0] < 0 and down.y[-1] == pytest.approx(0.0, abs=1e-9)
    assert down.flight_time < exact_flight_time(0.0, 0.0, start_height=10.0)


def test_simulate_refuses_non_finite_inputs():
    with pytest.raises(ValueError):
        simulate(float("nan"), 45.0)
    with pytest.raises(ValueError):
        simulate(20.0, 45.0, g=float("inf"))


def test_simulate_stops_runaway_flights():
    with pytest.raises(ValueError):
        simulate(1e6, 45.0, max_steps=10000)


# ---------------------------------------------------------------------------
# Air resistance (drag)
# ---------------------------------------------------------------------------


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
    assert choose_dt(0.001, 0.0, 20.0, 9.8) == 0.001  # no air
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


def test_air_drag_constant_and_weight():
    air = Air(on=True)
    assert air.drag_constant() == pytest.approx(0.5 * 1.2 * 0.47 * air.area)
    assert air.weight(9.8) == pytest.approx(0.145 * 9.8)

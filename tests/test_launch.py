"""Tests for Launch: one path's starting numbers with the linked velocity boxes."""

import math

import pytest

from src.flow_project.launch import (
    Launch,
    parse_number,
    validate_air,
    validate_drag_step,
    validate_launch,
    validate_world,
)
from src.flow_project.projectile import Air


def test_components_from_polar():
    launch = Launch(v0=20.0, angle_deg=45.0)
    assert launch.vx == pytest.approx(14.1421, abs=1e-3)
    assert launch.vy == pytest.approx(14.1421, abs=1e-3)


def test_set_components_updates_polar():
    launch = Launch(v0=20.0, angle_deg=45.0)
    launch.set_components(20.0, 14.142135)  # push vx up, keep vy: angle drops
    assert launch.v0 == pytest.approx(math.hypot(20.0, 14.142135))
    assert launch.angle_deg == pytest.approx(math.degrees(math.atan2(14.142135, 20.0)))
    assert launch.vx == pytest.approx(20.0) and launch.vy == pytest.approx(14.142135)


def test_round_trip_is_stable():
    launch = Launch(v0=17.3, angle_deg=28.0)
    launch.set_components(launch.vx, launch.vy)
    assert launch.v0 == pytest.approx(17.3, abs=1e-9)
    assert launch.angle_deg == pytest.approx(28.0, abs=1e-9)


def test_set_polar():
    launch = Launch()
    launch.set_polar(10.0, 90.0)
    assert launch.vx == pytest.approx(0.0, abs=1e-9) and launch.vy == pytest.approx(10.0)


def test_negative_components_give_angles_outside_0_90():
    launch = Launch()
    launch.set_components(-10.0, 10.0)
    assert launch.angle_deg == pytest.approx(135.0)
    launch.set_components(10.0, -5.0)
    assert launch.angle_deg < 0


def test_as_dict_keys():
    assert set(Launch().as_dict()) == {"x0", "y0", "v0", "angle_deg", "vx", "vy"}


@pytest.mark.parametrize(
    "text,expected",
    [("1.25", 1.25), (" 2 ", 2.0), ("-3", -3.0), ("", None), ("abc", None), ("1,25", None)],
)
def test_parse_number(text, expected):
    assert parse_number(text) == expected


def test_validate_messages():
    assert validate_launch(Launch()) is None
    assert validate_launch(Launch(y0=-3.0)) == "start height can't be below the ground"
    assert validate_launch(Launch(v0=-1.0)) == "speed can't be negative"
    assert validate_world(9.8, 0, 45, 0, 15) is None
    assert validate_world(0.0, 0, 45, 0, 15) == "gravity must be a positive number"
    assert validate_world(9.8, 45, 45, 0, 15) == "x max must be bigger than x min"
    assert validate_world(9.8, 0, 45, 20, 15) == "y max must be bigger than y min"


# --- review fixes -------------------------------------------------------------


@pytest.mark.parametrize("text", ["nan", "inf", "-inf", "1e400"])
def test_parse_number_rejects_non_finite(text):
    assert parse_number(text) is None


def test_flight_too_long_to_simulate_is_refused():
    from src.flow_project.launch import validate_flight_size
    assert validate_flight_size(Launch(v0=20.0), 9.8, 0.001) is None
    msg = validate_flight_size(Launch(v0=1e6), 9.8, 0.001)
    assert msg is not None and "too long" in msg
    assert validate_flight_size(Launch(v0=20.0), 0.0001, 0.001) is not None


# ---------------------------------------------------------------------------
# Air settings
# ---------------------------------------------------------------------------


def test_starting_air_is_fine():
    assert validate_air(Air()) is None


def test_negative_density_is_refused():
    assert "density" in validate_air(Air(rho=-1.0))


def test_negative_area_is_refused():
    assert "area" in validate_air(Air(area=-0.01))


def test_negative_drag_coefficient_is_refused():
    assert "drag coefficient" in validate_air(Air(cd=-0.1))


@pytest.mark.parametrize("mass", [0.0, -1.0])
def test_mass_must_be_positive(mass):
    assert "mass" in validate_air(Air(mass=mass))


def test_air_checked_even_when_off():
    assert validate_air(Air(on=False, mass=0.0)) is not None


def test_any_environment_is_allowed():
    assert validate_air(Air(rho=1e6)) is None



def test_thin_air_needs_no_extra_slices():
    assert validate_drag_step(Launch(), Air(on=True), 9.8, 0.001) is None
    assert validate_drag_step(Launch(), Air(on=False, rho=1e9), 9.8, 0.001) is None


def test_hopelessly_thick_fluid_is_refused_before_simulating():
    drop = Launch(v0=0.0, angle_deg=0.0, y0=10.0)
    message = validate_drag_step(drop, Air(on=True, rho=1e7), 9.8, 0.001)
    assert "too many time slices" in message


def test_thick_but_possible_fluid_is_allowed():
    drop = Launch(v0=0.0, angle_deg=0.0, y0=10.0)
    assert validate_drag_step(drop, Air(on=True, rho=1e6), 9.8, 0.001) is None

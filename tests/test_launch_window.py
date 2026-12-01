"""Tests for LaunchWindow, the on-screen controls.

Built with matplotlib's "Agg" backend, so no window ever opens during tests.
Buttons and boxes are driven by calling their handlers directly.
"""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from matplotlib.backend_bases import MouseEvent, PickEvent  # noqa: E402

from src.flow_project.launch import Launch  # noqa: E402
from src.flow_project.launch_window import OFF_COLOR  # noqa: E402
from src.flow_project.projectile import exact_flight_time  # noqa: E402
from src.flow_project.launch_window import LaunchWindow  # noqa: E402


class Key:
    def __init__(self, key):
        self.key = key
        self.inaxes = None


@pytest.fixture
def win():
    w = LaunchWindow([Launch(), Launch(y0=5.0, angle_deg=30.0)])
    yield w
    plt.close(w.fig)


def test_window_builds_with_two_paths_and_defaults(win):
    assert len(win.playback.flights) == 2
    assert win.boxes[(0, "v0")].text == "20" and win.boxes[(1, "y0")].text == "5"
    assert win.g_box.text == "9.8" and not win.playback.paused
    assert win.boxes[(0, "vx")].text == "14.1"


def test_submitting_vx_rewrites_v0_and_angle(win):
    win.on_box_submit(0, "vx", "20")
    assert win.boxes[(0, "angle_deg")].text == "35.3"
    assert win.boxes[(0, "v0")].text == "24.5"
    assert win.launches[0].vx == pytest.approx(20.0)


def test_submitting_angle_rewrites_components(win):
    win.on_box_submit(0, "angle_deg", "60")
    assert win.boxes[(0, "vx")].text == "10.0" and win.boxes[(0, "vy")].text == "17.3"


def test_bad_number_in_a_box_is_rejected(win):
    win.on_box_submit(0, "v0", "fast")
    assert "number" in win.status_text.get_text()
    assert win.boxes[(0, "v0")].text == "20" and win.launches[0].v0 == pytest.approx(20.0)


def test_changes_apply_only_on_play(win):
    win.on_box_submit(0, "v0", "30")
    assert win.playback.flights[0].speed[0] == pytest.approx(20.0)
    assert win.play_button.label.get_text() == "Launch"
    win.on_play()
    assert win.playback.flights[0].speed[0] == pytest.approx(30.0) and win.playback.t == 0.0
    assert win.play_button.label.get_text() == "Pause"


class FakeClock:
    """Stands in for the computer's clock so tests know exactly how much time passed."""

    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


def test_tick_advances_by_real_time_times_speed(win):
    clock = FakeClock()
    win.clock = clock
    win.tick(0)  # first tick just starts the stopwatch
    for i in range(5):
        clock.now += 0.04  # 40 ms of real time per frame
        win.tick(i)
    assert win.playback.t == pytest.approx(5 * 0.04 * 0.5)  # speed 0.5×
    win.set_speed("1×")
    clock.now += 0.04
    win.tick(6)
    assert win.playback.t == pytest.approx(0.10 + 0.04)
    assert "t = 0.14 s" in win.plot.clock_text.get_text()
    assert "vx" in win.readout_text.get_text()
    assert win.slider.val == pytest.approx(0.14 / win.playback.end_time, abs=1e-3)


def test_space_toggles_and_right_steps(win):
    win.on_key(Key(" "))
    assert win.playback.paused and len(win.playback.marks) == 2
    win.on_key(Key(" "))
    assert not win.playback.paused
    win.on_key(Key("right"))
    assert win.playback.paused and win.playback.t == pytest.approx(0.5)


def test_space_ignored_while_typing(win):
    win.boxes[(0, "v0")].begin_typing()
    win.on_key(Key(" "))
    assert not win.playback.paused
    win.boxes[(0, "v0")].stop_typing()


def test_enter_in_box_ends_typing(win):
    box = win.boxes[(0, "vx")]
    box.begin_typing()
    box.set_val("15")
    box._observers.process("submit", box.text)  # what Enter does
    assert not box.capturekeystrokes
    assert win.launches[0].vx == pytest.approx(15.0)


def test_jump_box_and_go(win):
    win.on_jump("1.25")
    assert win.playback.t == pytest.approx(1.25) and win.playback.paused
    win.on_jump("abc")
    assert win.playback.t == pytest.approx(1.25)
    assert "number" in win.status_text.get_text()


def test_bad_input_shows_status_and_keeps_old_flight(win):
    win.on_jump("1.0")
    win.g_box.set_val("0")
    win.on_play()
    assert win.status_text.get_text() == "gravity must be a positive number"
    # the old flight is kept, exactly where it was (Play just resumed it)
    assert win.playback.t == pytest.approx(1.0) and win.g == pytest.approx(9.8)
    win.g_box.set_val("9.8")
    win.on_play()
    assert win.status_text.get_text() == ""


def test_negative_start_height_is_rejected_on_play(win):
    win.on_box_submit(1, "y0", "-3")
    win.on_play()
    assert win.status_text.get_text() == "Path B: start height can't be below the ground"


def test_preset_fills_g_box(win):
    win.apply_preset("Moon")
    assert win.g_box.text == "1.6" and win.g == pytest.approx(9.8)  # not applied until Play
    win.on_play()
    assert win.g == pytest.approx(1.6)


def test_axis_boxes_and_autofit(win):
    win.xmax_box.set_val("100")
    win.on_axis_submit()
    assert win.axes_edited and win.ax.get_xlim()[1] == pytest.approx(100)
    win.on_box_submit(0, "v0", "25")
    win.on_play()
    assert win.ax.get_xlim()[1] == pytest.approx(100)  # the student's axes are respected
    win.on_autofit()
    assert win.ax.get_xlim()[1] < 100 and not win.axes_edited


def test_bad_axis_box_is_rejected(win):
    win.xmin_box.set_val("500")
    win.on_axis_submit()
    assert win.status_text.get_text() == "x max must be bigger than x min"
    assert win.ax.get_xlim()[0] < 500


def test_path_b_checkbox_hides_second_ball(win):
    win.set_path_b(False)
    win.on_play()
    win.tick(0)
    assert not win.plot.balls[1].get_visible() and win.playback.visible == [True, False]


def test_auto_pause_checkbox_and_interval(win):
    clock = FakeClock()
    win.clock = clock
    win.interval_box.set_val("0.25")
    win.set_auto_pause(True)
    for i in range(100):
        clock.now += 0.04
        win.tick(i)
        if win.playback.paused:
            break
    assert win.playback.t == pytest.approx(0.25)


def test_equation_click_begins_typing_in_matching_box(win):
    mouse = MouseEvent("button_press_event", win.fig.canvas, 0, 0)
    win.on_pick(PickEvent("pick_event", win.fig.canvas, mouse, win.equation_pieces["v0"]))
    assert win.boxes[(0, "v0")].capturekeystrokes
    win.boxes[(0, "v0")].stop_typing()
    win.select_path(1)
    assert "30" in win.equation_pieces["angle_deg"].get_text()


def test_equation_shows_new_numbers_before_play(win):
    win.on_box_submit(0, "x0", "3")
    assert "3" in win.equation_pieces["x0"].get_text()


def test_scrub_pauses_without_marks(win):
    win.on_scrub(0.5)
    assert win.playback.paused and win.playback.marks == []
    assert win.playback.t == pytest.approx(0.5 * win.playback.end_time)


def test_clear_markers(win):
    win.on_jump("1.0")
    win.on_clear()
    assert win.playback.marks == []


def test_show_toggles(win):
    win.set_show("arrows", False)
    win.tick(0)
    assert not win.plot.vx_arrows[0].get_visible()


def test_no_cursor_shown_in_boxes_nobody_is_typing_in(win):
    win.on_box_submit(0, "vx", "20")
    assert not win.boxes[(0, "v0")].cursor.get_visible()
    assert not win.xmax_box.cursor.get_visible()


def test_real_click_on_equation_number_focuses_its_box(win):
    # A real click goes to every widget, not just the equation: press, then release.
    renderer = win.fig.canvas.get_renderer()
    piece = win.equation_pieces["y0"]
    box = piece.get_window_extent(renderer)
    x, y = box.x0 + box.width / 2, box.y0 + box.height / 2
    MouseEvent("button_press_event", win.fig.canvas, x, y, button=1)._process()
    MouseEvent("button_release_event", win.fig.canvas, x, y, button=1)._process()
    assert win.boxes[(0, "y0")].capturekeystrokes
    win.boxes[(0, "y0")].stop_typing()


# --- review fixes -------------------------------------------------------------


def test_nan_and_huge_numbers_are_refused(win):
    win.on_box_submit(0, "v0", "nan")
    assert "number" in win.status_text.get_text() and win.launches[0].v0 == pytest.approx(20.0)
    win.on_box_submit(0, "v0", "1000000")
    win.on_play()
    assert "too long" in win.status_text.get_text()
    assert win.playback.flights[0].speed[0] == pytest.approx(20.0)  # old flight kept


def test_matplotlib_shortcut_keys_are_switched_off():
    from src.flow_project.launch_window import disable_matplotlib_shortcuts
    with matplotlib.rc_context():
        disable_matplotlib_shortcuts()
        keymaps = {k: v for k, v in matplotlib.rcParams.items() if k.startswith("keymap.")}
        assert keymaps and all(v == [] for v in keymaps.values())


def test_a_click_on_empty_space_redraws_at_most_once(win):
    draws = []
    real_draw = win.fig.canvas.draw
    win.fig.canvas.draw = lambda *a, **k: (draws.append(1), real_draw(*a, **k))
    MouseEvent("button_press_event", win.fig.canvas, 5, 5, button=1)._process()
    MouseEvent("button_release_event", win.fig.canvas, 5, 5, button=1)._process()
    win.on_box_submit(0, "vx", "12")  # rewrites six boxes
    assert len(draws) <= 1


def test_play_still_pauses_after_a_launch_error(win):
    win.g_box.set_val("0")
    win.on_play()
    assert "gravity" in win.status_text.get_text()
    assert win.playback.paused
    win.on_play()
    assert not win.playback.paused


def test_path_b_checkbox_hides_and_shows_at_once(win):
    win.set_path_b(False)
    win.tick(0)
    assert win.playback.visible == [True, False] and not win.plot.balls[1].get_visible()
    assert win.play_button.label.get_text() != "Launch"
    win.set_path_b(True)
    win.tick(1)
    assert win.plot.balls[1].get_visible()


def test_clicking_an_equation_number_empties_its_box_for_typing(win):
    mouse = MouseEvent("button_press_event", win.fig.canvas, 0, 0)
    win.on_pick(PickEvent("pick_event", win.fig.canvas, mouse, win.equation_pieces["v0"]))
    box = win.boxes[(0, "v0")]
    assert box.text == ""
    box.stop_typing()  # clicked away without typing anything
    assert box.text == "20" and win.status_text.get_text() == ""


# --- fold-out sections ----------------------------------------------------------


def test_starting_sections(win):
    open_now = {name for name, s in win.sections.sections.items() if s.is_open}
    assert open_now == {"launch", "air", "readout"}
    assert list(win.sections.sections) == ["launch", "air", "gravity", "view", "readout"]
    assert win.status_text.get_text() == ""  # nothing was closed to make room
    assert not win.g_box.ax.get_visible() and not win.xmin_box.ax.get_visible()


def test_all_starting_widgets_inside_window(win):
    for ax in win.fig.axes:
        if ax.get_visible():
            x0, y0, w, h = ax.get_position().bounds
            assert x0 >= 0 and y0 >= 0 and x0 + w <= 1 and y0 + h <= 1
    renderer = win.fig.canvas.get_renderer()
    readout = win.readout_text.get_window_extent(renderer)
    assert readout.y0 >= 0  # the whole table fits above the bottom edge


def test_clicking_a_header_toggles_it(win):
    mouse = MouseEvent("button_press_event", win.fig.canvas, 0, 0)
    header = win.sections["gravity"].header
    win.on_pick(PickEvent("pick_event", win.fig.canvas, mouse, header))
    assert win.sections["gravity"].is_open
    assert win.g_box.ax.get_visible() and win.g_box.active
    assert win.sections["gravity"].header.get_text().startswith("▾")



# --- air resistance -------------------------------------------------------------


def test_air_starts_off_for_a_on_for_b(win):
    b = win.launches[1]
    no_air_range = b.vx * exact_flight_time(b.v0, b.angle_deg, 9.8, b.y0)
    assert win.playback.flights[1].range < no_air_range
    assert not win.airs[0].on and win.airs[1].on
    win.on_jump("1.0")
    # Path A has no air: its × differs only by the small time-slice error.
    assert win.plot.gap(0) <= 0.5 * 9.8 * 0.001 * 1.0 * 1.01 + 1e-9


def test_diameter_rewrites_area_and_back(win):
    win.on_air_submit(1, "d", "10")
    assert win.air_boxes[(1, "area")].text == "0.007854"
    win.on_air_submit(1, "area", "0.0043")
    assert win.air_boxes[(1, "d")].text == "7.4"


def test_denser_air_shortens_range(win):
    before = win.playback.flights[1].range
    win.on_air_submit(1, "rho", "5")
    win.on_play()
    assert win.playback.flights[1].range < before


def test_air_changes_wait_for_launch(win):
    flight = win.playback.flights[1]
    win.on_air_submit(1, "rho", "5")
    assert win.playback.flights[1] is flight
    assert win.play_button.label.get_text() == "Launch"


def test_bad_mass_shows_status(win):
    win.on_air_submit(1, "mass", "0")
    assert "mass" in win.status_text.get_text()
    assert win.airs[1].mass == pytest.approx(0.145)
    assert win.air_boxes[(1, "mass")].text == "0.145"


def test_air_box_not_a_number(win):
    win.on_air_submit(1, "cd", "round")
    assert "number" in win.status_text.get_text() and win.airs[1].cd == pytest.approx(0.47)


def test_negative_diameter_is_refused(win):
    win.on_air_submit(1, "d", "-3")
    assert "diameter" in win.status_text.get_text()
    assert win.airs[1].diameter_cm == pytest.approx(7.4)


def test_thick_fluid_uses_smaller_slice(win):
    win.on_air_submit(1, "rho", "1000")
    win.on_play()
    assert win.status_text.get_text() == ""
    assert win.playback.flights[1].dt < 0.001


def test_too_thick_drop_shows_message_and_keeps_old_flight(win):
    old = win.playback.flights[1]
    win.on_box_submit(1, "y0", "10")
    win.on_box_submit(1, "v0", "0")
    win.on_air_submit(1, "rho", "1e7")
    win.on_play()
    assert "too many time slices" in win.status_text.get_text()
    assert win.status_text.get_text().startswith("Path B")
    assert win.playback.flights[1] is old


def test_air_off_greys_but_keeps_numbers(win):
    win.set_air_on(1, False)
    assert win.air_boxes[(1, "rho")].text == "1.2"
    assert win.air_boxes[(1, "rho")].color == OFF_COLOR
    assert not win.airs[1].on and win.air_checks[1].get_status() == [False]
    assert win.play_button.label.get_text() == "Launch"


def test_readout_shows_drag_rows(win):
    win.tick(0)
    text = win.readout_text.get_text()
    assert "drag N" in text and "dt s" in text and "lost m" in text


def test_readout_uses_the_air_that_flew(win):
    # Typing a new density must not change the readout until Launch.
    win.on_jump("0.5")
    before = win.readout_text.get_text()
    win.on_air_submit(1, "rho", "5")
    win.tick(0)
    assert win.readout_text.get_text() == before


# --- the drag line in the equation banner -------------------------------------


def _pick(win, artist):
    mouse = MouseEvent("button_press_event", win.fig.canvas, 0, 0)
    win.on_pick(PickEvent("pick_event", win.fig.canvas, mouse, artist))


def test_drag_line_only_when_air_on(win):
    win.select_path(0)
    assert not win.equation_pieces["air:rho"].get_visible()
    win.select_path(1)
    assert win.equation_pieces["air:rho"].get_visible()
    assert win.equation_pieces["air:rho"].get_text() == "1.2"
    assert win.equation_pieces["drag_k"].get_text() == "0.00121"


def test_drag_line_updates_before_launch(win):
    win.select_path(1)
    win.on_air_submit(1, "rho", "2.4")
    assert win.equation_pieces["air:rho"].get_text() == "2.4"


def test_drag_line_hides_when_air_switched_off(win):
    win.select_path(1)
    win.set_air_on(1, False)
    assert not win.equation_pieces["air:cd"].get_visible()


def test_click_rho_opens_air_section_and_types(win):
    win.select_path(1)
    other = win.boxes[(0, "x0")]
    other.begin_typing()
    win.sections.close("air")
    _pick(win, win.equation_pieces["air:rho"])
    assert win.sections["air"].is_open
    assert win.air_boxes[(1, "rho")].capturekeystrokes
    assert not other.capturekeystrokes
    win.air_boxes[(1, "rho")].stop_typing()


def test_click_g_opens_gravity_section(win):
    assert not win.sections["gravity"].is_open
    _pick(win, win.equation_pieces["g"])
    assert win.sections["gravity"].is_open
    assert win.g_box.ax.get_visible() and win.g_box.capturekeystrokes
    assert "to make room" in win.status_text.get_text()
    win.g_box.stop_typing()


def test_banner_does_not_overlap_plot(win):
    win.select_path(1)
    renderer = win.fig.canvas.get_renderer()
    plot_top = win.ax.get_window_extent(renderer).y1
    for key in ("air:rho", "drag_k"):
        assert win.equation_pieces[key].get_window_extent(renderer).y0 > plot_top


def test_too_many_sections_open_in_settings_still_fit():
    every = ["launch", "air", "gravity", "view", "readout"]
    w = LaunchWindow([Launch(), Launch(y0=5.0, angle_deg=30.0)], sections_open=every)
    assert w.sections["readout"].is_open  # the later ones win, like clicking them in order
    assert "to make room" in w.status_text.get_text()
    renderer = w.fig.canvas.get_renderer()
    assert w.readout_text.get_window_extent(renderer).y0 >= 0
    assert w.sections["readout"].header.get_position()[1] > 0
    plt.close(w.fig)

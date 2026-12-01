"""Tests for the fold-out sections of the side panel.

Built on a bare figure with matplotlib's "Agg" backend, so no window opens.
"""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from matplotlib.backend_bases import MouseEvent  # noqa: E402
from matplotlib.widgets import TextBox  # noqa: E402

from src.flow_project.sections import Section, SectionStack  # noqa: E402

HEADER_H = 0.03
GAP = 0.008


def _stack(bottom=0.0, heights=(0.2, 0.15, 0.1)):
    """A figure with one section per height, each holding a text box and a label."""
    fig = plt.figure(figsize=(8, 6))
    stack = SectionStack(fig, x=0.5, top=0.95, bottom=bottom, gap=GAP, header_h=HEADER_H)
    boxes = []
    for k, h in enumerate(heights):
        section = Section(fig, "s{}".format(k), "Section {}".format(k), h)
        box = TextBox(fig.add_axes([0, 0, 0.2, 0.03]), "", initial=str(k))
        section.add(box.ax, dx=0.1, dy=0.05)
        section.add(fig.text(0, 0, "label {}".format(k)), dx=0.0, dy=0.03)
        section.add_widget(box)
        stack.add(section, open=True)
        boxes.append(box)
    stack.layout()
    return fig, stack, boxes


def _positions(stack):
    """Every header's y and every member's position, in a comparable form."""
    out = []
    for section in stack.sections.values():
        out.append(section.header.get_position()[1])
        for item, _, _ in section.members:
            if hasattr(item, "get_position") and hasattr(item, "set_axes_locator"):
                out.extend(item.get_position().bounds)
            else:
                out.extend(item.get_position())
    return out


def test_sections_stack_top_to_bottom():
    fig, stack, boxes = _stack()
    y0 = stack.sections["s0"].header.get_position()[1]
    y1 = stack.sections["s1"].header.get_position()[1]
    assert y0 - y1 == pytest.approx(HEADER_H + 0.2 + GAP)
    assert stack.sections["s0"].header.get_text() == "▾ Section 0"
    plt.close(fig)


def test_closing_hides_and_moves_sections_below_up():
    fig, stack, boxes = _stack()
    before = stack.sections["s1"].header.get_position()[1]
    stack.close("s0")
    after = stack.sections["s1"].header.get_position()[1]
    assert not boxes[0].ax.get_visible()
    assert after - before == pytest.approx(0.2, abs=1e-12)
    assert stack.sections["s0"].header.get_text() == "▸ Section 0"
    assert boxes[1].ax.get_visible()
    plt.close(fig)


def test_reopening_restores_positions():
    fig, stack, boxes = _stack()
    original = _positions(stack)
    stack.close("s0")
    stack.open("s0")
    assert _positions(stack) == pytest.approx(original, abs=1e-12)
    assert boxes[0].ax.get_visible()
    plt.close(fig)


def test_hidden_box_cannot_type():
    fig, stack, boxes = _stack()
    box = boxes[0]
    fig.canvas.draw()
    centre = box.ax.transAxes.transform((0.5, 0.5))
    MouseEvent("button_press_event", fig.canvas, *centre, button=1)._process()
    assert box.capturekeystrokes  # open: a click starts typing
    stack.close("s0")
    assert not box.capturekeystrokes  # closing ends typing
    assert not box.active
    MouseEvent("button_press_event", fig.canvas, *centre, button=1)._process()
    assert not box.capturekeystrokes  # a click on the hidden box does nothing
    plt.close(fig)


def test_overflow_closes_oldest_open():
    # Room for every header but only two of the three bodies.
    total = 3 * HEADER_H + 2 * GAP + 0.2 + 0.15 + 0.1
    fig, stack, boxes = _stack(bottom=0.95 - total + 0.05)
    stack.close("s2")  # s2 was opened last at the start; s0 is the oldest open
    assert stack.toggle("s2") == "s0"
    assert stack.sections["s2"].is_open and not stack.sections["s0"].is_open
    assert stack.sections["s1"].is_open
    plt.close(fig)


def test_toggle_closes_an_open_section():
    fig, stack, boxes = _stack()
    assert stack.toggle("s1") is None
    assert not stack.sections["s1"].is_open
    plt.close(fig)


def test_section_for_header():
    fig, stack, boxes = _stack()
    assert stack.section_for_header(stack.sections["s2"].header) is stack.sections["s2"]
    assert stack.section_for_header(boxes[0].ax) is None
    plt.close(fig)


def test_checkbox_in_closed_section_is_inactive():
    from matplotlib.widgets import CheckButtons

    fig = plt.figure()
    stack = SectionStack(fig, x=0.5, top=0.95, bottom=0.0)
    section = stack.add(Section(fig, "s", "S", 0.1), open=True)
    check = CheckButtons(fig.add_axes([0, 0, 0.2, 0.05]), ["on"], [True])
    section.add(check.ax, 0.0, 0.06)
    section.add_widget(check)
    stack.close("s")
    assert not check.active and check.get_status() == [True]  # still ticked, just inactive
    plt.close(fig)

"""Fold-out sections for the side panel.

matplotlib has no "fold-out" widget, so this builds one by hand. Each Section
has a clickable header ("▾ Launch" when open, "▸ Launch" when closed) and a
body: the boxes, buttons and labels it owns. A SectionStack puts its sections
one under another. Closing a section hides its body and slides everything
below it up; opening one slides them back down.

No physics in here, only positions.
"""

from typing import Dict, List, Optional, Tuple

from matplotlib.axes import Axes

HEADER_FONT = dict(fontsize=11, fontweight="bold", va="center")
OPEN_ARROW, CLOSED_ARROW = "▾", "▸"


class Section:
    """One fold-out section: a header you can click and the things in its body."""

    def __init__(self, fig, name: str, title: str, height: float) -> None:
        self.fig = fig
        self.name = name
        self.title = title
        self.height = height  # body height, as a fraction of the window
        self.is_open = True
        self.header = fig.text(0, 0, "", picker=True, **HEADER_FONT)
        # (Axes or Text, dx, dy). dx is measured right from the panel's left
        # edge; dy is measured down from the top of the body to the item's
        # anchor (an Axes' bottom-left corner, or a Text's position).
        self.members: List[Tuple[object, float, float]] = []
        self.widgets: list = []

    def add(self, item, dx: float, dy: float):
        """Put an Axes or Text in this section's body. Returns the item."""
        self.members.append((item, dx, dy))
        return item

    def add_widget(self, widget):
        """A widget that must ignore clicks and keys while the section is closed."""
        self.widgets.append(widget)
        return widget

    def _show_body(self, on: bool) -> None:
        for item, _, _ in self.members:
            item.set_visible(on)
        for widget in self.widgets:
            if not on and getattr(widget, "capturekeystrokes", False):
                widget.stop_typing()  # a hidden box must never keep the keyboard
            # `active` (not set_active: CheckButtons uses that name for ticking a box)
            widget.active = on


class SectionStack:
    """Sections stacked top to bottom between `top` and `bottom` of the window."""

    def __init__(
        self, fig, x: float, top: float, bottom: float, gap: float = 0.008, header_h: float = 0.03
    ) -> None:
        self.fig = fig
        self.x = x
        self.top = top
        self.bottom = bottom
        self.gap = gap
        self.header_h = header_h
        self.sections: Dict[str, Section] = {}  # in order, top to bottom
        self._opened: List[str] = []  # open sections, the longest-open first

    def __getitem__(self, name: str) -> Section:
        return self.sections[name]

    def add(self, section: Section, open: bool) -> Section:
        self.sections[section.name] = section
        section.is_open = open
        if open:
            self._opened.append(section.name)
        return section

    # --- opening and closing ---------------------------------------------------

    def toggle(self, name: str) -> Optional[str]:
        """Open a closed section or close an open one.

        Returns the name of any section closed to make room (else None).
        """
        if self.sections[name].is_open:
            self.close(name)
            return None
        return self.open(name)

    def open(self, name: str) -> Optional[str]:
        """Open a section. If that runs off the bottom, close the longest-open
        other section (again and again until it fits). Returns the first one
        closed to make room, or None."""
        self.sections[name].is_open = True
        if name in self._opened:
            self._opened.remove(name)
        self._opened.append(name)
        closed = None
        while not self._fits():
            others = [n for n in self._opened if n != name]
            if not others:
                break
            self.sections[others[0]].is_open = False
            self._opened.remove(others[0])
            closed = closed or others[0]
        self.layout()
        return closed

    def close(self, name: str) -> None:
        self.sections[name].is_open = False
        if name in self._opened:
            self._opened.remove(name)
        self.layout()

    def _used_height(self) -> float:
        n = len(self.sections)
        bodies = sum(s.height for s in self.sections.values() if s.is_open)
        return n * self.header_h + bodies + max(n - 1, 0) * self.gap

    def _fits(self) -> bool:
        return self.top - self._used_height() >= self.bottom - 1e-12

    # --- placing everything ----------------------------------------------------

    def layout(self) -> None:
        """Place every header and body from the top down."""
        y = self.top
        for section in self.sections.values():
            arrow = OPEN_ARROW if section.is_open else CLOSED_ARROW
            section.header.set_text("{} {}".format(arrow, section.title))
            section.header.set_position((self.x, y - self.header_h / 2))
            body_top = y - self.header_h
            for item, dx, dy in section.members:
                if isinstance(item, Axes):
                    _, _, w, h = item.get_position().bounds
                    item.set_position([self.x + dx, body_top - dy, w, h])
                else:
                    item.set_position((self.x + dx, body_top - dy))
            section._show_body(section.is_open)
            y = body_top - (section.height if section.is_open else 0.0) - self.gap

    def section_for_header(self, artist) -> Optional[Section]:
        """The section whose header is `artist` (None if it isn't a header)."""
        for section in self.sections.values():
            if section.header is artist:
                return section
        return None

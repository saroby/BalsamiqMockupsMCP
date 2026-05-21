"""Device-frame layout helpers for Balsamiq mockups.

Eliminates the "guess the safe-area padding" loop. Coordinates inside the
helpers are **screen-local** (0,0 = top-left of the usable safe area);
the helper translates them to canvas-absolute on the way out.

Safe-area values were measured against an actual Balsamiq iPhone X
mockup (`calibration.bmpr`):

  iPhone X frame: 436 x 867
  Safe area inside: (25, 75) → (411, 792)   — 386 x 717 usable
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SafeArea:
    top: int
    bottom: int
    left: int
    right: int


# Measured calibration constants — do NOT guess at these.
# Source: safearea_check.bmpr opened in Balsamiq Wireframes 4.x, measured
# by filling the safe area with a single Canvas and visually adjusting:
#   Horizontal: canvas should start at canvas-abs x=69 and end at x=447
#               (with iPhone frame_origin=40)  → left=29, right=29
#   Vertical:   topmost safe y = 90, bottom safe y = 805  → top=90, bottom=62
# Usable safe-area dimensions: 378 wide × 715 tall.
IPHONE_X_FRAME_W = 436
IPHONE_X_FRAME_H = 867
IPHONE_X_SAFE_AREA = SafeArea(top=90, bottom=62, left=29, right=29)


@dataclass
class IPhoneXScreen:
    """Coordinate translator + control builder for an iPhone X mockup.

    Example::

        screen = IPhoneXScreen(frame_origin=(40, 40))
        controls = screen.build(
            screen.label("LIVE", at=screen.top_left(0, 0), bold=True),
            screen.icon("bell-solid", at=screen.top_right(25, 5)),
            screen.button_bar("홈,LIVE,CAST,TALK",
                              at=screen.top_left(0, 50), width=screen.width),
            screen.canvas(at=screen.bottom_left(0, 80),
                          width=screen.width, height=80),
        )
        builder.create_mockup(controls=controls)
    """

    frame_origin: tuple[int, int] = (40, 40)
    safe_area: SafeArea = IPHONE_X_SAFE_AREA
    frame_w: int = IPHONE_X_FRAME_W
    frame_h: int = IPHONE_X_FRAME_H

    # ----- derived geometry ---------------------------------------------

    @property
    def frame_x(self) -> int:
        return self.frame_origin[0]

    @property
    def frame_y(self) -> int:
        return self.frame_origin[1]

    @property
    def width(self) -> int:
        """Usable safe-area width (screen-local)."""
        return self.frame_w - self.safe_area.left - self.safe_area.right

    @property
    def height(self) -> int:
        """Usable safe-area height (screen-local)."""
        return self.frame_h - self.safe_area.top - self.safe_area.bottom

    @property
    def origin_x(self) -> int:
        """Canvas-absolute x of the safe-area top-left."""
        return self.frame_x + self.safe_area.left

    @property
    def origin_y(self) -> int:
        return self.frame_y + self.safe_area.top

    # ----- coordinate translators (return absolute canvas coords) -------

    def top_left(self, x: int, y: int) -> tuple[int, int]:
        """Screen-local → canvas-absolute, anchored at safe-area top-left."""
        return (self.origin_x + x, self.origin_y + y)

    def top_right(self, x_from_right: int, y: int) -> tuple[int, int]:
        """Anchored at safe-area top-right (x grows leftward from edge)."""
        return (self.origin_x + self.width - x_from_right, self.origin_y + y)

    def bottom_left(self, x: int, y_from_bottom: int) -> tuple[int, int]:
        return (self.origin_x + x, self.origin_y + self.height - y_from_bottom)

    def bottom_right(self, x_from_right: int, y_from_bottom: int) -> tuple[int, int]:
        return (
            self.origin_x + self.width - x_from_right,
            self.origin_y + self.height - y_from_bottom,
        )

    def center(self, w: int, h: int, *, y_offset: int = 0) -> tuple[int, int]:
        """Centre a w×h box horizontally; y is screen-local + offset."""
        return (
            self.origin_x + (self.width - w) // 2,
            self.origin_y + y_offset,
        )

    # ----- control builders --------------------------------------------

    def frame(self) -> dict[str, Any]:
        """The iPhone X frame control itself (auto-injects model=IPhoneX)."""
        return {
            "type": "iPhone",
            "x": self.frame_x, "y": self.frame_y,
            "width": self.frame_w, "height": self.frame_h,
        }

    @staticmethod
    def label(text: str, at: tuple[int, int], *, bold: bool = False,
              color: str | None = None, width: int | None = None) -> dict[str, Any]:
        spec: dict[str, Any] = {"type": "Label", "x": at[0], "y": at[1], "text": text}
        if bold:
            spec["bold"] = "true"
        if color is not None:
            spec["color"] = color
        if width is not None:
            spec["width"] = width
        return spec

    @staticmethod
    def title(text: str, at: tuple[int, int], *, bold: bool = True) -> dict[str, Any]:
        spec: dict[str, Any] = {"type": "Title", "x": at[0], "y": at[1], "text": text}
        if bold:
            spec["bold"] = "true"
        return spec

    @staticmethod
    def subtitle(text: str, at: tuple[int, int], *, bold: bool = True) -> dict[str, Any]:
        spec: dict[str, Any] = {"type": "SubTitle", "x": at[0], "y": at[1], "text": text}
        if bold:
            spec["bold"] = "true"
        return spec

    @staticmethod
    def icon(icon_id: str, at: tuple[int, int], *, size: str = "medium") -> dict[str, Any]:
        return {
            "type": "Icon", "x": at[0], "y": at[1],
            "properties": {"icon": {"ID": icon_id, "size": size}},
        }

    @staticmethod
    def button(text: str, at: tuple[int, int], *,
               width: int | None = None, height: int | None = None) -> dict[str, Any]:
        spec: dict[str, Any] = {"type": "Button", "x": at[0], "y": at[1], "text": text}
        if width is not None:
            spec["width"] = width
        if height is not None:
            spec["height"] = height
        return spec

    @staticmethod
    def button_bar(text: str, at: tuple[int, int], *,
                   width: int, height: int = 30) -> dict[str, Any]:
        return {"type": "ButtonBar", "x": at[0], "y": at[1],
                "width": width, "height": height, "text": text}

    @staticmethod
    def canvas(at: tuple[int, int], *, width: int, height: int) -> dict[str, Any]:
        return {"type": "Canvas", "x": at[0], "y": at[1],
                "width": width, "height": height}

    @staticmethod
    def image(at: tuple[int, int], *, width: int, height: int) -> dict[str, Any]:
        return {"type": "Image", "x": at[0], "y": at[1],
                "width": width, "height": height}

    @staticmethod
    def circle_button(icon_id: str, at: tuple[int, int], *, size: int = 60,
                      icon_size: str = "large") -> dict[str, Any]:
        return {
            "type": "CircleButton", "x": at[0], "y": at[1],
            "width": size, "height": size,
            "properties": {"icon": {"ID": icon_id, "size": icon_size}},
        }

    # ----- top-level assembly -----------------------------------------

    def build(self, *children: dict[str, Any]) -> list[dict[str, Any]]:
        """Return the full controls list: iPhone frame + given children."""
        return [self.frame(), *children]

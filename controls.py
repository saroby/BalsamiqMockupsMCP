"""Control type registry for BMPR mockups.

All typeIDs here have been verified against real Balsamiq Wireframes
output by inspecting `.bmpr` files in the wild. Some plausible names
(Window, ListBox, HRule, HScrollBar, VScrollBar) do NOT exist — the
correct names are TitleWindow, List, VRule, HorizontalScrollBar, etc.

User-facing ControlSpec::

    {
      "type": "Button",              # required
      "x": 100, "y": 200,            # required
      "width": 120, "height": 44,    # optional (auto-size if omitted)
      "text": "Submit",              # convenience for properties.text
      "properties": { "color": "..." }
    }
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ControlType:
    type_id: str
    default_measured_w: int = 100
    default_measured_h: int = 24
    description: str = ""


# All typeIDs below come from real BMPR samples.
_VERIFIED_TYPES: list[ControlType] = [
    # Containers / windows
    ControlType("TitleWindow", 450, 400, "Window with title bar"),
    ControlType("BrowserWindow", 450, 400, "Browser chrome with URL bar"),
    ControlType("ModalScreen", 318, 240, "Full-screen modal overlay"),
    ControlType("Alert", 200, 100, "Alert dialog; text uses newlines"),
    ControlType("Canvas", 100, 70, "Rectangle / generic container"),
    ControlType("FieldSet", 200, 170, "Form fieldset border"),

    # Text
    ControlType("Title", 200, 30, "Large title text"),
    ControlType("SubTitle", 200, 24, "Sub-title text"),
    ControlType("Label", 60, 21, "Standard label"),
    ControlType("LineOfText", 200, 20, "Single line of text"),
    ControlType("BlockOfText", 275, 80, "Multi-line text block"),
    ControlType("Paragraph", 275, 80, "Paragraph of body text"),
    ControlType("Link", 31, 21, "Hyperlink text"),
    ControlType("StickyNote", 109, 123, "Sticky note (yellow)"),

    # Inputs
    ControlType("TextInput", 100, 27, "Single-line text input"),
    ControlType("TextArea", 200, 100, "Multi-line text area"),
    ControlType("SearchBox", 200, 27, "Search field with icon"),
    ControlType("ComboBox", 100, 27, "Dropdown selector"),
    ControlType("DateChooser", 100, 27, "Date picker input"),
    ControlType("Calendar", 250, 220, "Full calendar widget"),
    ControlType("CheckBoxGroup", 138, 127,
                "Checkbox group; text uses '[ ]', '[x]', '[-]' per line"),

    # Buttons
    ControlType("Button", 65, 27, "Standard button"),
    ControlType("RoundButton", 32, 32, "Round icon button"),
    ControlType("CircleButton", 48, 48, "Circle button"),
    ControlType("MultilineButton", 100, 50, "Button with multi-line label"),
    ControlType("PointyButton", 69, 27, "Arrow-shaped button (direction)"),
    ControlType("ButtonBar", 109, 27, "Segmented control; text comma-separated"),

    # Lists / data
    ControlType("List", 100, 153, "List; text is newline-separated"),
    ControlType("SiteMap", 400, 200, "Site map tree"),

    # Indicators / chrome
    ControlType("Tooltip", 87, 33, "Tooltip / callout (tooltipDirection: N/NE/E/...)"),
    ControlType("HorizontalScrollBar", 100, 16, "Horizontal scroll bar"),
    ControlType("VerticalScrollBar", 16, 100, "Vertical scroll bar"),
    ControlType("VRule", 10, 100, "Vertical rule (line)"),
    ControlType("Arrow", 150, 100, "Arrow connector"),
    ControlType("VCurly", 180, 140, "Vertical curly brace"),

    # Decoration
    ControlType("Icon", 32, 32, "Icon (properties.icon = {ID, size})"),
    ControlType("IconLabel", 100, 32, "Icon paired with a label"),
    ControlType("Image", 100, 80, "Image (properties.src)"),
    ControlType("VideoPlayer", 300, 200, "Video player frame"),

    # Devices — `iPhone` defaults to model=IPhoneX (436x867) per project convention.
    ControlType("iPhone", 436, 867, "iPhone device chrome (default model: IPhoneX)"),
]


# Per-typeID default properties — auto-injected by normalize_spec when the
# caller doesn't override.
_DEFAULT_PROPERTIES: dict[str, dict[str, Any]] = {
    "iPhone": {"model": "IPhoneX", "resizing": "stretch", "bgTransparent": "true"},
}

_REGISTRY: dict[str, ControlType] = {c.type_id: c for c in _VERIFIED_TYPES}


def known_types() -> list[str]:
    return sorted(_REGISTRY.keys())


def get_control_type(type_id: str) -> ControlType:
    ct = _REGISTRY.get(type_id)
    if ct is None:
        suggestions = _suggest(type_id)
        hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
        raise ValueError(
            f"Unknown control type '{type_id}'.{hint} "
            f"Known: {', '.join(known_types())}"
        )
    return ct


def _suggest(needle: str) -> list[str]:
    n = needle.lower()
    out = []
    for t in known_types():
        if n == t.lower() or n in t.lower() or t.lower() in n:
            out.append(t)
    return out[:3]


@dataclass
class NormalizedControl:
    type_id: str
    x: int
    y: int
    w: int | None
    h: int | None
    measured_w: int
    measured_h: int
    properties: dict[str, Any] = field(default_factory=dict)
    z_order: int | None = None


# Top-level convenience keys that get folded into `properties`.
_PROPERTY_SHORTCUTS = (
    "text", "src", "hint", "state", "align", "value", "color",
    "selectedIndex", "groupName", "url", "size", "bold", "italic",
    "rowHeight", "min", "max", "direction", "borderStyle", "multiline",
    "icon", "tooltipDirection", "stroke", "curvature",
)


def normalize_spec(spec: dict[str, Any]) -> NormalizedControl:
    """Translate a user-facing ControlSpec into builder arguments."""
    type_id = spec.get("type") or spec.get("typeID")
    if not type_id:
        raise ValueError("Control spec missing required field 'type'")
    ct = get_control_type(type_id)

    try:
        x = int(spec.get("x", 0))
        y = int(spec.get("y", 0))
    except (TypeError, ValueError) as e:
        raise ValueError(f"Control '{type_id}' has non-integer x/y: {e}") from None

    w = _opt_dim(spec.get("width", spec.get("w")))
    h = _opt_dim(spec.get("height", spec.get("h")))
    measured_w = (
        _opt_dim(spec.get("measuredW"))
        or (w if w else ct.default_measured_w)
    )
    measured_h = (
        _opt_dim(spec.get("measuredH"))
        or (h if h else ct.default_measured_h)
    )

    props: dict[str, Any] = dict(spec.get("properties") or {})
    for key in _PROPERTY_SHORTCUTS:
        if key in spec and key not in props:
            props[key] = spec[key]
    # Inject default properties (e.g. iPhone model=IPhoneX) unless overridden.
    for key, value in _DEFAULT_PROPERTIES.get(ct.type_id, {}).items():
        props.setdefault(key, value)

    return NormalizedControl(
        type_id=ct.type_id,
        x=x, y=y,
        w=w, h=h,
        measured_w=measured_w,
        measured_h=measured_h,
        properties=props,
        z_order=_opt_dim(spec.get("zOrder")),
    )


def _opt_dim(v: Any) -> int | None:
    if v is None or v == "":
        return None
    try:
        i = int(v)
    except (TypeError, ValueError):
        raise ValueError(f"Dimension must be an integer, got {v!r}")
    return i if i > 0 else None

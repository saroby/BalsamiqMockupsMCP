"""Unit tests for the controls registry and spec normaliser."""

from __future__ import annotations

import pytest

from controls import (
    NormalizedControl,
    get_control_type,
    known_types,
    normalize_spec,
)


def test_registry_has_verified_types():
    types = set(known_types())
    # A handful of types we know exist from real BMPR samples.
    must_include = {"Button", "Label", "TextInput", "TitleWindow",
                    "BlockOfText", "List", "Icon", "ButtonBar",
                    "CheckBoxGroup", "Image", "VRule",
                    "HorizontalScrollBar"}
    missing = must_include - types
    assert not missing, f"Missing verified types: {missing}"


def test_unknown_type_raises_with_suggestion():
    with pytest.raises(ValueError, match=r"Unknown control type"):
        get_control_type("Buttone")  # typo near 'Button'


def test_unknown_type_suggests_similar():
    with pytest.raises(ValueError) as excinfo:
        get_control_type("Buton")
    assert "Button" in str(excinfo.value)


def test_normalize_minimal_spec():
    n = normalize_spec({"type": "Button", "x": 10, "y": 20})
    assert isinstance(n, NormalizedControl)
    assert n.type_id == "Button"
    assert n.x == 10 and n.y == 20
    assert n.w is None and n.h is None
    # Falls back to type defaults
    assert n.measured_w == 65 and n.measured_h == 27


def test_normalize_text_shortcut_folds_into_properties():
    n = normalize_spec({"type": "Label", "x": 0, "y": 0, "text": "Hi"})
    assert n.properties == {"text": "Hi"}


def test_normalize_width_overrides_default_measured():
    n = normalize_spec({"type": "Button", "x": 0, "y": 0, "width": 200, "height": 50})
    assert n.w == 200 and n.h == 50
    assert n.measured_w == 200 and n.measured_h == 50


def test_normalize_explicit_properties_wins_over_shortcut():
    spec = {"type": "Label", "x": 0, "y": 0, "text": "shortcut",
            "properties": {"text": "explicit"}}
    n = normalize_spec(spec)
    assert n.properties["text"] == "explicit"


def test_normalize_missing_type_raises():
    with pytest.raises(ValueError, match=r"missing required field 'type'"):
        normalize_spec({"x": 0, "y": 0})


def test_normalize_accepts_typeID_alias():
    n = normalize_spec({"typeID": "Button", "x": 5, "y": 5})
    assert n.type_id == "Button"


def test_normalize_invalid_coordinate_raises():
    with pytest.raises(ValueError, match=r"non-integer x/y"):
        normalize_spec({"type": "Button", "x": "abc", "y": 0})


def test_normalize_zero_or_negative_width_means_auto():
    # 0 or negative dims = auto-size (None passed to builder)
    n = normalize_spec({"type": "Button", "x": 0, "y": 0, "width": 0})
    assert n.w is None
    n2 = normalize_spec({"type": "Button", "x": 0, "y": 0, "width": -1})
    assert n2.w is None

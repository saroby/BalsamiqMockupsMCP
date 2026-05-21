"""Tests for the IPhoneXScreen layout helper."""

from __future__ import annotations

from layout import IPHONE_X_SAFE_AREA, IPhoneXScreen


def test_default_frame_origin_and_size():
    s = IPhoneXScreen()
    assert s.frame_origin == (40, 40)
    assert s.frame_w == 436 and s.frame_h == 867


def test_usable_dimensions_match_calibration():
    s = IPhoneXScreen()
    # 436 - 29 - 29, 867 - 90 - 62
    assert s.width == 378
    assert s.height == 715


def test_safe_area_constants_are_locked():
    # Guard against accidental edits to measured values.
    assert IPHONE_X_SAFE_AREA.top == 90
    assert IPHONE_X_SAFE_AREA.bottom == 62
    assert IPHONE_X_SAFE_AREA.left == 29
    assert IPHONE_X_SAFE_AREA.right == 29


def test_top_left_is_safe_area_origin():
    s = IPhoneXScreen(frame_origin=(40, 40))
    assert s.top_left(0, 0) == (69, 130)   # 40+29, 40+90


def test_top_right_translates_from_right_edge():
    s = IPhoneXScreen(frame_origin=(40, 40))
    # right edge of safe area: 40 + 29 + 378 = 447
    assert s.top_right(0, 0) == (447, 130)
    assert s.top_right(30, 5) == (417, 135)


def test_bottom_left_translates_from_bottom_edge():
    s = IPhoneXScreen()
    # bottom edge: 40 + 90 + 715 = 845
    assert s.bottom_left(0, 0) == (69, 845)
    assert s.bottom_left(10, 80) == (79, 765)


def test_bottom_right():
    s = IPhoneXScreen()
    assert s.bottom_right(0, 0) == (447, 845)


def test_center_horizontally_centres_box():
    s = IPhoneXScreen()
    cx, cy = s.center(100, 50, y_offset=200)
    # screen width=378, so (378-100)/2 = 139 → origin 69+139 = 208
    assert cx == 208
    # y_offset=200 from safe-area top (130)
    assert cy == 130 + 200


def test_frame_control_uses_iphone_typeID_and_correct_size():
    s = IPhoneXScreen(frame_origin=(40, 40))
    f = s.frame()
    assert f["type"] == "iPhone"
    assert f["x"] == 40 and f["y"] == 40
    assert f["width"] == 436 and f["height"] == 867


def test_label_builder_handles_optional_bold_and_color():
    spec = IPhoneXScreen.label("Hi", at=(10, 20))
    assert spec == {"type": "Label", "x": 10, "y": 20, "text": "Hi"}

    spec2 = IPhoneXScreen.label("Hi", at=(10, 20), bold=True, color="16711680")
    assert spec2["bold"] == "true"
    assert spec2["color"] == "16711680"


def test_icon_builder_nests_icon_dict_properly():
    spec = IPhoneXScreen.icon("bell-solid", at=(0, 0))
    assert spec["type"] == "Icon"
    assert spec["properties"]["icon"]["ID"] == "bell-solid"
    assert spec["properties"]["icon"]["size"] == "medium"


def test_build_returns_frame_first_then_children():
    s = IPhoneXScreen()
    out = s.build(
        s.label("a", at=s.top_left(0, 0)),
        s.label("b", at=s.top_left(0, 30)),
    )
    assert len(out) == 3
    assert out[0]["type"] == "iPhone"
    assert out[1]["text"] == "a"
    assert out[2]["text"] == "b"


def test_custom_frame_origin_propagates():
    s = IPhoneXScreen(frame_origin=(200, 300))
    # 200+29, 300+90
    assert s.top_left(0, 0) == (229, 390)
    f = s.frame()
    assert f["x"] == 200 and f["y"] == 300

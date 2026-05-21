"""Smoke tests for the MCP tool functions (without going through stdio)."""

from __future__ import annotations

import pytest

import main


@pytest.fixture
def bmpr_path(tmp_path):
    return str(tmp_path / "test.bmpr")


def test_create_mockup_success(bmpr_path):
    result = main.create_mockup(
        file_path=bmpr_path,
        project_name="Test Project",
        wireframe_name="Screen 1",
        controls=[
            {"type": "Button", "x": 10, "y": 20, "text": "Go"},
            {"type": "Label", "x": 10, "y": 60, "text": "Hello"},
        ],
    )
    assert result["status"] == "success"
    assert result["control_count"] == 2
    assert result["wireframe_name"] == "Screen 1"


def test_create_mockup_unknown_type_returns_error(bmpr_path):
    result = main.create_mockup(
        file_path=bmpr_path,
        controls=[{"type": "NotARealType", "x": 0, "y": 0}],
    )
    assert result["status"] == "error"
    assert "NotARealType" in result["error"]


def test_list_wireframes_after_create(bmpr_path):
    main.create_mockup(file_path=bmpr_path, wireframe_name="A", controls=[])
    out = main.list_wireframes(file_path=bmpr_path)
    assert out["status"] == "success"
    assert len(out["wireframes"]) == 1
    assert out["wireframes"][0]["name"] == "A"


def test_list_wireframes_missing_file(bmpr_path):
    out = main.list_wireframes(file_path=bmpr_path)
    assert out["status"] == "error"


def test_add_control_appends(bmpr_path):
    main.create_mockup(
        file_path=bmpr_path,
        wireframe_name="Home",
        controls=[{"type": "Button", "x": 0, "y": 0}],
    )
    out = main.add_control_to_wireframe(
        file_path=bmpr_path,
        wireframe_name="Home",
        control={"type": "Label", "x": 0, "y": 50, "text": "added"},
    )
    assert out["status"] == "success"
    assert out["control_id"] == "1"  # incremented from "0"

    listed = main.list_wireframes(file_path=bmpr_path)
    assert listed["wireframes"][0]["control_count"] == 2


def test_add_control_to_missing_wireframe_errors(bmpr_path):
    main.create_mockup(file_path=bmpr_path, wireframe_name="X", controls=[])
    out = main.add_control_to_wireframe(
        file_path=bmpr_path,
        wireframe_name="Nope",
        control={"type": "Button", "x": 0, "y": 0},
    )
    assert out["status"] == "error"
    assert "Nope" in out["error"]


def test_update_mockup_replaces_controls(bmpr_path):
    main.create_mockup(
        file_path=bmpr_path,
        wireframe_name="Home",
        controls=[
            {"type": "Button", "x": 0, "y": 0},
            {"type": "Button", "x": 0, "y": 50},
        ],
    )
    out = main.update_mockup(
        file_path=bmpr_path,
        wireframe_name="Home",
        controls=[{"type": "Label", "x": 5, "y": 5, "text": "only one"}],
    )
    assert out["status"] == "success"
    assert out["control_count"] == 1

    listed = main.list_wireframes(file_path=bmpr_path)
    assert listed["wireframes"][0]["control_count"] == 1


def test_update_mockup_creates_wireframe_if_missing(bmpr_path):
    main.create_mockup(file_path=bmpr_path, wireframe_name="First", controls=[])
    out = main.update_mockup(
        file_path=bmpr_path,
        wireframe_name="NewlyCreated",
        controls=[{"type": "Label", "x": 0, "y": 0}],
    )
    assert out["status"] == "success"

    listed = main.list_wireframes(file_path=bmpr_path)
    names = {wf["name"] for wf in listed["wireframes"]}
    assert names == {"First", "NewlyCreated"}


def test_list_control_types_returns_all():
    out = main.list_control_types()
    assert out["status"] == "success"
    assert out["count"] >= 30
    button = next(t for t in out["types"] if t["type"] == "Button")
    assert button["default_width"] > 0

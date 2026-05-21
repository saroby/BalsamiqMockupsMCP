"""Unit tests for BMPRBuilder — SQLite shape, control invariants,
save/load roundtrip."""

from __future__ import annotations

import json
import sqlite3

import pytest

from bmpr_builder import BMPRBuilder
from schema import MAIN_BRANCH_ID


@pytest.fixture
def out_path(tmp_path):
    return tmp_path / "test.bmpr"


def test_save_creates_required_tables(out_path):
    b = BMPRBuilder(out_path)
    b.create_empty_project("test")
    b.create_wireframe("Screen 1")
    b.save()

    conn = sqlite3.connect(out_path)
    try:
        tables = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )}
    finally:
        conn.close()
    assert {"INFO", "RESOURCES", "BRANCHES", "THUMBNAILS",
            "USERS", "COMMENTS"} <= tables


def test_save_writes_required_info_rows(out_path):
    b = BMPRBuilder(out_path)
    b.create_empty_project("Demo")
    b.save()
    conn = sqlite3.connect(out_path)
    try:
        info = dict(conn.execute("SELECT NAME, VALUE FROM INFO"))
    finally:
        conn.close()
    assert info["SchemaVersion"] == "2.0"
    assert info["ArchiveFormat"] == "bmpr"
    archive_attrs = json.loads(info["ArchiveAttributes"])
    assert archive_attrs["name"] == "Demo"


def test_save_creates_master_branch(out_path):
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    b.save()
    conn = sqlite3.connect(out_path)
    try:
        rows = conn.execute("SELECT ID, ATTRIBUTES FROM BRANCHES").fetchall()
    finally:
        conn.close()
    assert len(rows) == 1
    assert rows[0][0] == MAIN_BRANCH_ID
    attrs = json.loads(rows[0][1])
    assert "skinName" in attrs  # sketch / mockup / wireframe


def test_control_geometry_is_stringified(out_path):
    """Critical invariant: Balsamiq drops controls with numeric coords."""
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    wf = b.create_wireframe("S")
    b.add_control(wf, "Button", x=100, y=200, w=120, h=44)
    b.save()

    conn = sqlite3.connect(out_path)
    try:
        (data_json,) = conn.execute("SELECT DATA FROM RESOURCES").fetchone()
    finally:
        conn.close()
    control = json.loads(data_json)["mockup"]["controls"]["control"][0]
    for key in ("x", "y", "w", "h", "measuredW", "measuredH", "zOrder"):
        assert isinstance(control[key], str), \
            f"{key}={control[key]!r} must be a string, got {type(control[key]).__name__}"


def test_control_omits_locked_and_isInGroup(out_path):
    """TRD said these were required; real Balsamiq files don't have them."""
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    wf = b.create_wireframe("S")
    b.add_control(wf, "Button", x=0, y=0)
    b.save()
    conn = sqlite3.connect(out_path)
    try:
        (data_json,) = conn.execute("SELECT DATA FROM RESOURCES").fetchone()
    finally:
        conn.close()
    control = json.loads(data_json)["mockup"]["controls"]["control"][0]
    assert "locked" not in control
    assert "isInGroup" not in control


def test_mockup_data_has_required_top_level_keys(out_path):
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    b.create_wireframe("S")
    b.save()
    conn = sqlite3.connect(out_path)
    try:
        (data_json,) = conn.execute("SELECT DATA FROM RESOURCES").fetchone()
    finally:
        conn.close()
    mk = json.loads(data_json)["mockup"]
    # Balsamiq refuses to open if these are missing
    for key in ("controls", "attributes", "branchID", "resourceID",
                "version", "mockupW", "mockupH"):
        assert key in mk, f"mockup missing required key: {key}"
    assert mk["version"] == "1.0"
    assert mk["branchID"] == MAIN_BRANCH_ID


def test_wireframe_name_stored_in_resources_attributes(out_path):
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    b.create_wireframe("Login")
    b.save()
    conn = sqlite3.connect(out_path)
    try:
        (attrs_json,) = conn.execute("SELECT ATTRIBUTES FROM RESOURCES").fetchone()
    finally:
        conn.close()
    attrs = json.loads(attrs_json)
    assert attrs["name"] == "Login"
    assert attrs["kind"] == "mockup"


def test_save_load_roundtrip(out_path):
    b1 = BMPRBuilder(out_path)
    b1.create_empty_project("Round")
    wf = b1.create_wireframe("Home")
    b1.add_control(wf, "Button", x=10, y=20, w=100, h=30,
                   properties={"text": "OK"})
    b1.add_control(wf, "Label", x=10, y=60, properties={"text": "Hello"})
    b1.save()

    b2 = BMPRBuilder.load(out_path)
    assert b2._project_name == "Round"
    wfs = b2.list_wireframes()
    assert len(wfs) == 1
    assert wfs[0]["name"] == "Home"
    assert wfs[0]["control_count"] == 2

    loaded_wf = b2.get_wireframe("Home")
    assert loaded_wf.controls[0]["typeID"] == "Button"
    assert loaded_wf.controls[0]["properties"]["text"] == "OK"


def test_duplicate_wireframe_name_raises(out_path):
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    b.create_wireframe("Same")
    with pytest.raises(ValueError, match=r"already exists"):
        b.create_wireframe("Same")


def test_add_control_returns_incrementing_ids(out_path):
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    wf = b.create_wireframe("S")
    ids = [b.add_control(wf, "Button", x=0, y=i * 30) for i in range(3)]
    assert ids == ["0", "1", "2"]


def test_replace_controls_resets_id_counter(out_path):
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    b.create_wireframe("S")
    b.add_control("S", "Button", x=0, y=0)
    b.add_control("S", "Button", x=0, y=30)
    b.replace_controls("S", [{"typeID": "Label", "x": 5, "y": 5}])
    state = b.get_wireframe("S")
    assert len(state.controls) == 1
    assert state.controls[0]["ID"] == "0"
    assert state.controls[0]["typeID"] == "Label"


def test_w_and_h_omitted_when_not_specified(out_path):
    """Real Balsamiq files only include w/h when explicitly sized."""
    b = BMPRBuilder(out_path)
    b.create_empty_project()
    wf = b.create_wireframe("S")
    b.add_control(wf, "Label", x=0, y=0)  # no w/h
    b.save()
    conn = sqlite3.connect(out_path)
    try:
        (data_json,) = conn.execute("SELECT DATA FROM RESOURCES").fetchone()
    finally:
        conn.close()
    control = json.loads(data_json)["mockup"]["controls"]["control"][0]
    assert "w" not in control
    assert "h" not in control
    # measuredW / measuredH are still required
    assert "measuredW" in control
    assert "measuredH" in control

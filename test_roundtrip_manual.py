"""End-to-end roundtrip test: create → load → modify → save → load again.

Verifies the BMPR is preserved through MCP-flavoured edits, and produces
a file users can open in Balsamiq to manually confirm reload behaviour.

    uv run python test_roundtrip_manual.py
    open roundtrip.bmpr
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import main

OUTPUT = Path(__file__).resolve().parent / "roundtrip.bmpr"


def assert_eq(name, actual, expected):
    if actual != expected:
        print(f"  FAIL  {name}: expected {expected!r}, got {actual!r}")
        sys.exit(1)
    print(f"  OK    {name} = {actual!r}")


def main_flow() -> int:
    print("Step 1: create_mockup")
    r = main.create_mockup(
        file_path=str(OUTPUT),
        project_name="Roundtrip Demo",
        wireframe_name="Home",
        controls=[
            {"type": "TitleWindow", "x": 40, "y": 40, "width": 500, "height": 400},
            {"type": "Title", "x": 80, "y": 100, "text": "Original Title"},
            {"type": "Button", "x": 80, "y": 200, "text": "Initial Button"},
        ],
    )
    assert_eq("create.status", r["status"], "success")
    assert_eq("create.control_count", r["control_count"], 3)

    print("\nStep 2: add_control_to_wireframe (append #4)")
    r = main.add_control_to_wireframe(
        file_path=str(OUTPUT),
        wireframe_name="Home",
        control={"type": "Label", "x": 80, "y": 250, "text": "Added via MCP append"},
    )
    assert_eq("add.status", r["status"], "success")
    assert_eq("add.control_id", r["control_id"], "3")

    print("\nStep 3: update_mockup (replace all)")
    r = main.update_mockup(
        file_path=str(OUTPUT),
        wireframe_name="Home",
        controls=[
            {"type": "TitleWindow", "x": 40, "y": 40, "width": 500, "height": 400},
            {"type": "Title", "x": 80, "y": 100, "text": "Updated Title"},
            {"type": "Label", "x": 80, "y": 160, "text": "Replaced contents"},
            {"type": "Button", "x": 80, "y": 220, "text": "New Button"},
            {"type": "Button", "x": 200, "y": 220, "text": "Cancel"},
        ],
    )
    assert_eq("update.status", r["status"], "success")
    assert_eq("update.control_count", r["control_count"], 5)

    print("\nStep 4: add a second wireframe")
    r = main.update_mockup(
        file_path=str(OUTPUT),
        wireframe_name="Settings",
        controls=[
            {"type": "TitleWindow", "x": 40, "y": 40, "width": 500, "height": 300},
            {"type": "Label", "x": 80, "y": 100, "text": "Settings page"},
            {"type": "CheckBoxGroup", "x": 80, "y": 140, "width": 200, "height": 80,
             "text": "[x] Enable notifications\n[ ] Dark mode\n[x] Auto-save"},
        ],
    )
    assert_eq("settings.status", r["status"], "success")

    print("\nStep 5: list_wireframes")
    r = main.list_wireframes(file_path=str(OUTPUT))
    assert_eq("list.status", r["status"], "success")
    assert_eq("list.wireframes_count", len(r["wireframes"]), 2)
    names = {wf["name"] for wf in r["wireframes"]}
    assert_eq("list.names", names, {"Home", "Settings"})

    print("\nStep 6: SQLite structure verification")
    _verify_structure(OUTPUT)

    print(f"\nFinal file: {OUTPUT}  ({OUTPUT.stat().st_size} bytes)")
    print(f"\nManual verification:")
    print(f"  open {OUTPUT}")
    print("  - Sidebar should show 'Home' and 'Settings' wireframes")
    print("  - Home should have: TitleWindow, 'Updated Title', label, 2 buttons")
    print("  - Settings should have: TitleWindow, label, checkbox group")
    print()
    print("  Then in another terminal, modify the file via MCP and use")
    print("  Balsamiq's File > Reload from Disk to confirm changes appear.")
    return 0


def _verify_structure(path: Path) -> None:
    conn = sqlite3.connect(path)
    try:
        cur = conn.cursor()
        assert cur.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

        info = dict(cur.execute("SELECT NAME, VALUE FROM INFO"))
        assert_eq("SchemaVersion", info["SchemaVersion"], "2.0")
        assert_eq("ArchiveFormat", info["ArchiveFormat"], "bmpr")

        branches = [r[0] for r in cur.execute("SELECT ID FROM BRANCHES")]
        assert_eq("Master branch present", "Master" in branches, True)

        # Every RESOURCES row must have valid mockup JSON with required keys
        for rid, attrs_json, data_json in cur.execute(
            "SELECT ID, ATTRIBUTES, DATA FROM RESOURCES"
        ):
            attrs = json.loads(attrs_json)
            assert attrs.get("kind") == "mockup", f"{rid} kind={attrs.get('kind')}"
            mk = json.loads(data_json)["mockup"]
            for required in ("controls", "branchID", "resourceID",
                             "version", "mockupW", "mockupH"):
                assert required in mk, f"{rid} missing {required}"
            for c in mk["controls"]["control"]:
                for sk in ("x", "y", "measuredW", "measuredH", "zOrder"):
                    assert isinstance(c.get(sk), str), \
                        f"control {c.get('ID')} {sk}={c.get(sk)!r} not string"
                assert "locked" not in c
                assert "isInGroup" not in c
        print("  OK    All RESOURCES validated structurally")
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main_flow())

"""Manual verification — build a representative mockup and open it in
Balsamiq Wireframes.

    uv run python test_bmpr_manual.py
    open login_form.bmpr
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from bmpr_builder import BMPRBuilder
from controls import normalize_spec

OUTPUT = Path(__file__).resolve().parent / "login_form.bmpr"


LOGIN_FORM = [
    {"type": "TitleWindow", "x": 40,  "y": 40,  "width": 420, "height": 380},
    {"type": "Title",       "x": 80,  "y": 100, "text": "Welcome back"},
    {"type": "Label",       "x": 80,  "y": 150, "text": "Email"},
    {"type": "TextInput",   "x": 80,  "y": 175, "width": 340, "height": 32},
    {"type": "Label",       "x": 80,  "y": 220, "text": "Password"},
    {"type": "TextInput",   "x": 80,  "y": 245, "width": 340, "height": 32},
    {"type": "Label",       "x": 320, "y": 250, "text": "Forgot?"},
    {"type": "Button",      "x": 80,  "y": 330, "width": 340, "height": 40,
     "text": "Sign in"},
    {"type": "Label",       "x": 80,  "y": 390, "width": 340,
     "text": "Don't have an account? Sign up"},
]


def build() -> Path:
    b = BMPRBuilder(OUTPUT)
    b.create_empty_project("Manual smoke test")
    wf = b.create_wireframe("Login")
    for spec in LOGIN_FORM:
        n = normalize_spec(spec)
        b.add_control(
            wf, n.type_id,
            x=n.x, y=n.y, w=n.w, h=n.h,
            measured_w=n.measured_w, measured_h=n.measured_h,
            properties=n.properties, z_order=n.z_order,
        )

    second = b.create_wireframe("Empty")
    b.add_control(second, "Label", x=100, y=100,
                  measured_w=200, measured_h=24,
                  properties={"text": "Second wireframe"})

    return b.save()


def verify_sqlite_integrity(path: Path) -> None:
    conn = sqlite3.connect(path)
    try:
        cur = conn.cursor()
        assert cur.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

        tables = {r[0] for r in cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )}
        required = {"INFO", "RESOURCES", "BRANCHES", "THUMBNAILS", "USERS", "COMMENTS"}
        missing = required - tables
        assert not missing, f"Missing required tables: {missing}"

        info = dict(cur.execute("SELECT NAME, VALUE FROM INFO"))
        assert info.get("SchemaVersion") == "2.0"
        assert info.get("ArchiveFormat") == "bmpr"
        assert "ArchiveAttributes" in info

        branches = cur.execute("SELECT ID FROM BRANCHES").fetchall()
        assert ("Master",) in branches, f"Master branch missing, got {branches}"

        mockup_count = sum(
            1 for (attrs,) in cur.execute("SELECT ATTRIBUTES FROM RESOURCES")
            if '"kind": "mockup"' in attrs or '"kind":"mockup"' in attrs
        )
        assert mockup_count == 2, f"Expected 2 wireframes, got {mockup_count}"
    finally:
        conn.close()


def main() -> int:
    path = build()
    print(f"Wrote {path} ({path.stat().st_size} bytes)")
    verify_sqlite_integrity(path)
    print("SQLite structure: OK")
    print(f"\n  open {path}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

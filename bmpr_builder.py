"""BMPR 2.0 file writer — based on real Balsamiq output, not the TRD.

Critical invariants enforced here:
  * Control geometry values (x, y, w, h, measuredW, measuredH, zOrder)
    are always stringified. Balsamiq silently drops controls with
    numeric coordinates.
  * `measuredW`/`measuredH` are required on every control and represent
    the auto-computed default size.
  * `w`/`h` are optional — when omitted Balsamiq auto-sizes from measured*.
  * NO `locked` or `isInGroup` keys — real Balsamiq files do not include
    them and the TRD spec was wrong on this point.
  * Wireframe metadata (name, kind) lives in RESOURCES.ATTRIBUTES, NOT
    in dedicated columns.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from schema import (
    ALL_SCHEMAS,
    DEFAULT_BRANCH_ATTRIBUTES,
    MAIN_BRANCH_ID,
    default_info_rows,
    default_resource_attributes,
)

_STRING_GEOMETRY_KEYS = ("x", "y", "w", "h", "measuredW", "measuredH", "zOrder")


@dataclass
class WireframeState:
    resource_id: str
    name: str
    order: float = 1000000.0
    controls: list[dict[str, Any]] = field(default_factory=list)
    next_control_id: int = 0

    def allocate_control_id(self) -> str:
        cid = str(self.next_control_id)
        self.next_control_id += 1
        return cid


class BMPRBuilder:
    """Creates and mutates BMPR 2.0 files."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path).resolve()
        self._wireframes: dict[str, WireframeState] = {}
        self._wireframes_by_name: dict[str, str] = {}
        self._project_name: str = "Balsamiq Project"

    # ------------------------------------------------------------------
    # Project lifecycle
    # ------------------------------------------------------------------

    def create_empty_project(self, project_name: str = "Balsamiq Project") -> None:
        self._project_name = project_name
        self._wireframes.clear()
        self._wireframes_by_name.clear()

    def create_wireframe(self, name: str) -> str:
        if name in self._wireframes_by_name:
            raise ValueError(f"Wireframe '{name}' already exists")
        resource_id = str(uuid.uuid4()).upper()
        order = 1000000.0 + len(self._wireframes) * 10.0
        state = WireframeState(resource_id=resource_id, name=name, order=order)
        self._wireframes[resource_id] = state
        self._wireframes_by_name[name] = resource_id
        return resource_id

    def get_wireframe(self, name: str) -> WireframeState:
        rid = self._wireframes_by_name.get(name)
        if rid is None:
            raise KeyError(f"Wireframe '{name}' not found")
        return self._wireframes[rid]

    def list_wireframes(self) -> list[dict[str, Any]]:
        return [
            {
                "name": wf.name,
                "control_count": len(wf.controls),
                "resource_id": wf.resource_id,
            }
            for wf in self._wireframes.values()
        ]

    # ------------------------------------------------------------------
    # Control manipulation
    # ------------------------------------------------------------------

    def add_control(
        self,
        wireframe: str | WireframeState,
        type_id: str,
        *,
        x: int,
        y: int,
        w: int | None = None,
        h: int | None = None,
        z_order: int | None = None,
        properties: dict[str, Any] | None = None,
        measured_w: int | None = None,
        measured_h: int | None = None,
    ) -> str:
        """Append a control. Returns its ID.

        `w`/`h` may be omitted (auto-size to measured dims).
        `measured_w`/`measured_h` default to w/h or sensible fallbacks.
        """
        state = self._resolve_wireframe(wireframe)
        cid = state.allocate_control_id()
        z = z_order if z_order is not None else len(state.controls)

        mw = measured_w if measured_w is not None else (w if w else 100)
        mh = measured_h if measured_h is not None else (h if h else 24)

        control: dict[str, Any] = {
            "ID": cid,
            "typeID": type_id,
            "zOrder": str(z),
            "measuredW": str(mw),
            "measuredH": str(mh),
            "x": str(x),
            "y": str(y),
        }
        if w is not None:
            control["w"] = str(w)
        if h is not None:
            control["h"] = str(h)
        if properties:
            control["properties"] = dict(properties)

        # Defensive: enforce string geometry across the board.
        for key in _STRING_GEOMETRY_KEYS:
            if key in control:
                control[key] = str(control[key])

        state.controls.append(control)
        return cid

    def replace_controls(
        self, wireframe: str | WireframeState, controls: list[dict[str, Any]]
    ) -> None:
        state = self._resolve_wireframe(wireframe)
        state.controls.clear()
        state.next_control_id = 0
        for c in controls:
            self.add_control(
                state,
                c["typeID"],
                x=int(c.get("x", 0)),
                y=int(c.get("y", 0)),
                w=_opt_int(c.get("w")),
                h=_opt_int(c.get("h")),
                z_order=_opt_int(c.get("zOrder")),
                properties=c.get("properties"),
                measured_w=_opt_int(c.get("measuredW")),
                measured_h=_opt_int(c.get("measuredH")),
            )

    def _resolve_wireframe(
        self, wireframe: str | WireframeState
    ) -> WireframeState:
        if isinstance(wireframe, WireframeState):
            return wireframe
        if wireframe in self._wireframes:
            return self._wireframes[wireframe]
        return self.get_wireframe(wireframe)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def save(self) -> Path:
        if self.file_path.exists():
            self.file_path.unlink()
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(self.file_path)
        try:
            cur = conn.cursor()
            for sql in ALL_SCHEMAS:
                cur.execute(sql)

            cur.executemany(
                "INSERT INTO INFO (NAME, VALUE) VALUES (?, ?)",
                default_info_rows(self._project_name),
            )

            cur.execute(
                "INSERT INTO BRANCHES (ID, ATTRIBUTES) VALUES (?, ?)",
                (MAIN_BRANCH_ID, json.dumps(DEFAULT_BRANCH_ATTRIBUTES)),
            )

            for wf in self._wireframes.values():
                attrs = default_resource_attributes(wf.name, wf.order)
                cur.execute(
                    "INSERT INTO RESOURCES (ID, BRANCHID, ATTRIBUTES, DATA)"
                    " VALUES (?, ?, ?, ?)",
                    (
                        wf.resource_id,
                        MAIN_BRANCH_ID,
                        json.dumps(attrs),
                        json.dumps(_wireframe_data(wf)),
                    ),
                )

            conn.commit()
        finally:
            conn.close()
        return self.file_path

    @classmethod
    def load(cls, file_path: str | Path) -> "BMPRBuilder":
        path = Path(file_path).resolve()
        if not path.exists():
            raise FileNotFoundError(path)

        builder = cls(path)
        conn = sqlite3.connect(path)
        try:
            cur = conn.cursor()
            info = dict(cur.execute("SELECT NAME, VALUE FROM INFO"))
            try:
                builder._project_name = json.loads(
                    info.get("ArchiveAttributes", "{}")
                ).get("name", "Balsamiq Project")
            except json.JSONDecodeError:
                pass

            for rid, attrs_json, data_json in cur.execute(
                "SELECT ID, ATTRIBUTES, DATA FROM RESOURCES"
            ):
                attrs = json.loads(attrs_json or "{}")
                if attrs.get("kind") != "mockup":
                    continue
                name = attrs.get("name", "Unnamed")
                state = WireframeState(
                    resource_id=rid,
                    name=name,
                    order=attrs.get("order", 1000000.0),
                )
                data = json.loads(data_json or "{}")
                raw = (
                    data.get("mockup", {}).get("controls", {}).get("control", [])
                )
                state.controls = list(raw)
                state.next_control_id = (
                    max((int(c["ID"]) for c in state.controls), default=-1) + 1
                )
                builder._wireframes[rid] = state
                builder._wireframes_by_name[name] = rid
        finally:
            conn.close()
        return builder


def _opt_int(v: Any) -> int | None:
    if v is None or v == "":
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _wireframe_data(wf: WireframeState) -> dict[str, Any]:
    return {
        "mockup": {
            "controls": {
                "control": list(wf.controls),
            },
            "attributes": {
                "name": wf.name,
                "order": wf.order,
                "parentID": None,
                "notes": "",
            },
            "branchID": MAIN_BRANCH_ID,
            "resourceID": wf.resource_id,
            "mockupW": "1024",
            "mockupH": "768",
            "measuredW": "1024",
            "measuredH": "768",
            "version": "1.0",
        }
    }

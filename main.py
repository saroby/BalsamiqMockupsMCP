"""FastMCP server exposing BMPR mockup generation to Claude.

Run via stdio (default for Claude Desktop / Claude Code)::

    uv run python main.py

Tools exposed:
  * create_mockup            — build a new .bmpr from scratch
  * update_mockup            — replace all controls on one wireframe
  * list_wireframes          — enumerate wireframes in an existing file
  * add_control_to_wireframe — append one control to a wireframe
  * list_control_types       — discover available typeIDs (for the LLM)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from bmpr_builder import BMPRBuilder
from controls import get_control_type, known_types, normalize_spec

mcp = FastMCP("balsamiq-mockups")


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def _resolve_path(file_path: str) -> Path:
    """Expand ~ and make absolute, but stay within filesystem rules."""
    p = Path(file_path).expanduser()
    if not p.is_absolute():
        p = (Path.cwd() / p).resolve()
    return p


def _apply_controls(
    builder: BMPRBuilder, wireframe_name: str, controls: list[dict[str, Any]],
) -> int:
    wf = builder.get_wireframe(wireframe_name)
    count = 0
    for spec in controls:
        n = normalize_spec(spec)
        builder.add_control(
            wf, n.type_id,
            x=n.x, y=n.y, w=n.w, h=n.h,
            measured_w=n.measured_w, measured_h=n.measured_h,
            properties=n.properties, z_order=n.z_order,
        )
        count += 1
    return count


# ---------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------

@mcp.tool(
    description=(
        "Create a new Balsamiq .bmpr mockup file. Pass a list of controls "
        "where each entry is {type, x, y, width?, height?, text?, properties?}. "
        "Use list_control_types to see available types."
    ),
)
def create_mockup(
    file_path: str,
    project_name: str = "Balsamiq Project",
    wireframe_name: str = "Wireframe 1",
    controls: list[dict[str, Any]] | None = None,
    description: str = "",
) -> dict[str, Any]:
    """Create a brand-new BMPR file. Overwrites if it exists."""
    try:
        path = _resolve_path(file_path)
        builder = BMPRBuilder(path)
        builder.create_empty_project(project_name)
        builder.create_wireframe(wireframe_name)
        n_added = _apply_controls(builder, wireframe_name, controls or [])
        saved = builder.save()
        return {
            "status": "success",
            "file_path": str(saved),
            "wireframe_name": wireframe_name,
            "control_count": n_added,
            "next_step": (
                "Open the file in Balsamiq Wireframes "
                "(or File > Reload from Disk if already open)."
            ),
        }
    except Exception as e:
        return {"status": "error", "error": str(e), "error_type": type(e).__name__}


@mcp.tool(
    description=(
        "Replace all controls on one wireframe in an existing .bmpr file. "
        "Creates the wireframe if it doesn't exist."
    ),
)
def update_mockup(
    file_path: str,
    wireframe_name: str,
    controls: list[dict[str, Any]],
) -> dict[str, Any]:
    try:
        path = _resolve_path(file_path)
        if not path.exists():
            return {
                "status": "error",
                "error": f"File not found: {path}",
                "error_type": "FileNotFoundError",
            }
        builder = BMPRBuilder.load(path)
        if wireframe_name not in builder._wireframes_by_name:
            builder.create_wireframe(wireframe_name)
        # Clear existing controls then re-add via normalize_spec.
        wf = builder.get_wireframe(wireframe_name)
        wf.controls.clear()
        wf.next_control_id = 0
        n_added = _apply_controls(builder, wireframe_name, controls)
        saved = builder.save()
        return {
            "status": "success",
            "file_path": str(saved),
            "wireframe_name": wireframe_name,
            "control_count": n_added,
            "next_step": "In Balsamiq: File > Reload from Disk.",
        }
    except Exception as e:
        return {"status": "error", "error": str(e), "error_type": type(e).__name__}


@mcp.tool(description="Enumerate wireframes in an existing .bmpr file.")
def list_wireframes(file_path: str) -> dict[str, Any]:
    try:
        path = _resolve_path(file_path)
        if not path.exists():
            return {"status": "error", "error": f"File not found: {path}"}
        builder = BMPRBuilder.load(path)
        return {
            "status": "success",
            "file_path": str(path),
            "wireframes": builder.list_wireframes(),
        }
    except Exception as e:
        return {"status": "error", "error": str(e), "error_type": type(e).__name__}


@mcp.tool(
    description=(
        "Append a single control to an existing wireframe. Returns the new "
        "control's ID."
    ),
)
def add_control_to_wireframe(
    file_path: str,
    wireframe_name: str,
    control: dict[str, Any],
) -> dict[str, Any]:
    try:
        path = _resolve_path(file_path)
        if not path.exists():
            return {"status": "error", "error": f"File not found: {path}"}
        builder = BMPRBuilder.load(path)
        if wireframe_name not in builder._wireframes_by_name:
            return {
                "status": "error",
                "error": (
                    f"Wireframe '{wireframe_name}' not found. "
                    f"Available: {[wf['name'] for wf in builder.list_wireframes()]}"
                ),
            }
        n = normalize_spec(control)
        cid = builder.add_control(
            wireframe_name, n.type_id,
            x=n.x, y=n.y, w=n.w, h=n.h,
            measured_w=n.measured_w, measured_h=n.measured_h,
            properties=n.properties, z_order=n.z_order,
        )
        builder.save()
        return {
            "status": "success",
            "file_path": str(path),
            "control_id": cid,
            "control_type": n.type_id,
            "next_step": "In Balsamiq: File > Reload from Disk.",
        }
    except Exception as e:
        return {"status": "error", "error": str(e), "error_type": type(e).__name__}


@mcp.tool(
    description=(
        "List all Balsamiq control typeIDs this server can produce, with a "
        "short description of each."
    ),
)
def list_control_types() -> dict[str, Any]:
    types = []
    for name in known_types():
        ct = get_control_type(name)
        types.append({
            "type": ct.type_id,
            "default_width": ct.default_measured_w,
            "default_height": ct.default_measured_h,
            "description": ct.description,
        })
    return {"status": "success", "count": len(types), "types": types}


if __name__ == "__main__":
    mcp.run()

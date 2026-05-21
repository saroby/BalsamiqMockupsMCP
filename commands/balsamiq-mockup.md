---
name: balsamiq-mockup
description: Generate a Balsamiq Wireframes (.bmpr) mockup from a natural-language description
---

You are about to create a Balsamiq Wireframes mockup using the `balsamiq` MCP
server provided by this plugin.

User's request: $ARGUMENTS

## What to do

1. **Decide the output path.**
   - If the user named one, use it (expand `~`).
   - Otherwise default to `~/Desktop/mockup.bmpr` and tell the user where it
     will land before calling the tool.

2. **Pick the wireframes and controls.**
   - Read the request carefully. Break the UI into discrete screens
     (each one becomes a wireframe; the first screen is `Wireframe 1` by
     default).
   - For each screen, list the controls top-to-bottom. Choose types from
     `list_control_types` — never invent a `type`. If you're unsure which
     type fits, call `list_control_types` first.

3. **Lay it out.**
   - Coordinates are in pixels, top-left origin. A typical phone canvas
     is ~360×640; a desktop window is ~800×600.
   - Leave at least 16-24px between controls; align labels to a column.
   - Use `width`/`height` for primary surfaces (windows, buttons, inputs);
     omit them for short text so Balsamiq auto-sizes.

4. **Call the MCP tool.**
   - First screen → `create_mockup` with **named arguments**. The
     positional order is
     `(file_path, project_name?, wireframe_name?, controls?, description?)`,
     so always pass `wireframe_name=` and `controls=` by name — never
     positionally, or you'll silently put the wireframe name into the
     project name slot.
   - Subsequent screens or edits → `update_mockup(file_path=…,
     wireframe_name=…, controls=…)` to replace, or
     `add_control_to_wireframe(file_path=…, wireframe_name=…,
     control=…)` to append one.
   - All `controls` entries use the friendly `ControlSpec` shape:
     `{type, x, y, width?, height?, text?, properties?}`.

5. **Report back.**
   - Show the user the saved path and remind them: if Balsamiq is already
     open, use **File → Reload from Disk**. Otherwise just `open <path>`.

## Reference

For the full list of supported controls, layout conventions, and
type-specific quirks (List, ButtonBar, CheckBoxGroup, Icon, Arrow…), the
`balsamiq-design` skill in this plugin is automatically available — invoke
it (or read its SKILL.md) whenever the request needs more than basic
buttons and text.

If the user gave no description at all, ask one short clarifying question
about what screen they want before calling the tool.

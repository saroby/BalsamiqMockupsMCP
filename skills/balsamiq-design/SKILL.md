---
name: balsamiq-design
description: Use when designing or editing Balsamiq Wireframes (.bmpr) mockups via the balsamiq MCP server. Covers the 40 supported control types, the friendly ControlSpec shape, layout conventions, and per-type quirks (List/ButtonBar/CheckBoxGroup/Icon/Arrow). Invoke whenever the task involves create_mockup, update_mockup, add_control_to_wireframe, or any .bmpr file.
version: 0.1.0
---

# Balsamiq Design

Authoring guide for the `balsamiq` MCP server bundled with this plugin.
The server exposes five tools — `create_mockup`, `update_mockup`,
`list_wireframes`, `add_control_to_wireframe`, `list_control_types`. This
skill tells you **how to choose, position, and configure controls** so
the generated `.bmpr` opens cleanly in Balsamiq Wireframes.

## When to invoke

- The user asks for a mockup, wireframe, screen design, or `.bmpr` file.
- You're about to call any tool whose name starts with `create_mockup`,
  `update_mockup`, `add_control_…`, or `list_wireframes`.
- The user mentions Balsamiq by name.

## Core contract: ControlSpec

Every control passed to the MCP tools uses this friendly shape:

```jsonc
{
  "type": "Button",         // required — must be a known typeID
  "x": 100, "y": 200,       // required — integer pixels, top-left origin
  "width": 120,             // optional — omit for auto-size
  "height": 40,
  "text": "Submit",         // shortcut for properties.text
  "properties": { }         // optional — anything Balsamiq accepts
}
```

`x`, `y`, `width`, `height` are **integers** in the friendly form. The
builder stringifies them under the hood — never pass strings or floats.

### Shortcut keys that auto-fold into `properties`

`text`, `src`, `hint`, `state`, `align`, `value`, `color`,
`selectedIndex`, `groupName`, `url`, `size`, `bold`, `italic`,
`rowHeight`, `min`, `max`, `direction`, `borderStyle`, `multiline`,
`icon`, `tooltipDirection`, `stroke`, `curvature`.

If you set both `text` at the top level *and* `properties.text`, the
explicit `properties.text` wins. Top-level shortcuts only fill in keys
that `properties` hasn't already set.

## The 40 supported control types

Call `list_control_types` for the authoritative list with defaults. The
groupings below are for picking the right one:

| Group | Types |
|-------|-------|
| Containers | `TitleWindow`, `BrowserWindow`, `ModalScreen`, `Alert`, `Canvas`, `FieldSet` |
| Text | `Title`, `SubTitle`, `Label`, `LineOfText`, `BlockOfText`, `Paragraph`, `Link`, `StickyNote` |
| Inputs | `TextInput`, `TextArea`, `SearchBox`, `ComboBox`, `DateChooser`, `Calendar`, `CheckBoxGroup` |
| Buttons | `Button`, `RoundButton`, `CircleButton`, `MultilineButton`, `PointyButton`, `ButtonBar` |
| Lists / data | `List`, `SiteMap` |
| Indicators | `Tooltip`, `HorizontalScrollBar`, `VerticalScrollBar`, `VRule`, `Arrow`, `VCurly` |
| Media | `Icon`, `IconLabel`, `Image`, `VideoPlayer` |
| Devices | `iPhone` |

**Never invent a typeID.** Balsamiq silently refuses to render unknown
types. If the user wants something missing from the list (e.g. a real
table, a radio group, a tab bar), pick the closest available primitive
(`List` for tables, `CheckBoxGroup` for radios, `ButtonBar` for tabs)
and explain the compromise.

## Layout conventions

- **Canvas sizes**:
  - Generic phone: 360 × 640 — fine if you're laying out controls
    freely. **But the `iPhone` control type is 436 × 867** (it
    defaults to `model=IPhoneX`); place it at `(0,0)` and put other
    controls inside that rect.
  - Tablet: 768 × 1024
  - Desktop window: 800 × 600 (use a `TitleWindow` at 0,0 of that size)
- **Spacing**: leave 16-24 px between controls. Stick inputs in a
  visible column (e.g. all at x=80 with consistent width).
- **Z-order is auto-assigned** in the order you add controls. To stack
  things, add the background first.
- **Containers don't auto-parent children.** A `TitleWindow` at (40,40)
  size 400×300 is just visual chrome — child controls must be placed
  inside its rect manually.
- **Omit `width`/`height` for short text** (Title, Label, Link,
  LineOfText). Balsamiq sizes them to the string. Specify dimensions
  for inputs, buttons, lists, and any container.

## Type-specific behavior worth knowing

| Type | What to know |
|------|--------------|
| `Title` / `Label` / `BlockOfText` / `Paragraph` | Newlines in `text` become line breaks. |
| `List` | `text` is **newline-separated** items. One item per line. |
| `ComboBox` | `text` is the *currently displayed* value (visual only — no dropdown options exist in the file). |
| `ButtonBar` | `text` is **comma-separated** segment labels. `properties.selectedIndex` highlights one (0-based). |
| `CheckBoxGroup` | One item per line, each prefixed with `[ ]` (unchecked), `[x]` (checked), or `[-]` (indeterminate). Example: `"[x] Email\n[ ] SMS\n[-] Push"`. |
| `Icon` | `properties.icon = {"ID": "envelope-solid", "size": "medium"}`. Sizes: `tiny`, `small`, `medium`, `large`, `huge`. |
| `RoundButton` / `CircleButton` | Same `properties.icon` shape as `Icon`. `text` becomes the label below. |
| `Tooltip` | `properties.tooltipDirection` ∈ `N, NE, E, SE, S, SW, W, NW`. |
| `PointyButton` | `properties.direction` ∈ `left`, `right`. |
| `Arrow` | Needs `properties.p0`, `p1`, `p2` (control points like `"0,0"`), plus `stroke`, `curvature`. Skip arrows unless the user explicitly asks. |
| `Image` / `VideoPlayer` | `properties.src` is a URL or local path; Balsamiq shows a placeholder if missing. |
| `iPhone` | Phone chrome, defaults to `model=IPhoneX` at **436×867**. Place at (0,0) and lay other controls inside that rect. Override via `properties.model` (e.g. `IPhone5`). |
| `SiteMap` | `text` is the indented tree (tabs for depth). |

## Recommended workflow

1. **Always call `list_control_types` first** if you haven't this
   session — it confirms what's available and surfaces defaults.
2. **Sketch the layout in your head first.** Decide canvas size and
   the y-positions of each row before emitting JSON.
3. **Group by row.** One row of UI ≈ one cluster of controls with
   shared `y`. Keep `y` increments consistent (e.g. +56 between rows).
4. **Use `create_mockup` for new files, `update_mockup` to redo a
   wireframe wholesale, `add_control_to_wireframe` to append.**
   `update_mockup` *replaces all controls* on the wireframe — there's
   no in-place edit of a single control.
5. **After saving, remind the user to reload.** Balsamiq does not
   auto-reload. The MCP server cannot push to Balsamiq. The user must
   either `open <path>` or use **File → Reload from Disk**.

## Worked example — login form (desktop)

```json
{
  "file_path": "~/Desktop/login.bmpr",
  "wireframe_name": "Login",
  "controls": [
    {"type": "TitleWindow", "x": 40,  "y": 40,  "width": 440, "height": 340, "text": "Sign in"},
    {"type": "Title",       "x": 80,  "y": 80,                                 "text": "Welcome back"},
    {"type": "Label",       "x": 80,  "y": 132,                                "text": "Email"},
    {"type": "TextInput",   "x": 80,  "y": 152, "width": 360, "height": 32,   "text": "you@example.com"},
    {"type": "Label",       "x": 80,  "y": 200,                                "text": "Password"},
    {"type": "TextInput",   "x": 80,  "y": 220, "width": 360, "height": 32,   "text": "••••••••"},
    {"type": "Link",        "x": 320, "y": 260,                                "text": "Forgot?"},
    {"type": "Button",      "x": 80,  "y": 300, "width": 360, "height": 40,   "text": "Log in"}
  ]
}
```

That JSON list is exactly what you pass to `create_mockup`'s
`controls` parameter.

## Failure modes to avoid

- **Floats for x/y/width/height** silently truncate. `int(3.7)` → 3 —
  no error, but coordinates land 1 px off. Round explicitly in your
  spec before emitting; don't rely on the builder.
- **Non-numeric strings for x/y/width/height** (e.g. `"100px"`,
  `"auto"`, `""`) raise `ValueError`. Numeric strings like `"100"`
  parse fine via `int(...)`, but always pass real integers in the
  friendly spec — the builder stringifies for the SQLite payload
  internally.
- **Inventing typeIDs** (`Window`, `RadioButton`, `Toggle`, `Switch`,
  `Table`, `TabBar`, `ListBox`, `HRule`, `HScrollBar`) → `ValueError`
  with a suggestion list. None of those exist. Use the table above.
- **Calling `update_mockup` to change one control** → it *replaces* all
  controls on the wireframe. Use `add_control_to_wireframe` to append,
  or re-emit the full list.
- **Forgetting the reload step** → user sees "no changes" because
  Balsamiq is still showing the old file in memory.

## Quick reference: tool signatures

```text
create_mockup(file_path, project_name?, wireframe_name?, controls?, description?)
  → status, file_path, wireframe_name, control_count

update_mockup(file_path, wireframe_name, controls)
  → status, file_path, control_count   (replaces all controls)

add_control_to_wireframe(file_path, wireframe_name, control)
  → status, control_id

list_wireframes(file_path)
  → status, wireframes: [{name, ...}]

list_control_types()
  → status, count, types: [{type, default_width, default_height, description}]
```

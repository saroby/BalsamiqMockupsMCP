# Balsamiq Mockups MCP

An [MCP](https://modelcontextprotocol.io) server that lets Claude create and edit [Balsamiq Wireframes](https://balsamiq.com/wireframes/) `.bmpr` files programmatically.

> *"Make a login screen with email, password, and a sign-in button."*
> → Claude writes a `.bmpr` file → you open it in Balsamiq → see the mockup.

---

## Requirements

- macOS with [Balsamiq Wireframes 4.x+](https://balsamiq.com/wireframes/)
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- An MCP-aware client (Claude Desktop, Claude Code, Cursor, etc.)

---

## Install

```bash
git clone <this-repo> balsamiq-mockups-mcp
cd balsamiq-mockups-mcp
uv sync
```

Verify the install:

```bash
uv run python test_bmpr_manual.py
open login_form.bmpr        # should open cleanly in Balsamiq
```

---

## Wire it into your MCP client

### Claude Code (recommended — install as a plugin)

This repo ships as a Claude Code plugin with its own marketplace
manifest. From inside Claude Code, register the marketplace and install
the plugin:

```text
/plugin marketplace add /absolute/path/to/balsamiq-mockups-mcp
/plugin install balsamiq-mockups@balsamiq-mockups-mcp
```

That gives you:

- the `balsamiq` MCP server (5 tools)
- the `/balsamiq-mockups:balsamiq-mockup <description>` slash command
- the `balsamiq-mockups:balsamiq-design` skill (auto-activates on
  Balsamiq tasks)

No config files to edit, no absolute paths to hardcode — the plugin
uses `${CLAUDE_PLUGIN_ROOT}` internally.

### Claude Desktop (manual MCP config)

Add this to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "balsamiq": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/balsamiq-mockups-mcp",
        "run",
        "python",
        "main.py"
      ]
    }
  }
}
```

Restart your client. You should see five new tools: `create_mockup`, `update_mockup`, `list_wireframes`, `add_control_to_wireframe`, `list_control_types`.

### Quick test (without Claude)

```bash
uv run python - <<'PY'
import main
print(main.create_mockup(
    file_path="demo.bmpr",
    wireframe_name="Login",
    controls=[
        {"type": "TitleWindow", "x": 40, "y": 40, "width": 400, "height": 300},
        {"type": "Title",       "x": 80, "y": 80,  "text": "Sign in"},
        {"type": "TextInput",   "x": 80, "y": 140, "width": 320, "height": 32},
        {"type": "TextInput",   "x": 80, "y": 190, "width": 320, "height": 32},
        {"type": "Button",      "x": 80, "y": 240, "width": 320, "height": 40, "text": "Log in"},
    ],
))
PY
open demo.bmpr
```

---

## Usage from Claude

Once wired in, just ask:

> "Create a settings screen mockup at `~/Desktop/settings.bmpr` with a title, three checkboxes, and a save button."

Claude calls `create_mockup`. You open the file in Balsamiq.

If Balsamiq is already open, use **File → Reload from Disk** after each Claude edit — this server cannot trigger reloads itself.

---

## Tools

| Tool | Purpose |
|------|---------|
| `create_mockup` | Make a brand-new `.bmpr` (overwrites if it exists). |
| `update_mockup` | Replace all controls on one wireframe in an existing `.bmpr`. Creates the wireframe if missing. |
| `add_control_to_wireframe` | Append a single control to an existing wireframe. |
| `list_wireframes` | Enumerate wireframes in a `.bmpr`. |
| `list_control_types` | List the 40 supported Balsamiq control types with defaults. |

All file paths support `~` expansion and may be relative or absolute.

---

## Control reference

40 verified Balsamiq control types are supported. Run `list_control_types` to see them all. Highlights:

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

### ControlSpec shape

```jsonc
{
  "type": "Button",         // required — see list_control_types
  "x": 100, "y": 200,       // required — top-left position
  "width": 120,             // optional — omit for auto-sizing
  "height": 40,
  "text": "Submit",         // convenience shortcut for properties.text
  "properties": {           // optional — any extra Balsamiq properties
    "color": "16711680"
  }
}
```

Common shortcuts that fold into `properties` if present at the top level:
`text`, `src`, `hint`, `state`, `align`, `value`, `color`, `selectedIndex`, `groupName`, `url`, `size`, `bold`, `italic`, `rowHeight`, `min`, `max`, `direction`, `borderStyle`, `multiline`, `icon`, `tooltipDirection`, `stroke`, `curvature`. Explicit `properties.<key>` always wins over a top-level shortcut.

### Type-specific notes

| Type | Notes |
|------|-------|
| `Title`/`Label`/`BlockOfText` | Newlines in `text` become line breaks. |
| `List` | `text` is newline-separated items. |
| `ComboBox` | `text` is the currently selected value (visual only). |
| `ButtonBar` | `text` is comma-separated segment labels. |
| `CheckBoxGroup` | Each line: `[ ]`, `[x]`, `[-]` for unchecked / checked / indeterminate, followed by the label. |
| `Icon` / `RoundButton` / `CircleButton` | Pass `properties.icon = {"ID": "envelope-solid", "size": "medium"}`. |
| `Tooltip` | `properties.tooltipDirection` is one of `N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW`. |
| `PointyButton` | `properties.direction` is `left` or `right`. |
| `Arrow` | Needs `properties.p0`, `p1`, `p2` (control points) and `stroke` / `curvature`. |

---

## Development

```bash
uv run pytest                   # 32 unit tests
uv run python test_bmpr_manual.py     # build sample, validate SQLite
uv run python test_roundtrip_manual.py # full create/load/update flow
```

### Project layout

```
schema.py              — BMPR 2.0 SQLite schemas (reverse-engineered)
bmpr_builder.py        — SQLite writer + control serialisation
controls.py            — Registry of 40 verified typeIDs + spec normaliser
main.py                — FastMCP server exposing 5 tools
tests/                 — pytest suite
test_bmpr_manual.py    — manual smoke test
test_roundtrip_manual.py — full MCP flow test
```

---

## Troubleshooting

### Balsamiq says "BMPR is corrupted"
The SQLite schema doesn't match what Balsamiq expects. Run `uv run pytest tests/test_bmpr_builder.py` — any failure there explains the corruption.

### Balsamiq says "Error loading Mockup from json: missing 'version' info"
The mockup JSON is missing one of the required top-level keys (`version`, `branchID`, `resourceID`, `mockupW`, `mockupH`). Should not happen with this builder; file an issue.

### Controls don't appear in Balsamiq
The most likely cause is non-string geometry values. The builder enforces stringification, but if you bypass it via raw JSON, every coordinate (`x`, `y`, `w`, `h`, `measuredW`, `measuredH`, `zOrder`) must be a string.

### Claude says the tool returned an error
Check the `error` and `error_type` fields. Common cases:
- `FileNotFoundError` — wrong path
- `ValueError: Unknown control type` — typo; check `list_control_types`
- `ValueError: Control … has non-integer x/y` — coordinates must be numbers

### Edits don't show up in Balsamiq
Balsamiq doesn't auto-reload. Use **File → Reload from Disk** after every Claude edit.

---

## Known limitations

- Single project per file. No symbols, no alternates, no project branches.
- Styling is minimal — colors and fonts must be set via raw `properties`.
- No interactivity / linking between wireframes.
- Reload is manual. The MCP server has no way to push to Balsamiq.
- Files edited inside Balsamiq may include keys (e.g. `parentID`, `notes`,
  `modifiedBy`) that this builder ignores during load — they're preserved
  via SQLite but may be lost if you re-save the wireframe through MCP.

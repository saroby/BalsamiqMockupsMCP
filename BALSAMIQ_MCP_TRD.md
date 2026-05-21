# Balsamiq BMPR MCP - Technical Requirements Document

## 1. Project Overview

**Goal:** Build a Model Context Protocol (MCP) server that enables Claude to programmatically create and modify Balsamiq Wireframes BMPR files in real-time.

**Core Workflow:**
```
User: "Make a login screen mockup"
  ↓
Claude (via MCP) → Generate BMPR file
  ↓
File saved to: [current-working-directory]/mockup.bmpr
  ↓
User: Opens in Balsamiq macOS app
  ↓
File > Reload from Disk... → See updates
```

**Key Constraint:** No automatic file detection. User manually reloads via Balsamiq UI.

---

## 2. Technical Architecture

### 2.1 Technology Stack
- **Language:** Python 3.10+
- **MCP Framework:** FastMCP (simple, lightweight)
- **Database:** SQLite3 (BMPR is SQLite)
- **File Format:** BMPR 2.0 (Balsamiq Archive Format)
- **Dependency Management:** pip

### 2.2 Project Structure
```
balsamiq-mcp/
├── main.py                 # FastMCP server entry point
├── bmpr_builder.py         # BMPR file creation & manipulation
├── controls.py             # Control type definitions & properties
├── schema.py               # BMPR SQLite schema definitions
├── requirements.txt        # Dependencies
└── README.md               # Usage documentation
```

### 2.3 Supported Control Types (75+ total)

**Core Controls (MVP - Phase 1):**
```
Basic:
- Button
- Label
- TextInput
- TextArea
- CheckBox
- RadioButton
- ComboBox (Dropdown)
- ListBox
- Image

Layout:
- Container / Group
- Window / Browser
- Modal / Alert

Data:
- DataGrid / Table
- Tree

Advanced:
- Menu / MenuBar
- Slider
- ProgressBar
- HScrollBar / VScrollBar
- DatePicker
- Tooltip

Shapes:
- Rectangle
- Circle / Ellipse
- Arrow
- Line
```

Each control has:
- `typeID`: Unique identifier (e.g., "Button", "TextInput")
- Standard properties: x, y, width, height, text, alignment, etc.
- Type-specific properties: placeholders, options, states, etc.

---

## 3. BMPR File Format Deep Dive

### 3.1 File Structure
BMPR files are SQLite databases with 4 core tables:

```sql
CREATE TABLE INFO (
  key TEXT PRIMARY KEY,
  value TEXT
);

CREATE TABLE RESOURCES (
  id TEXT PRIMARY KEY,
  name TEXT,
  type TEXT,
  attributes TEXT,  -- JSON
  data TEXT          -- JSON (wireframe data)
);

CREATE TABLE BRANCHES (
  id TEXT PRIMARY KEY,
  name TEXT,
  attributes TEXT,  -- JSON
  data TEXT          -- JSON (branch references)
);

CREATE TABLE THUMBNAILS (
  id TEXT PRIMARY KEY,
  data BLOB          -- Binary thumbnail image
);
```

### 3.2 INFO Table Contents
```json
{
  "formatType": "bmpr",
  "formatVersion": "2.0",
  "projectDescription": "User-provided description",
  "appVersion": "Balsamiq Wireframes 4.x"
}
```

### 3.3 RESOURCES Table Structure

**Wireframe Resource:**
```json
{
  "id": "wireframe-uuid",
  "name": "Login Screen",
  "type": "mockup",
  "attributes": {
    "name": "Login Screen",
    "notes": ""
  },
  "data": {
    "mockup": {
      "controls": {
        "control": [
          {
            "ID": "0",
            "typeID": "Button",
            "x": "100",
            "y": "200",
            "w": "120",
            "h": "44",
            "measuredW": "120",
            "measuredH": "44",
            "zOrder": "0",
            "controlProperties": {
              "text": "Login"
            }
          },
          {
            "ID": "1",
            "typeID": "TextInput",
            "x": "100",
            "y": "100",
            "w": "200",
            "h": "32",
            "controlProperties": {
              "text": "username",
              "hint": "Enter username"
            }
          }
        ]
      }
    }
  }
}
```

### 3.4 Control JSON Schema

**Common properties for all controls:**
```json
{
  "ID": "unique-id",                    // String, auto-generated
  "typeID": "Button",                   // Control type name
  "x": "100",                           // X coordinate (pixels)
  "y": "200",                           // Y coordinate (pixels)
  "w": "120",                           // Width (-1 = auto)
  "h": "44",                            // Height (-1 = auto)
  "measuredW": "120",                   // Measured width
  "measuredH": "44",                    // Measured height
  "zOrder": "0",                        // Layer order
  "locked": "false",                    // Lock status
  "isInGroup": "-1",                    // Parent group ID or -1
  "controlProperties": {
    "text": "Button Label",              // Display text
    // ... type-specific properties
  }
}
```

**Type-specific properties:**

| Control | Key Properties |
|---------|----------------|
| Button | text, state (normal/disabled/selected) |
| Label | text, align (left/center/right) |
| TextInput | text, hint, state |
| TextArea | text, hint, rows |
| CheckBox | text, state (checked/unchecked/indeterminate) |
| RadioButton | text, state, groupName |
| ComboBox | text (comma-separated options), selectedIndex |
| ListBox | text (newline-separated items), selectedIndex, multiline |
| Image | src (placeholder or file path) |
| DataGrid | text (pipe-delimited rows/columns) |
| Container | borderStyle, bgColor |

---

## 4. MCP Server Design

### 4.1 Available Tools

**Tool 1: `create_mockup`**
```
Input:
  - project_name: str (default: "Balsamiq Project")
  - wireframe_name: str (default: "Wireframe 1")
  - description: str (optional)
  - controls: List[ControlSpec]

ControlSpec:
  {
    "type": "Button",              // typeID
    "text": "Submit",
    "x": 100,
    "y": 200,
    "width": 120,
    "height": 44,
    "properties": {                // Type-specific
      "state": "normal"
    }
  }

Output:
  {
    "status": "success",
    "file_path": "/path/to/mockup.bmpr",
    "wireframe_name": "Wireframe 1",
    "control_count": 5
  }
```

**Tool 2: `update_mockup`**
```
Input:
  - file_path: str (path to existing BMPR)
  - wireframe_name: str (which wireframe to update)
  - controls: List[ControlSpec] (replace all controls)

Output:
  {
    "status": "success",
    "file_path": str,
    "wireframe_name": str,
    "control_count": int
  }
```

**Tool 3: `list_wireframes`**
```
Input:
  - file_path: str

Output:
  {
    "wireframes": [
      {
        "name": "Login Screen",
        "control_count": 5,
        "description": "..."
      }
    ]
  }
```

**Tool 4: `add_control_to_wireframe`**
```
Input:
  - file_path: str
  - wireframe_name: str
  - control: ControlSpec
  - position: int (optional, default: append)

Output:
  {
    "status": "success",
    "control_id": "2",
    "control_type": "Button"
  }
```

---

## 5. Implementation Phases

### Phase 1: Core BMPR Builder (Days 1-2)
- [ ] Create SQLite schema templates
- [ ] Implement BMPR file creation from scratch
- [ ] Build control JSON generation
- [ ] Support 15 core controls (Button, Label, TextInput, TextArea, CheckBox, etc.)
- [ ] Test with Balsamiq macOS app (manual reload)

### Phase 2: MCP Integration (Day 2-3)
- [ ] Set up FastMCP server
- [ ] Implement `create_mockup` tool
- [ ] Implement `update_mockup` tool
- [ ] Test end-to-end with Claude

### Phase 3: Extended Controls & Polish (Day 3-4)
- [ ] Add remaining 60+ controls
- [ ] Add control property validation
- [ ] Implement `list_wireframes` and `add_control_to_wireframe`
- [ ] Error handling & logging
- [ ] Documentation

### Phase 4: Enhancements (Optional)
- [ ] Support multiple wireframes per project
- [ ] Support grouping controls
- [ ] Support colors, fonts, alignment
- [ ] Support symbols/components

---

## 6. File I/O Contract

### 6.1 Save Location
- **Default:** Current working directory (where MCP server is invoked)
- **Naming:** `mockup.bmpr` (can be overridden)
- **Overwrites:** Yes, by default

### 6.2 File Encoding
- SQLite binary format (not human-readable)
- Compatible with Balsamiq Wireframes 4.x+

---

## 7. Error Handling

**Scenarios to handle:**
```python
- File not found (update_mockup on non-existent file)
- Invalid control type
- Missing required properties
- SQLite corruption
- Permission errors (read/write)
- Invalid JSON in control properties
```

**Strategy:** Raise descriptive exceptions caught by MCP handler, return user-friendly error messages.

---

## 8. Testing Strategy

### Unit Tests
```python
test_bmpr_builder.py:
  - test_create_empty_project()
  - test_add_button_control()
  - test_add_text_input_with_properties()
  - test_control_positioning()
  - test_save_and_load_roundtrip()
  
test_controls.py:
  - test_button_spec_validation()
  - test_textinput_properties()
  - test_combobox_options()
```

### Integration Tests
```python
test_mcp_integration.py:
  - test_create_mockup_tool()
  - test_update_mockup_tool()
  - test_balsamiq_opens_generated_file()
```

### Manual Tests
```
1. Generate BMPR with login form
2. Open in Balsamiq macOS
3. Verify all controls render correctly
4. Reload from disk after update
5. Verify updates appear
```

---

## 9. Dependencies

```
fastmcp==0.1.0
pydantic==2.0+
sqlite3 (built-in)
uuid (built-in)
json (built-in)
```

---

## 10. Success Criteria

✅ **MVP (Day 3):**
- [ ] Create BMPR files with 15+ controls
- [ ] Claude can request "Create a login form" → file generated
- [ ] File opens in Balsamiq without errors
- [ ] File can be reloaded after update

✅ **Phase 2 (Day 4):**
- [ ] All 75+ Balsamiq controls supported
- [ ] Multiple wireframes per project
- [ ] Full MCP integration

---

## 11. Known Limitations & Future Work

**Phase 1 (Out of scope):**
- No automatic file reload detection (manual reload required)
- No web preview (Balsamiq app only)
- No symbols/components (single wireframe per control)
- No styling (colors, fonts - basic only)
- No interactivity/linking (visual layout only)

**Future (Phase 2+):**
- Symbol/component support
- Project branching (Balsamiq "alternate versions")
- Interactive prototyping
- Export to Figma/other formats
- Real-time sync with file changes

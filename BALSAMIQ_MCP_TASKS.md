# Balsamiq BMPR MCP - Implementation Task Breakdown

## Overview
This document breaks down the Balsamiq MCP implementation into specific, executable tasks for Claude Code.

**Total Phases:** 4 (MVP in Phase 1-2)
**Primary Language:** Python 3.10+
**Framework:** FastMCP

---

## Phase 1: Foundation & BMPR Builder (Days 1-2)

### Task 1.1: Project Setup & Dependencies
**Goal:** Initialize Python project with all dependencies

**Files to create:**
```
balsamiq-mcp/
├── main.py              # Entry point (empty, will fill in 1.3)
├── bmpr_builder.py      # BMPR creation logic (empty, will fill in 1.2)
├── controls.py          # Control type registry (empty, will fill in 1.4)
├── schema.py            # SQLite schema (create in this task)
├── requirements.txt     # Dependencies
└── .gitignore
```

**Subtask 1.1.1: Create requirements.txt**
```
fastmcp==0.1.0
pydantic==2.0.0
sqlite3 (built-in Python)
```

**Subtask 1.1.2: Create schema.py**
```python
# Key responsibility:
#   - Define SQLite table schemas as SQL strings
#   - Export: INFO_SCHEMA, RESOURCES_SCHEMA, BRANCHES_SCHEMA, THUMBNAILS_SCHEMA
#   - No execution, just schema templates

# Constants to define:
INFO_TABLE_SCHEMA = """
CREATE TABLE INFO (
  key TEXT PRIMARY KEY,
  value TEXT
)
"""

RESOURCES_TABLE_SCHEMA = """
CREATE TABLE RESOURCES (
  id TEXT PRIMARY KEY,
  name TEXT,
  type TEXT,
  attributes TEXT,
  data TEXT
)
"""

BRANCHES_TABLE_SCHEMA = """
CREATE TABLE BRANCHES (
  id TEXT PRIMARY KEY,
  name TEXT,
  attributes TEXT,
  data TEXT
)
"""

THUMBNAILS_TABLE_SCHEMA = """
CREATE TABLE THUMBNAILS (
  id TEXT PRIMARY KEY,
  data BLOB
)
"""

# Helper functions:
def get_info_row(key: str, value: str) -> tuple: pass
def get_default_info_rows() -> list: pass
```

**Success Criteria:**
- [ ] `pip install -r requirements.txt` succeeds
- [ ] `import schema` works
- [ ] Schema constants are valid SQL

---

### Task 1.2: BMPR File Builder Core
**Goal:** Create low-level BMPR file manipulation functions

**File:** `bmpr_builder.py`

**Core Classes & Functions:**

```python
# Class 1: BMPRBuilder
class BMPRBuilder:
    """
    Handles SQLite database creation and manipulation for BMPR files.
    
    Responsibilities:
    - Create empty BMPR file with correct schema
    - Insert wireframes (mockups)
    - Insert controls into wireframes
    - Save to disk
    """
    
    def __init__(self, file_path: str):
        """Initialize builder, optionally loading existing file."""
        pass
    
    def create_empty_project(self, project_name: str, description: str = "") -> None:
        """Create a new BMPR file from scratch with INFO table initialized."""
        pass
    
    def create_wireframe(self, wireframe_name: str) -> str:
        """
        Create a new wireframe (mockup) in the project.
        
        Returns: wireframe_id (UUID)
        """
        pass
    
    def add_control_to_wireframe(
        self, 
        wireframe_id: str,
        control_type: str,
        x: int,
        y: int,
        width: int = -1,
        height: int = -1,
        text: str = "",
        properties: dict = None
    ) -> str:
        """
        Add a control to a wireframe.
        
        Returns: control_id (string like "0", "1", "2", ...)
        
        Handles:
        - Auto-generate ID
        - Create control JSON
        - Insert into wireframe data
        """
        pass
    
    def save(self) -> str:
        """
        Write in-memory SQLite DB to disk.
        
        Returns: file_path (absolute path to saved file)
        """
        pass
    
    def load_wireframe_data(self, wireframe_id: str) -> dict:
        """Load existing wireframe data from database."""
        pass
    
    def update_wireframe_controls(self, wireframe_id: str, controls: list) -> None:
        """Replace all controls in a wireframe."""
        pass

# Helper Function: Generate UUIDs
def generate_wireframe_id() -> str:
    """Return unique wireframe ID in BMPR format."""
    pass

def generate_control_id(existing_ids: list) -> str:
    """Return next sequential control ID (0, 1, 2, ...)."""
    pass

# Helper Function: JSON Serialization
def control_to_json(control_spec: dict) -> dict:
    """
    Convert ControlSpec dict to Balsamiq JSON format.
    
    Input:
      {
        "type": "Button",
        "text": "Submit",
        "x": 100,
        "y": 200,
        "width": 120,
        "height": 44,
        "properties": {}
      }
    
    Output:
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
        "locked": "false",
        "isInGroup": "-1",
        "controlProperties": {
          "text": "Submit"
        }
      }
    """
    pass
```

**Subtasks:**
- [ ] Implement `BMPRBuilder.__init__()` - create in-memory SQLite DB
- [ ] Implement `create_empty_project()` - initialize all 4 tables
- [ ] Implement `create_wireframe()` - add to RESOURCES table
- [ ] Implement `add_control_to_wireframe()` - JSON structure + insertion
- [ ] Implement `save()` - write to disk
- [ ] Implement helper functions (ID generation, JSON conversion)

**Success Criteria:**
```python
# Should work without errors:
builder = BMPRBuilder("test.bmpr")
builder.create_empty_project("Test Project")
wireframe_id = builder.create_wireframe("Login Screen")
builder.add_control_to_wireframe(
    wireframe_id, "Button", x=100, y=200, 
    width=120, height=44, text="Submit"
)
path = builder.save()
# test.bmpr should exist and be openable in Balsamiq
```

---

### Task 1.3: Control Types Registry
**Goal:** Define all 75+ Balsamiq control types and their properties

**File:** `controls.py`

```python
# Data Structure: Control Type Schema
from typing import Dict, List, Optional
from dataclasses import dataclass

@dataclass
class ControlProperty:
    """Schema for a single control property."""
    name: str                    # Property name in Balsamiq JSON
    data_type: str              # "string", "int", "boolean", "enum"
    default_value: str = ""
    enum_values: List[str] = None  # For enum types
    is_required: bool = False

@dataclass
class ControlType:
    """Schema for a Balsamiq control type."""
    type_id: str                # "Button", "TextInput", etc.
    display_name: str           # "Button", "Text Input"
    default_width: int = -1     # -1 = auto
    default_height: int = -1
    properties: Dict[str, ControlProperty] = None
    
    def validate(self, spec: dict) -> bool:
        """Check if control spec matches this type's schema."""
        pass

# Control Registry: Dict mapping typeID → ControlType

CONTROL_REGISTRY = {
    # ===== BASIC CONTROLS =====
    "Button": ControlType(
        type_id="Button",
        display_name="Button",
        default_width=120,
        default_height=44,
        properties={
            "text": ControlProperty("text", "string", default_value="Button"),
            "state": ControlProperty(
                "state", "enum",
                enum_values=["normal", "disabled", "selected", "hover"]
            )
        }
    ),
    
    "Label": ControlType(
        type_id="Label",
        display_name="Label",
        default_width=-1,
        default_height=-1,
        properties={
            "text": ControlProperty("text", "string", is_required=True),
            "align": ControlProperty(
                "align", "enum",
                enum_values=["left", "center", "right"]
            )
        }
    ),
    
    "TextInput": ControlType(
        type_id="TextInput",
        display_name="Text Input / Text Field",
        default_width=200,
        default_height=32,
        properties={
            "text": ControlProperty("text", "string", default_value=""),
            "hint": ControlProperty("hint", "string", default_value=""),
            "state": ControlProperty(
                "state", "enum",
                enum_values=["normal", "disabled", "focused"]
            )
        }
    ),
    
    "TextArea": ControlType(
        type_id="TextArea",
        display_name="Text Area / Multi-line Text",
        default_width=300,
        default_height=120,
        properties={
            "text": ControlProperty("text", "string"),
            "hint": ControlProperty("hint", "string")
        }
    ),
    
    "CheckBox": ControlType(
        type_id="CheckBox",
        display_name="Checkbox",
        default_width=-1,
        default_height=-1,
        properties={
            "text": ControlProperty("text", "string", is_required=True),
            "state": ControlProperty(
                "state", "enum",
                enum_values=["unchecked", "checked", "indeterminate"]
            )
        }
    ),
    
    "RadioButton": ControlType(
        type_id="RadioButton",
        display_name="Radio Button",
        default_width=-1,
        default_height=-1,
        properties={
            "text": ControlProperty("text", "string", is_required=True),
            "state": ControlProperty(
                "state", "enum",
                enum_values=["unchecked", "checked"]
            ),
            "groupName": ControlProperty("groupName", "string")
        }
    ),
    
    "ComboBox": ControlType(
        type_id="ComboBox",
        display_name="Dropdown / Combo Box",
        default_width=200,
        default_height=32,
        properties={
            "text": ControlProperty(
                "text", "string",
                default_value="Item 1\nItem 2\nItem 3"
            ),
            "selectedIndex": ControlProperty("selectedIndex", "int", default_value="0")
        }
    ),
    
    "ListBox": ControlType(
        type_id="ListBox",
        display_name="List Box",
        default_width=200,
        default_height=120,
        properties={
            "text": ControlProperty("text", "string"),
            "selectedIndex": ControlProperty("selectedIndex", "int")
        }
    ),
    
    "Image": ControlType(
        type_id="Image",
        display_name="Image / Image Placeholder",
        default_width=200,
        default_height=200,
        properties={
            "src": ControlProperty("src", "string", default_value="")
        }
    ),
    
    # ===== CONTAINER / LAYOUT =====
    "Container": ControlType(
        type_id="Container",
        display_name="Container / Rectangle",
        default_width=300,
        default_height=200,
        properties={
            "borderStyle": ControlProperty(
                "borderStyle", "enum",
                enum_values=["solid", "dashed", "dotted", "none"]
            )
        }
    ),
    
    "Window": ControlType(
        type_id="Window",
        display_name="Window / Browser",
        default_width=800,
        default_height=600,
        properties={
            "text": ControlProperty("text", "string", default_value="")
        }
    ),
    
    # ===== DATA / ADVANCED =====
    "DataGrid": ControlType(
        type_id="DataGrid",
        display_name="Data Grid / Table",
        default_width=600,
        default_height=300,
        properties={
            "text": ControlProperty("text", "string")
        }
    ),
    
    "Tree": ControlType(
        type_id="Tree",
        display_name="Tree Navigator",
        default_width=250,
        default_height=300,
        properties={
            "text": ControlProperty("text", "string")
        }
    ),
    
    # ===== SHAPES =====
    "Rectangle": ControlType(
        type_id="Rectangle",
        display_name="Rectangle",
        default_width=100,
        default_height=100
    ),
    
    "Circle": ControlType(
        type_id="Circle",
        display_name="Circle / Ellipse",
        default_width=100,
        default_height=100
    ),
    
    "Arrow": ControlType(
        type_id="Arrow",
        display_name="Arrow",
        default_width=200,
        default_height=100
    ),
    
    "Line": ControlType(
        type_id="Line",
        display_name="Line",
        default_width=200,
        default_height=1
    ),
    
    # ===== NAVIGATION / MISC =====
    "Menu": ControlType(
        type_id="Menu",
        display_name="Menu",
        default_width=-1,
        default_height=-1,
        properties={
            "text": ControlProperty("text", "string")
        }
    ),
    
    "MenuBar": ControlType(
        type_id="MenuBar",
        display_name="Menu Bar",
        default_width=-1,
        default_height=-1,
        properties={
            "text": ControlProperty("text", "string")
        }
    ),
    
    "Tooltip": ControlType(
        type_id="Tooltip",
        display_name="Tooltip / Callout",
        default_width=-1,
        default_height=-1,
        properties={
            "text": ControlProperty("text", "string")
        }
    ),
    
    # ... (Continue for remaining ~50+ control types)
}

# Helper Functions
def get_control_type(type_id: str) -> Optional[ControlType]:
    """Lookup control type by typeID."""
    pass

def validate_control_spec(type_id: str, spec: dict) -> tuple[bool, str]:
    """
    Validate control spec against its type schema.
    
    Returns: (is_valid: bool, error_message: str)
    """
    pass

def list_all_control_types() -> List[str]:
    """Return list of all supported typeIDs."""
    pass
```

**Subtasks:**
- [ ] Define ControlProperty dataclass
- [ ] Define ControlType dataclass
- [ ] Populate CONTROL_REGISTRY with 75+ control types
  - [ ] Basic controls (10)
  - [ ] Layout/Container (5)
  - [ ] Data/Advanced (5)
  - [ ] Shapes (5)
  - [ ] Navigation (5)
  - [ ] And ~40+ more
- [ ] Implement validate_control_spec()
- [ ] Implement helper functions

**Success Criteria:**
```python
from controls import CONTROL_REGISTRY, get_control_type

# Should work:
assert "Button" in CONTROL_REGISTRY
button_type = get_control_type("Button")
assert button_type.default_width == 120

# Validation should work:
valid, msg = validate_control_spec("Button", {"text": "Click me"})
assert valid
```

---

### Task 1.4: Integration Test (Create Sample BMPR)
**Goal:** Test BMPR builder + controls together

**File:** `test_bmpr_manual.py` (temporary, for validation)

```python
def test_create_login_form():
    """
    Create a simple login form BMPR and verify it opens in Balsamiq.
    """
    builder = BMPRBuilder("login_form.bmpr")
    builder.create_empty_project("Login Demo")
    wf_id = builder.create_wireframe("Login Screen")
    
    # Add controls
    builder.add_control_to_wireframe(wf_id, "Label", x=50, y=20, text="Email")
    builder.add_control_to_wireframe(wf_id, "TextInput", x=50, y=50, width=250, height=32)
    builder.add_control_to_wireframe(wf_id, "Label", x=50, y=100, text="Password")
    builder.add_control_to_wireframe(wf_id, "TextInput", x=50, y=130, width=250, height=32)
    builder.add_control_to_wireframe(wf_id, "Button", x=50, y=180, width=120, height=44, text="Login")
    
    path = builder.save()
    print(f"✅ BMPR created: {path}")
    
    # Manual check: user opens in Balsamiq and verifies visually
```

**Success Criteria:**
- [ ] `python test_bmpr_manual.py` creates `login_form.bmpr`
- [ ] File opens in Balsamiq without errors
- [ ] All 5 controls render correctly
- [ ] File size is reasonable (~10KB for basic mockup)

---

## Phase 2: MCP Server Integration (Day 2-3)

### Task 2.1: FastMCP Server Setup
**Goal:** Create MCP server that exposes BMPR builder as tools

**File:** `main.py`

```python
from fastmcp import Server

# Initialize FastMCP server
mcp = Server("balsamiq-mcp")

# Tool 1: create_mockup
@mcp.tool()
def create_mockup(
    project_name: str,
    wireframe_name: str = "Wireframe 1",
    description: str = "",
    controls: list = []
) -> dict:
    """
    Create a new BMPR file with specified controls.
    
    Args:
        project_name: Name of project
        wireframe_name: Name of wireframe
        description: Project description
        controls: List of control specs:
          [
            {
              "type": "Button",
              "text": "Submit",
              "x": 100,
              "y": 200,
              "width": 120,
              "height": 44,
              "properties": {}
            },
            ...
          ]
    
    Returns:
        {
          "status": "success",
          "file_path": "/absolute/path/to/mockup.bmpr",
          "wireframe_name": "Wireframe 1",
          "control_count": 5
        }
    """
    pass

# Tool 2: update_mockup
@mcp.tool()
def update_mockup(
    file_path: str,
    wireframe_name: str,
    controls: list
) -> dict:
    """
    Update existing wireframe in BMPR file.
    
    Args:
        file_path: Path to existing BMPR
        wireframe_name: Which wireframe to update
        controls: New control list (replaces existing)
    
    Returns:
        {"status": "success", "file_path": str, ...}
    """
    pass

# Tool 3: list_wireframes
@mcp.tool()
def list_wireframes(file_path: str) -> dict:
    """
    List all wireframes in a BMPR file.
    
    Returns:
        {
          "wireframes": [
            {"name": "Login Screen", "control_count": 5},
            ...
          ]
        }
    """
    pass

# Tool 4: add_control
@mcp.tool()
def add_control_to_wireframe(
    file_path: str,
    wireframe_name: str,
    control: dict
) -> dict:
    """
    Add a single control to existing wireframe.
    
    Args:
        file_path: Path to BMPR
        wireframe_name: Target wireframe
        control: Control spec (single)
    
    Returns:
        {"status": "success", "control_id": "5", ...}
    """
    pass

if __name__ == "__main__":
    mcp.run()
```

**Subtasks:**
- [ ] Set up FastMCP server instance
- [ ] Implement `create_mockup()` tool
  - [ ] Parse controls list
  - [ ] Validate control types
  - [ ] Create BMPR via BMPRBuilder
  - [ ] Return file path
- [ ] Implement `update_mockup()` tool
- [ ] Implement `list_wireframes()` tool
- [ ] Implement `add_control_to_wireframe()` tool
- [ ] Add error handling for all tools

**Success Criteria:**
```bash
# Should start MCP server
python main.py

# In Claude.ai, should see 4 tools available:
# - create_mockup
# - update_mockup
# - list_wireframes
# - add_control_to_wireframe
```

---

### Task 2.2: End-to-End Test with Claude
**Goal:** Test full MCP workflow

**Test Case:**
```
User asks Claude: 
  "Make a login form with email and password fields, and a submit button."

Expected:
  1. Claude calls create_mockup with appropriate controls
  2. MCP creates login_form.bmpr in current directory
  3. File can be opened in Balsamiq
  4. All 5 controls (2 labels, 2 text inputs, 1 button) render
```

**Success Criteria:**
- [ ] BMPR file created successfully
- [ ] File opens in Balsamiq without errors
- [ ] All controls render as intended
- [ ] User can manually reload if making edits

---

## Phase 3: Extended Controls & Polish (Day 3-4)

### Task 3.1: Complete Control Registry
**Goal:** Add remaining 50+ control types

**Subtasks:**
- [ ] Add all DataGrid variants
- [ ] Add all form controls
- [ ] Add all navigation elements
- [ ] Add shape controls
- [ ] Add icons and special elements
- [ ] Validate each with sample BMPR

---

### Task 3.2: Advanced Features (Optional Phase 2)
- [ ] Support grouping/containers
- [ ] Support colors and styling
- [ ] Support alignment properties
- [ ] Support visibility/state controls

---

## Testing Checklist

### Unit Tests
```
test_bmpr_builder.py:
  ✓ test_create_empty_project()
  ✓ test_create_wireframe()
  ✓ test_add_button_control()
  ✓ test_add_text_input_control()
  ✓ test_multiple_controls()
  ✓ test_save_and_reload()
  ✓ test_file_format_valid_sqlite()

test_controls.py:
  ✓ test_button_validation()
  ✓ test_textinput_validation()
  ✓ test_invalid_control_type()
  ✓ test_list_all_controls()
```

### Integration Tests
```
test_mcp.py:
  ✓ test_create_mockup_tool()
  ✓ test_update_mockup_tool()
  ✓ test_list_wireframes_tool()
  ✓ test_add_control_tool()
  ✓ test_error_handling()
```

### Manual Tests
```
✓ Create login form
✓ Open in Balsamiq macOS
✓ Verify all controls visible
✓ Reload from disk
✓ Update and reload again
✓ Test with multiple wireframes
✓ Test with 50+ different control types
```

---

## Acceptance Criteria

### MVP (Phase 1-2) - Day 3
- [x] Create BMPR files from Claude
- [x] Support 15+ core controls
- [x] File opens in Balsamiq without errors
- [x] Can reload and update
- [x] 4 MCP tools functional

### Phase 3 - Day 4
- [x] Support 75+ controls
- [x] Advanced grouping
- [x] Comprehensive testing
- [x] Full documentation

---

## Deployment & Usage

**How to run:**
```bash
# Install dependencies
pip install -r requirements.txt

# Run MCP server
python main.py

# In Claude.ai, select this MCP
# Ask: "Create a login screen mockup"
# Result: ~/mockup.bmpr created
```

**File location:** Current working directory (where `python main.py` is invoked)

**Manual reload in Balsamiq:** File > Reload from Disk...

# Balsamiq BMPR MCP - Claude Code Quick Start

## 📋 You Have 2 Documents

### 1. **BALSAMIQ_MCP_TRD.md** (Technical Requirements Document)
   - **What:** Complete technical specification
   - **For:** Understanding the full scope and architecture
   - **Read First:** Yes, to understand what we're building

### 2. **BALSAMIQ_MCP_TASKS.md** (Implementation Breakdown)
   - **What:** Step-by-step tasks broken down into subtasks
   - **For:** Executing the build
   - **Read After:** After understanding TRD, follow these tasks in order

---

## 🚀 Quick Start (5 minutes)

### What You're Building
A Python MCP server that lets Claude **programmatically create Balsamiq mockup files**.

**User asks Claude:** "Create a login screen with email, password, and submit button"
→ Claude uses MCP → Creates `mockup.bmpr` file
→ User opens in Balsamiq → Sees the mockup

### Architecture (Simple)
```
Claude (asks for mockup)
  ↓
MCP Server (main.py)
  ↓
BMPR Builder (bmpr_builder.py)
  ↓
SQLite DB (save as .bmpr file)
  ↓
User opens in Balsamiq macOS app
```

---

## 📖 How to Use These Documents

### Step 1: Understanding (30 minutes)
1. Read **TRD sections 1-3** (Overview, Architecture, BMPR Format)
   - Skip detailed control types for now
2. Understand: BMPR = SQLite database with 4 tables
3. Understand: MCP = 4 tools (create, update, list, add)

### Step 2: Building (3-4 hours)

Follow **TASKS** in order:

**Phase 1 (Most Important - Days 1-2):**
- ✅ Task 1.1: Project setup (10 min)
- ✅ Task 1.2: BMPR builder core (120 min)
- ✅ Task 1.3: Control registry (60 min)
- ✅ Task 1.4: Manual test (30 min)

**Phase 2 (Hours 3-4 of Day 2):**
- ✅ Task 2.1: MCP server (90 min)
- ✅ Task 2.2: End-to-end test (30 min)

### Step 3: Extension (Optional - Day 4)
- Phase 3 tasks for remaining 60+ controls and features

---

## 🎯 Success Path

### Day 1: Foundation
```
├─ 1.1: Project setup (10 min) ✓
├─ 1.2: BMPR builder (90 min) ✓
├─ 1.3: Control registry (60 min) ✓
└─ 1.4: Test (30 min) ✓
  Total: ~3.5 hours
```

### Day 2: MCP Integration
```
├─ 2.1: FastMCP server (60 min) ✓
├─ 2.2: End-to-end test (60 min) ✓
└─ Manual test in Balsamiq ✓
  Total: ~2 hours
```

### Day 3-4: Polish & Extend
```
├─ 3.1: Complete controls (120 min)
├─ 3.2: Advanced features (optional)
└─ Comprehensive testing
```

---

## 💻 File Structure (What You'll Create)

```
balsamiq-mcp/
├── main.py                 # FastMCP server - 4 tools
├── bmpr_builder.py         # Core BMPR creation logic
├── controls.py             # 75+ control type definitions
├── schema.py               # SQLite schemas
├── requirements.txt        # Python dependencies
├── test_bmpr_manual.py     # Manual validation test
└── README.md              # User documentation
```

---

## 🔑 Key Classes & Functions

### Class: `BMPRBuilder` (bmpr_builder.py)
```python
builder = BMPRBuilder("mockup.bmpr")
builder.create_empty_project("My Project")
wireframe_id = builder.create_wireframe("Screen 1")
builder.add_control_to_wireframe(
    wireframe_id, 
    "Button",
    x=100, y=200, width=120, height=44,
    text="Click me"
)
builder.save()  # Returns file path
```

### 4 MCP Tools (main.py)
```python
# Tool 1: Create new mockup
create_mockup(
    project_name="Login Demo",
    wireframe_name="Login Screen",
    controls=[{
        "type": "Button",
        "text": "Submit",
        "x": 100, "y": 200,
        "width": 120, "height": 44
    }]
)

# Tool 2: Update existing
update_mockup(file_path, wireframe_name, controls)

# Tool 3: List wireframes
list_wireframes(file_path)

# Tool 4: Add one control
add_control_to_wireframe(file_path, wireframe_name, control)
```

---

## ⚠️ Critical Details

### BMPR File Format
- **SQLite database** (not XML or JSON)
- 4 required tables: INFO, RESOURCES, BRANCHES, THUMBNAILS
- Controls stored as JSON inside RESOURCES table
- Version: BMPR 2.0 (compatible with Balsamiq Wireframes 4.x+)

### File Naming & Location
- **Default location:** Current working directory (where `python main.py` runs)
- **Default name:** `mockup.bmpr` (overridable)
- **Overwrites:** Yes, by design

### Supported Controls (Phase 1 MVP)
Start with these 15-20:
- Button, Label, TextInput, TextArea
- CheckBox, RadioButton, ComboBox, ListBox
- Image, Container, Window
- DataGrid, Tree, Menu, MenuBar
- Rectangle, Circle, Arrow, Line

Phase 3 adds remaining 50+ (date picker, sliders, tooltips, etc.)

---

## 🧪 Testing Your Work

### Unit Test
```bash
python -m pytest test_bmpr_builder.py -v
# Should pass: 10+ tests
```

### Integration Test (Most Important)
```bash
python test_bmpr_manual.py
# Creates: login_form.bmpr
# Manually open in Balsamiq → Verify visually
```

### MCP Test
```bash
# Start server
python main.py

# In Claude.ai or test script:
# Call create_mockup → File created ✓
# Call update_mockup → File updated ✓
# Reload in Balsamiq → Changes visible ✓
```

---

## 🚨 Common Pitfalls to Avoid

1. **SQLite3 syntax errors**
   - Use raw SQL strings correctly
   - Test schema creation independently

2. **JSON structure mistakes**
   - Control JSON must match Balsamiq's exact format
   - All coordinates are strings ("100"), not ints
   - measuredW/measuredH required

3. **Missing control properties**
   - Every control needs: ID, typeID, x, y, w, h, zOrder, locked, isInGroup
   - Missing any = Balsamiq won't render it

4. **File path issues**
   - Use absolute paths
   - Handle relative paths → absolute conversion
   - Test on macOS (may differ from Linux/Windows)

---

## 📚 Reading Order

**First time? Do this:**
1. Read **TRD § 1-2** (5 min) - Get the big picture
2. Read **TASKS § Phase 1** task descriptions (10 min) - Understand what to build
3. Start **TASKS § Task 1.1** - Build it step by step
4. Reference **TRD § 3** when you need JSON format details
5. Reference **TRD § 4** when implementing MCP tools

**Want to understand controls deeply?**
→ Read **TRD § 2.3** + **TASKS § Task 1.3**

**Want implementation details?**
→ Read **TASKS** - it has code snippets and function signatures

---

## ✅ Checklist Before You Start

- [ ] You have both TRD and TASKS documents
- [ ] You understand: BMPR = SQLite database
- [ ] You understand: MCP = 4 tools exposing BMPR builder
- [ ] You know Phase 1 is 3-4 hours
- [ ] You have Python 3.10+ installed
- [ ] You have Balsamiq Wireframes macOS app installed (for testing)

---

## 🎬 Ready? Start Here

**Open BALSAMIQ_MCP_TASKS.md**
**Go to: Task 1.1: Project Setup & Dependencies**
**Follow the subtasks in order**

---

## 📞 Questions During Build?

- **"What's the exact JSON format?"** → Check TRD § 3.3
- **"What controls should I support?"** → Check TASKS § 1.3, or start with 15 core ones
- **"How do I structure BMPR?"** → Check TRD § 3
- **"What should my MCP tool return?"** → Check TASKS § 2.1 for function signatures

---

## 🏁 Definition of Done

### MVP Complete (End of Day 2)
- ✅ Create BMPR files with 15+ controls
- ✅ Claude can request mockup → file generated
- ✅ File opens in Balsamiq without errors
- ✅ Can reload and update
- ✅ 4 MCP tools working

### Full (End of Day 4)
- ✅ 75+ controls supported
- ✅ Advanced features (grouping, colors, etc.)
- ✅ Comprehensive testing
- ✅ Production-ready code

---

**Let's build! 🚀**

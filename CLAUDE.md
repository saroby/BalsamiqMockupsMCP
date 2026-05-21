# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Python MCP server (`main.py`) that lets Claude programmatically build Balsamiq Wireframes `.bmpr` files. Five tools (`create_mockup`, `update_mockup`, `list_wireframes`, `add_control_to_wireframe`, `list_control_types`) wrap a SQLite writer. The user manually reloads the file in Balsamiq (`File → Reload from Disk`); there's **no automatic file-change detection** by design.

## Spec docs are unreliable — trust the code & sample BMPR files

`BALSAMIQ_MCP_TRD.md` and `BALSAMIQ_MCP_TASKS.md` were the original plan, but **the TRD's BMPR format description is wrong in several places**. The code in this repo was rewritten against real Balsamiq output. Use the markdown docs only for high-level intent; for format truth, read `schema.py` / `bmpr_builder.py` or inspect actual `.bmpr` files (e.g. `/Users/louis/Desktop/Promo.bmpr`).

### TRD vs reality

| Topic | TRD said | Reality |
|-------|----------|---------|
| INFO column name | `key`/`value` | **`NAME`/`VALUE`** (uppercase) |
| INFO required keys | `FormatVersion`, `Notes`, … | **`SchemaVersion=2.0`, `ArchiveFormat=bmpr`, `ArchiveRevisionUUID`, `ArchiveAttributes`, `ArchiveRevision`** |
| BRANCHES columns | ID + ATTRIBUTES + DATA | **Only ID + ATTRIBUTES** (no DATA) |
| Main branch ID | `"*"` | **`"Master"`** |
| RESOURCES columns | ID, BRANCHID, TYPE, NAME, ATTRIBUTES, DATA | **ID, BRANCHID, ATTRIBUTES, DATA only.** Wireframe name and kind live inside ATTRIBUTES JSON (`{"kind":"mockup","name":"…"}`). |
| Required tables | INFO, RESOURCES, BRANCHES, THUMBNAILS | **also USERS + COMMENTS** (may be empty) |
| THUMBNAILS shape | `DATA BLOB` | **`ATTRIBUTES MEDIUMTEXT`** |
| Control required fields | included `locked`, `isInGroup` | **`locked` and `isInGroup` don't exist** in real files |
| Mockup data top-level | just `controls` | **also requires `version:"1.0"`, `branchID`, `resourceID`, `mockupW`, `mockupH`, `attributes`** — Balsamiq throws "missing 'version' info" otherwise |
| typeID examples | `Window`, `ListBox`, `HRule`, `HScrollBar` | **don't exist** — real names: `TitleWindow`, `List`, `VRule`, `HorizontalScrollBar` |

## Non-obvious constraints

These come from the BMPR format and are easy to get wrong:

1. **All control geometry values are strings** — `"x": "100"`, never `"x": 100`. Same for `y`, `w`, `h`, `measuredW`, `measuredH`, `zOrder`. Balsamiq silently drops controls that violate this. `BMPRBuilder._STRING_GEOMETRY_KEYS` enforces it; the test `test_control_geometry_is_stringified` guards it.

2. **Every control needs** `ID`, `typeID`, `zOrder`, `measuredW`, `measuredH`, `x`, `y`. `w` and `h` are optional (auto-size when omitted). Missing required keys → silent non-render.

3. **40 verified typeIDs** live in `controls.py`. Every name there has been seen in a real Balsamiq-produced `.bmpr`. Don't add new ones without seeing them in a real file first — Balsamiq refuses to render unknown types.

4. **Default file behavior**: writes overwrite by default. `~` expansion supported. Paths resolved against `cwd` when relative.

5. **Format target is BMPR 2.0** (Balsamiq Wireframes 4.x+). The `INFO` table must declare `SchemaVersion=2.0`, `ArchiveFormat=bmpr`.

## Module map

```
schema.py              — SQL CREATE TABLE strings, default INFO/RESOURCES attrs
bmpr_builder.py        — BMPRBuilder class: SQLite I/O + control serialisation
controls.py            — 40 typeIDs + friendly ControlSpec → builder args
main.py                — FastMCP server exposing 5 tools
tests/                 — pytest suite (32 tests as of last run)
test_bmpr_manual.py    — generates login_form.bmpr for visual Balsamiq check
test_roundtrip_manual.py — full create → load → update flow + structural verify
```

## MCP tool contract (don't break)

Defined in `main.py`:

- `create_mockup(file_path, project_name?, wireframe_name?, controls?, description?)` — new file, overwrites
- `update_mockup(file_path, wireframe_name, controls)` — replace all controls; creates wireframe if absent
- `add_control_to_wireframe(file_path, wireframe_name, control)` — append one
- `list_wireframes(file_path)` — enumerate
- `list_control_types()` — discoverability for the LLM

`ControlSpec` uses friendly keys (`type`, `width`, `height`, ints, top-level `text`/`icon`/etc.) which `controls.normalize_spec` translates into the strict Balsamiq JSON form.

## Commands

```bash
uv sync                                  # install deps (mcp[cli] + pytest)
uv run python main.py                    # start MCP server (stdio)
uv run pytest                            # 32 unit tests
uv run python test_bmpr_manual.py        # build login_form.bmpr
uv run python test_roundtrip_manual.py   # full MCP flow + structural verify
```

## Verification path

Code correctness alone is not enough — **the only true validation is opening the generated `.bmpr` in the Balsamiq macOS app**. Unit tests cover SQLite/JSON shape but cannot prove Balsamiq compatibility. When changing the format output:

1. Run `pytest` (catches structural regressions)
2. Run `test_roundtrip_manual.py` (full flow + structural verify)
3. Manually `open login_form.bmpr` in Balsamiq and confirm:
   - No "BMPR is corrupted" or "missing 'version' info" error
   - Sidebar shows expected wireframes
   - Controls render visually

If you discover a new typeID or property in a real BMPR file, add it to `controls.py` and add a test case.

## Discovering new control types

Real Balsamiq files on this machine were the source of every verified typeID. To find more:

```bash
uv run python -c "
import sqlite3, json, glob
types = set()
for f in glob.glob('/Users/louis/Library/Application Support/Balsamiq Wireframes/LocalFiles/*.bmpr'):
    try:
        conn = sqlite3.connect(f'file:{f}?mode=ro', uri=True)
        for (d,) in conn.execute('SELECT DATA FROM RESOURCES'):
            for c in json.loads(d).get('mockup',{}).get('controls',{}).get('control',[]):
                types.add(c.get('typeID'))
        conn.close()
    except Exception: pass
print('\n'.join(sorted(types)))
"
```

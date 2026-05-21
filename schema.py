"""BMPR 2.0 SQLite schema — reverse-engineered from real Balsamiq files.

DO NOT trust the published TRD here. These schemas were verified against
files produced by Balsamiq Wireframes 4.7.x. Key gotchas:

  * INFO uses column name `NAME` (uppercase). Required keys are
    SchemaVersion, ArchiveFormat, ArchiveRevisionUUID, ArchiveAttributes,
    ArchiveRevision — NOT FormatVersion/Notes/etc.
  * BRANCHES has only two columns (ID, ATTRIBUTES). The main branch ID
    is the literal string "Master", not "*".
  * RESOURCES has no TYPE or NAME columns. The wireframe name and kind
    live inside the ATTRIBUTES JSON ("kind": "mockup", "name": "...").
  * THUMBNAILS, USERS, COMMENTS tables must exist (Balsamiq queries them
    on open) but may be empty.
"""

INFO_TABLE_SCHEMA = """
CREATE TABLE INFO (
  NAME  VARCHAR(255) PRIMARY KEY,
  VALUE TEXT
)
"""

BRANCHES_TABLE_SCHEMA = """
CREATE TABLE BRANCHES (
  ID         VARCHAR(255) PRIMARY KEY,
  ATTRIBUTES TEXT
)
"""

RESOURCES_TABLE_SCHEMA = """
CREATE TABLE RESOURCES (
  ID         VARCHAR(255),
  BRANCHID   VARCHAR(255),
  ATTRIBUTES TEXT,
  DATA       LONGTEXT,
  PRIMARY KEY (ID, BRANCHID),
  FOREIGN KEY (BRANCHID) REFERENCES BRANCHES(ID)
)
"""

THUMBNAILS_TABLE_SCHEMA = """
CREATE TABLE THUMBNAILS (
  ID         VARCHAR(255) PRIMARY KEY,
  ATTRIBUTES MEDIUMTEXT
)
"""

USERS_TABLE_SCHEMA = """
CREATE TABLE USERS (
  ID         VARCHAR(255) PRIMARY KEY,
  ATTRIBUTES TEXT
)
"""

COMMENTS_TABLE_SCHEMA = """
CREATE TABLE COMMENTS (
  ID         VARCHAR(255) PRIMARY KEY,
  BRANCHID   VARCHAR(255),
  RESOURCEID VARCHAR(255),
  DATA       LONGTEXT,
  USERID     VARCHAR(255),
  ATTRIBUTES TEXT,
  FOREIGN KEY (USERID) REFERENCES USERS(ID),
  FOREIGN KEY (RESOURCEID, BRANCHID) REFERENCES RESOURCES(ID, BRANCHID)
)
"""

ALL_SCHEMAS: tuple[str, ...] = (
    INFO_TABLE_SCHEMA,
    BRANCHES_TABLE_SCHEMA,
    RESOURCES_TABLE_SCHEMA,
    THUMBNAILS_TABLE_SCHEMA,
    USERS_TABLE_SCHEMA,
    COMMENTS_TABLE_SCHEMA,
)

MAIN_BRANCH_ID = "Master"

# Default skin/font attributes for the Master branch. Mirrors what
# Balsamiq writes for a new project.
DEFAULT_BRANCH_ATTRIBUTES = {
    "fontFace": "Balsamiq Sans",
    "fontSize": 13,
    "linkColor": 545684,
    "selectionColor": 9813234,
    "skinName": "sketch",
}

# Default per-resource ATTRIBUTES for a new wireframe.
def default_resource_attributes(name: str, order: float = 1000000.0) -> dict:
    return {
        "mimeType": "text/vnd.balsamiq.bmml",
        "kind": "mockup",
        "creationDate": 0,
        "trashed": False,
        "name": name,
        "importedFrom": "",
        "order": order,
    }


def default_info_rows(project_name: str = "Balsamiq Project") -> list[tuple[str, str]]:
    """Required INFO rows in the order Balsamiq writes them."""
    import json
    return [
        ("SchemaVersion", "2.0"),
        ("ArchiveFormat", "bmpr"),
        ("ArchiveRevisionUUID", ""),
        ("ArchiveAttributes", json.dumps({"name": project_name})),
        ("ArchiveRevision", "1"),
    ]

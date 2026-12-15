"""Create an empty Fabric notebook in Git format, with its own id and the right blank lines.

Usage: python scripts/new_notebook.py <name>
"""
import json
import pathlib
import re
import sys
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
STARS = "*" * 20
CELL_END = f'''
# METADATA {STARS}

# META {{
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }}
'''
TEXT = f'''# Fabric notebook source

# METADATA {STARS}

# META {{
# META   "kernel_info": {{
# META     "name": "synapse_pyspark"
# META   }},
# META   "dependencies": {{}}
# META }}

# MARKDOWN {STARS}

# # TITLE
#\x20
# What it reads, what it writes, and what happens if it runs twice.

# PARAMETERS CELL {STARS}

day = "2026-01-31"
{CELL_END}
# CELL {STARS}

print(day)
{CELL_END}'''

name = sys.argv[1] if len(sys.argv) == 2 else ""
if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_ ]*", name):
    sys.exit(__doc__)
folder = ROOT / "fabric" / f"{name}.Notebook"
if folder.exists():
    sys.exit(f"It already exists: {folder}")
folder.mkdir(parents=True)
platform = {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
    "metadata": {"type": "Notebook", "displayName": name},
    "config": {"version": "2.0", "logicalId": str(uuid.uuid4())},
}
(folder / ".platform").write_text(json.dumps(platform, indent=2) + "\n", encoding="utf-8", newline="\n")
(folder / "notebook-content.py").write_text(TEXT.replace("TITLE", name), encoding="utf-8", newline="\n")
print(f"Created fabric/{name}.Notebook")

"""Find mistakes in Fabric items saved in Git format. No connection and no extra packages needed.

Usage: python scripts/fabric_check.py [folder] [--fix]     (default folder: fabric)
--fix adds the missing space to empty markdown lines. Everything else is for you to decide.
Exit code 1 if it finds a problem. Lines that start with "note:" are advice and do not fail the check.
"""
import json
import pathlib
import re
import sys

MARKER = re.compile(r"^# (METADATA|CELL|MARKDOWN|PARAMETERS CELL) \*{5,}\s*$")


def read(path):
    return path.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")


def line_of(text, piece):
    return next((n for n, line in enumerate(text.split("\n"), 1) if piece in line), 1)


def check_notebook(text):
    lines = text.split("\n")
    markers = [n for n, line in enumerate(lines) if MARKER.match(line)]
    if not markers or lines[0].strip() != "# Fabric notebook source":
        yield 1, "not a Fabric notebook: the file must start with '# Fabric notebook source' and a '# METADATA' block"
        return
    for position, start in enumerate(markers):
        kind = MARKER.match(lines[start]).group(1)
        end = markers[position + 1] if position + 1 < len(markers) else len(lines)
        blank = 0
        while start + 1 + blank < end and lines[start + 1 + blank] == "":
            blank += 1
        if lines[start - 1] != "":
            yield start + 1, f"leave a blank line before '# {kind}': Fabric cuts the last character of the block above"
        if blank == 0:
            yield start + 2, f"leave a blank line after '# {kind}': Fabric joins the cell to its neighbour and can comment out code"
        elif position == 0 and blank > 1:
            yield start + 2, "leave exactly one blank line after the first '# METADATA': with more, Fabric ignores the block and the notebook loses its lakehouse"
        if kind == "MARKDOWN":
            for n in range(start + 1, end):
                if lines[n] == "#":
                    yield n + 1, "an empty line in a markdown cell is '# ' (hash and one space): after a lone '#', Fabric turns the next line into a heading"
                elif lines[n].startswith("# MARKDOWN "):
                    yield n + 1, "markdown lines start with '# ', not with '# MARKDOWN ': the word MARKDOWN would show up in the text"
                elif lines[n] and not lines[n].startswith("#"):
                    yield n + 1, "markdown lines start with '# ': Fabric cuts the first two characters of this one"
    has_lakehouse = re.search(r'"default_lakehouse":\s*"[^"]+"', text)
    for n, line in enumerate(lines, 1):
        if not has_lakehouse and not line.lstrip().startswith("# ") and re.search(r"CREATE\s+TABLE\s+IF\s+NOT\s+EXISTS\s+delta\s*\.", line, re.I):
            yield n, "CREATE TABLE IF NOT EXISTS delta.`path` fails on the second run without a default lakehouse: check DeltaTable.isDeltaTable first"


def fix_notebook(text):
    """Turn every lone '#' inside a markdown cell into '# '. Editors and tools often strip that space."""
    lines, kind = text.split("\n"), None
    for n, line in enumerate(lines):
        marker = MARKER.match(line)
        kind = marker.group(1) if marker else kind
        if kind == "MARKDOWN" and line == "#":
            lines[n] = "# "
    return "\n".join(lines)


def activities(node):
    if isinstance(node, dict):
        if "name" in node and "type" in node and ("typeProperties" in node or "dependsOn" in node):
            yield node
        for value in node.values():
            yield from activities(value)
    elif isinstance(node, list):
        for value in node:
            yield from activities(value)


def check_pipeline(text):
    definition = json.loads(text)
    found = {activity["name"]: activity for activity in activities(definition)}
    for name, activity in found.items():
        for link in activity.get("dependsOn") or []:
            previous, on = link.get("activity"), set(link.get("dependencyConditions") or [])
            where = line_of(text, f'"{name}"')
            if {"Succeeded", "Completed"} <= on:
                yield where, f"'{name}' waits for '{previous}' with Succeeded and Completed together: the pipeline fails to start. Use Completed and Skipped"
            elif ("Completed" in on or {"Succeeded", "Failed"} <= on) and "Skipped" not in on:
                earlier = (found.get(previous) or {}).get("dependsOn") or []
                if any(set(step.get("dependencyConditions") or []) <= {"Succeeded"} for step in earlier):
                    yield where, f"note: '{name}' will not run when '{previous}' is skipped. If it must always run, add Skipped"
    declared = (definition.get("properties") or {}).get("libraryVariables") or {}
    for alias in sorted(set(re.findall(r"pipeline\(\)\.libraryVariables\.(\w+)", text))):
        if not {"type", "variableName", "libraryName"} <= set(declared.get(alias) or {}):
            yield line_of(text, "libraryVariables." + alias), f"declare '{alias}' in properties.libraryVariables with type, variableName and libraryName"


def check_parameters(root):
    """What a pipeline passes to a notebook only arrives if a parameters cell defines it."""
    notebooks = {}
    for platform in root.rglob("*.Notebook/.platform"):
        notebooks[json.loads(read(platform))["config"]["logicalId"].lower()] = platform.parent / "notebook-content.py"
    for pipeline in root.rglob("pipeline-content.json"):
        for activity in activities(json.loads(read(pipeline))):
            settings = activity.get("typeProperties") or {}
            notebook = notebooks.get(str(settings.get("notebookId")).lower())
            if not notebook or not notebook.exists():
                continue
            kind, cell = None, []
            for line in read(notebook).split("\n"):
                marker = MARKER.match(line)
                kind = marker.group(1) if marker else kind
                if kind == "PARAMETERS CELL" and not marker:
                    cell.append(line)
            missing = [name for name in settings.get("parameters") or {} if not any(re.match(rf"{re.escape(name)}\s*[:=]", line) for line in cell)]
            if missing:
                yield notebook, 1, f"'{activity['name']}' passes {', '.join(missing)}, but no '# PARAMETERS CELL' defines it: Fabric drops the value without a warning"


def check(root):
    root, problems, broken = pathlib.Path(root), [], False
    for path in sorted(root.rglob("*")):
        rule = {"notebook-content.py": check_notebook, "pipeline-content.json": check_pipeline}.get(path.name)
        try:
            if rule:
                problems += [(path, line, message) for line, message in rule(read(path))]
            elif path.name == ".platform":
                json.loads(read(path))["config"]["logicalId"]
        except json.JSONDecodeError as error:
            broken = True
            problems.append((path, error.lineno, f"not valid JSON: {error.msg}"))
        except KeyError as error:
            broken = True
            problems.append((path, 1, f"missing field {error}"))
    return problems if broken else problems + list(check_parameters(root))


if __name__ == "__main__":
    words = [word for word in sys.argv[1:] if word != "--fix"]
    folder = pathlib.Path(words[0] if words else "fabric")
    if not folder.is_dir():
        sys.exit(f"Folder not found: {folder}")
    if "--fix" in sys.argv:
        for path in sorted(folder.rglob("notebook-content.py")):
            old = path.read_bytes().decode("utf-8")
            new = fix_notebook(old.replace("\r\n", "\n"))
            if new != old.replace("\r\n", "\n"):
                path.write_bytes((new.replace("\n", "\r\n") if "\r\n" in old else new).encode("utf-8"))
                print("fixed", path.as_posix())
    result = check(folder)
    for path, line, message in result:
        print(f"{path.as_posix()}:{line}: {message}")
    problems = [message for _, _, message in result if not message.startswith("note:")]
    print(f"{len(problems)} problem{'s' if len(problems) > 1 else ''} found" if problems else "No problems found")
    sys.exit(1 if problems else 0)

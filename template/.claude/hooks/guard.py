"""Stops Claude from changing the production workspace.

Claude Code runs this before every terminal command and every MCP tool call (see .claude/settings.json).
Exit code 2 blocks the call and the text on stderr tells Claude why.
This is a safety net, not a security boundary: also give your account the Viewer role in production.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
READ_FAB = {"ls", "dir", "get", "exists", "export", "desc", "find", "pwd", "open"}
READ_JOB = {"run-list", "run-status"}
READ_LOCAL = {"git", "grep", "rg", "cat", "head", "tail", "ls", "echo", "type", "select-string", "get-content"}
READ_MCP = re.compile(r"(^|_)(get|list|read|search|describe|find|show|docs?)(_|$)", re.I)


def production_names():
    config = json.loads((ROOT / "fabric.config.json").read_text(encoding="utf-8-sig"))
    prod = config.get("production") or {}
    return [str(prod[key]).lower() for key in ("workspace", "id") if prod.get(key)]


def split(command):
    """Break a command line into simple commands. Anything nested (sh -c, $(...)) stays inside one piece."""
    return [part.strip() for part in re.split(r"&&|\|\||[;|\n]", command) if part.strip()]


def only_reads(part):
    if re.search(r"[<>]\(|\$\(|`", part):
        return False
    words = part.split()
    while words and re.match(r"^\w+=", words[0]):
        words = words[1:]
    program = words[0].strip("\"'").lower() if words else ""
    if program in READ_LOCAL:
        return True
    if program != "fab" or len(words) < 2:
        return False
    verb = words[1].lower()
    if verb == "export":  # reading from production is fine, writing the copy into it is not
        target = re.search(r"(?:-o|--output)[ =]+[\"']?(\S+)", part)
        return not (target and ".workspace" in target.group(1).lower())
    if verb == "job":
        return len(words) > 2 and words[2].lower() in READ_JOB
    if verb == "table":
        return len(words) > 2 and words[2].lower() == "schema"
    if verb == "api":
        method = re.search(r"(?:-X|--method)[ =]+(\w+)", part, re.I)
        return not method or method.group(1).lower() == "get"
    return verb in READ_FAB


def reason_to_block(tool, tool_input, names):
    text = json.dumps(tool_input, ensure_ascii=False).lower()
    if re.search(r"deploy\.py\W+production", text):
        return "Blocked: production is published only from the deployment workflow in GitHub Actions."
    if not any(name in text for name in names):
        return None
    if tool.startswith("mcp__"):
        if READ_MCP.search(tool.split("__")[-1]):
            return None
    else:
        command = str(tool_input.get("command") or "")
        risky = [part for part in split(command) if any(name in part.lower() for name in names) and not only_reads(part)]
        if not risky:
            return None
    return ("Blocked: this call names the production workspace and is not a plain read. "
            "Production only changes through the deployment workflow. Make the change in development.")


if __name__ == "__main__":
    try:
        call = json.load(sys.stdin)
        reason = reason_to_block(call.get("tool_name", ""), call.get("tool_input") or {}, production_names())
    except Exception as error:  # if the guard cannot decide, nothing runs
        reason = f"Blocked: the production guard could not run ({type(error).__name__}: {error}). Check fabric.config.json."
    if reason:
        print(reason, file=sys.stderr)
        sys.exit(2)

"""Check that this computer and this project are ready. Changes nothing.

Usage: python scripts/doctor.py
"""
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
failed = 0


def run(*command, **options):
    program = shutil.which(command[0])
    if not program:
        return 127, ""
    try:
        done = subprocess.run([program, *command[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, **options)
        return done.returncode, (done.stdout + done.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, ""


def report(ok, name, fix=""):
    global failed
    failed += not ok
    print(f"  {'OK ' if ok else 'FIX'}  {name}" + ("" if ok else f"\n         {fix}"))


print("Tools")
report(sys.version_info >= (3, 10), f"Python {sys.version_info.major}.{sys.version_info.minor}", "Install Python 3.10 or later: https://www.python.org/downloads/")
report(run("python", "--version")[0] == 0, "'python' works in the terminal", "The production guard starts with 'python'. On macOS or Linux, use python3 in .claude/settings.json instead.")
for name, command, fix in (("Git", ("git", "--version"), "https://git-scm.com/downloads"), ("Claude Code", ("claude", "--version"), "https://code.claude.com/docs/en/setup"),
                           ("Fabric CLI", ("fab", "--version"), "pip install ms-fabric-cli"), ("Azure CLI", ("az", "--version"), "https://learn.microsoft.com/cli/azure/install-azure-cli")):
    report(run(*command)[0] == 0, name, f"Install it: {fix}")
report(all(importlib.util.find_spec(name) for name in ("fabric_cicd", "azure")), "Python packages to deploy", "pip install fabric-cicd azure-identity")
code, extensions = run("code", "--list-extensions")
for extension in ("anthropic.claude-code", "fabric.vscode-fabric"):
    report(extension in extensions.lower(), f"VS Code extension {extension}", f"code --install-extension {extension}")

print("Sign-in")
report("Logged In: True" in run("fab", "auth", "status")[1], "Fabric CLI is signed in", "fab auth login")
report(run("az", "account", "show")[0] == 0, "Azure CLI is signed in", "az login --allow-no-subscriptions")

print("Project")
try:
    config = json.loads((ROOT / "fabric.config.json").read_text(encoding="utf-8-sig"))
    names = [config[key]["workspace"] for key in ("development", "production")]
except Exception as error:
    config, names = {}, ["", ""]
    report(False, "fabric.config.json can be read", f"{type(error).__name__}: {error}")
report(all(names) and names[0] != names[1] and not any(name.startswith("Library_") for name in names), "fabric.config.json has your two workspaces", "Replace Library_Dev and Library_Prod with your own names.")
if not (config.get("production") or {}).get("id"):
    print("  NOTE fabric.config.json has no production workspace id\n         Copy it from the address bar after /groups/. Without it, a call that uses the id gets past the guard.")
rules = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
report(len(rules.splitlines()) <= 200, f"CLAUDE.md is short ({len(rules.splitlines())} lines)", "Keep it under 200 lines: it is read again in every step.")
report((ROOT / ".git").exists(), "The project is a Git repository", "git init -b main")
report(not re.search(r"^\.env", run("git", "ls-files", cwd=ROOT)[1], re.M), "No .env file in Git", "git rm --cached .env")

print("Production guard")
hook = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"][0]["hooks"][0]
command = [hook["command"], *(part.replace("${CLAUDE_PROJECT_DIR}", str(ROOT)) for part in hook["args"])]
call = lambda text: run(*command, input=json.dumps({"tool_name": "Bash", "tool_input": {"command": text}}))[0]
report(call(f"fab rm {names[1]}.Workspace/any.Notebook -f") == 2, "It blocks a delete in production", "Run the command in .claude/settings.json by hand and read the error.")
report(call(f"fab ls {names[1]}.Workspace") == 0, "It lets you read production", "Check fabric.config.json.")

print(f"\n{failed} {'thing' if failed == 1 else 'things'} to fix" if failed else "\nReady")
sys.exit(1 if failed else 0)

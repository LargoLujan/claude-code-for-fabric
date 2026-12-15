import importlib.util, json, pathlib, subprocess, sys
import pytest

HOOK = pathlib.Path(__file__).parents[1] / "template/.claude/hooks/guard.py"
spec = importlib.util.spec_from_file_location("guard", HOOK); guard = importlib.util.module_from_spec(spec); spec.loader.exec_module(guard)
NAMES = ["library_prod", "11111111-2222-3333-4444-555555555555"]
blocked = lambda command, tool="Bash": guard.reason_to_block(tool, {"command": command}, NAMES) is not None

@pytest.mark.parametrize("command", [
    "fab ls Library_Prod.Workspace", "fab get Library_Prod.Workspace/nb.Notebook -q displayName", "fab export Library_Prod.Workspace/nb.Notebook -o out -f",
    "fab job run-list Library_Prod.Workspace/pl.DataPipeline", "fab api workspaces/11111111-2222-3333-4444-555555555555/items", "grep -r Library_Prod .", "git commit -m 'Explain Library_Prod'",
    "fab import Library_Dev.Workspace/nb.Notebook -i nb.Notebook -f", "fab rm Library_Dev.Workspace/tmp_x.Notebook -f", "fab ls Library_Prod.Workspace | head -5", "python scripts/deploy.py development", "fab ls Library_Prod.Workspace | Select-String tmp_"])
def test_allowed(command): assert not blocked(command)

@pytest.mark.parametrize("command", [
    "fab rm Library_Prod.Workspace/nb.Notebook -f", "fab import Library_Prod.Workspace/nb.Notebook -i nb.Notebook -f", "fab set Library_Prod.Workspace/nb.Notebook -q description -i x", "fab job run Library_Prod.Workspace/pl.DataPipeline",
    "fab cd library_prod.workspace", "fab ls Library_Prod.Workspace && fab rm Library_Prod.Workspace/nb.Notebook", "/usr/local/bin/fab rm Library_Prod.Workspace/nb.Notebook", "bash -c 'fab rm Library_Prod.Workspace/nb.Notebook'",
    "fab api -X delete workspaces/11111111-2222-3333-4444-555555555555/items/1", "python deploy.py --workspace Library_Prod", "echo $(fab rm Library_Prod.Workspace/nb.Notebook)", "X=1 fab rm Library_Prod.Workspace/nb.Notebook",
    "az rest --method delete --url https://api.fabric.microsoft.com/v1/workspaces/11111111-2222-3333-4444-555555555555", "fab cp Library_Dev.Workspace/nb.Notebook Library_Prod.Workspace/nb.Notebook",
    "python scripts/deploy.py production", "py .\\scripts\\deploy.py production", "python3 scripts/deploy.py 'production'", "fab export Library_Dev.Workspace/nb.Notebook -o /Library_Prod.Workspace/lh.Lakehouse/Files -f",
    "Remove-Item x; fab rm Library_Prod.Workspace/nb.Notebook -f", "& fab rm Library_Prod.Workspace/nb.Notebook -f", "Invoke-RestMethod -Method Delete https://api.fabric.microsoft.com/v1/workspaces/11111111-2222-3333-4444-555555555555"])
def test_blocked(command): assert blocked(command) and blocked(command, "PowerShell")

def test_mcp():
    assert guard.reason_to_block("mcp__fabric__list_items", {"workspace": "Library_Prod"}, NAMES) is None
    assert guard.reason_to_block("mcp__fabric__delete_item", {"workspace": "Library_Prod"}, NAMES)

def run(payload): return subprocess.run([sys.executable, str(HOOK)], input=payload, capture_output=True, text=True)
def test_as_hook():
    assert run(json.dumps({"tool_name": "Bash", "tool_input": {"command": "fab rm Library_Prod.Workspace/a.Notebook"}})).returncode == 2
    assert run(json.dumps({"tool_name": "Bash", "tool_input": {"command": "fab ls"}})).returncode == 0
def test_broken_input_blocks(): assert run("not json").returncode == 2

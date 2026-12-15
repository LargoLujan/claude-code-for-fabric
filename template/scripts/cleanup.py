"""List the temporary items in the development workspace. Deletes them only with --delete."""
import json
import pathlib
import shutil
import subprocess
import sys

config = json.loads((pathlib.Path(__file__).resolve().parents[1] / "fabric.config.json").read_text(encoding="utf-8-sig"))
workspace, prefix = config["development"]["workspace"], config.get("test_prefix") or ""
if len(prefix) < 3:
    sys.exit("test_prefix in fabric.config.json is too short: refusing to match that many items.")


def fab(*args):
    run = subprocess.run([shutil.which("fab") or "fab", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode:
        sys.exit((run.stderr or run.stdout).strip())
    return run.stdout


items = [line.strip() for line in fab("ls", f"{workspace}.Workspace").splitlines() if line.strip().startswith(prefix)]
items = [item for item in items if not item.endswith(".SQLEndpoint")]  # these go away with their lakehouse
print(f"{len(items)} temporary items in {workspace}:", *items, sep="\n  ")
if "--delete" in sys.argv:
    for item in items:
        fab("rm", f"{workspace}.Workspace/{item}", "-f")
        print("deleted", item)

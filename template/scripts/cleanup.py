"""List the temporary items in the development workspace. Deletes them only with --delete.

Usage: python scripts/cleanup.py [--delete]
"""
import json
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def fab(*args):
    run = subprocess.run([shutil.which("fab") or "fab", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return run.returncode == 0, (run.stdout if run.returncode == 0 else run.stderr or run.stdout).strip()


def temporary(listing, prefix):
    """Items that start with the prefix, in a safe order: what calls other items goes first."""
    items = [line.strip() for line in listing.splitlines() if line.strip().startswith(prefix)]
    items = [item for item in items if not item.endswith(".SQLEndpoint")]  # these go away with their lakehouse
    order = {"Report": 0, "DataPipeline": 0, "SemanticModel": 1, "Notebook": 2}
    return sorted(items, key=lambda item: (order.get(item.rsplit(".", 1)[-1], 3), item))


def main(delete, call=fab):
    config = json.loads((ROOT / "fabric.config.json").read_text(encoding="utf-8-sig"))
    workspace, prefix = config["development"]["workspace"], config.get("test_prefix") or ""
    if len(prefix) < 3:
        sys.exit("test_prefix in fabric.config.json is too short: refusing to match that many items.")
    if workspace.lower() == config["production"]["workspace"].lower():
        sys.exit("Development and production are the same workspace: refusing to delete anything.")
    ok, listing = call("ls", f"{workspace}.Workspace")
    if not ok:
        sys.exit(listing)
    items = temporary(listing, prefix)
    print(f"{len(items)} temporary {'item' if len(items) == 1 else 'items'} in {workspace}:", *items, sep="\n  ")
    failed = []
    for item in items if delete else []:
        ok, message = call("rm", f"{workspace}.Workspace/{item}", "-f")
        print("deleted" if ok else "FAILED ", item, "" if ok else "- " + message.splitlines()[0])
        failed += [] if ok else [item]
    if failed:
        sys.exit(f"{len(failed)} items are still there. Run it again, or delete them in Fabric.")


if __name__ == "__main__":
    main("--delete" in sys.argv[1:])

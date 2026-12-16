"""Publish fabric/ to one workspace with fabric-cicd. Runs in the deployment workflow, not from Claude.

Usage: python scripts/deploy.py development|production
Sign in first: `az login` on your machine, or azure/login in GitHub Actions.
"""
import json
import os
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parents[1]
environment = sys.argv[1] if len(sys.argv) == 2 else ""
config = json.loads((root / "fabric.config.json").read_text(encoding="utf-8-sig"))
if environment not in ("development", "production"):
    sys.exit(__doc__)
if environment == "production" and os.environ.get("GITHUB_ACTIONS") != "true":
    sys.exit("Production is published only from the deployment workflow in GitHub Actions.")
if environment == "production":
    prefix = config.get("test_prefix") or "tmp_"
    names = [json.loads(p.read_text(encoding="utf-8-sig"))["metadata"]["displayName"] for p in (root / "fabric").rglob(".platform")]
    temporary = sorted(name for name in names if name.startswith(prefix))
    if temporary:
        sys.exit(f"Nothing was published. Temporary items in fabric/: {', '.join(temporary)}. Rename the ones that stay and delete the rest.")

from azure.identity import AzureCliCredential  # imported here so the checks above need no packages
from fabric_cicd import FabricWorkspace, publish_all_items

target = FabricWorkspace(
    workspace_name=config[environment]["workspace"],
    environment=environment,
    repository_directory=str(root / "fabric"),
    item_type_in_scope=["Lakehouse", "Environment", "VariableLibrary", "Notebook", "DataPipeline", "SemanticModel", "Report"],
    token_credential=AzureCliCredential(),
)
publish_all_items(target)

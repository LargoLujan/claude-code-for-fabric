"""Publish fabric/ to one workspace with fabric-cicd. Runs in the deployment workflow, not from Claude.

Usage: python scripts/deploy.py development|production
Sign in first: `az login` on your machine, or azure/login in GitHub Actions.
"""
import json
import pathlib
import sys

from azure.identity import AzureCliCredential
from fabric_cicd import FabricWorkspace, publish_all_items

root = pathlib.Path(__file__).resolve().parents[1]
environment = sys.argv[1] if len(sys.argv) == 2 else ""
config = json.loads((root / "fabric.config.json").read_text(encoding="utf-8-sig"))
if environment not in ("development", "production"):
    sys.exit(__doc__)

target = FabricWorkspace(
    workspace_name=config[environment]["workspace"],
    environment=environment,
    repository_directory=str(root / "fabric"),
    item_type_in_scope=["Lakehouse", "Environment", "VariableLibrary", "Notebook", "DataPipeline", "SemanticModel", "Report"],
    token_credential=AzureCliCredential(),
)
publish_all_items(target)

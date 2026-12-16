import json, os, pathlib, shutil, subprocess, sys

SCRIPT = pathlib.Path(__file__).parents[1] / "template/scripts/deploy.py"

def test_production_only_from_the_workflow():
    run = subprocess.run([sys.executable, str(SCRIPT), "production"], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"})
    assert run.returncode == 1 and "deployment workflow" in run.stderr

def deploy(tmp_path, environment, *names):
    """Run the script in a small project, with stand-ins for the two packages that talk to Azure and Fabric."""
    for name in names:
        item = tmp_path / f"fabric/{name}.Notebook"
        item.mkdir(parents=True)
        (item / ".platform").write_text(json.dumps({"metadata": {"type": "Notebook", "displayName": name}}), encoding="utf-8")
    (tmp_path / "scripts").mkdir()
    shutil.copy(SCRIPT, tmp_path / "scripts/deploy.py")
    (tmp_path / "fabric.config.json").write_text(json.dumps({"development": {"workspace": "Dev"}, "production": {"workspace": "Prod"}, "test_prefix": "tmp_"}), encoding="utf-8")
    (tmp_path / "fake/azure").mkdir(parents=True)
    (tmp_path / "fake/azure/__init__.py").write_text("")
    (tmp_path / "fake/azure/identity.py").write_text("AzureCliCredential = object")
    (tmp_path / "fake/fabric_cicd.py").write_text("FabricWorkspace = dict\ndef publish_all_items(target): print('published to', target['workspace_name'])")
    return subprocess.run([sys.executable, str(tmp_path / "scripts/deploy.py"), environment], capture_output=True, text=True, env={**os.environ, "GITHUB_ACTIONS": "true", "PYTHONPATH": str(tmp_path / "fake")})

def test_temporary_items_never_reach_production(tmp_path):
    run = deploy(tmp_path, "production", "Loans", "tmp_loans_test")
    assert run.returncode == 1 and "tmp_loans_test" in run.stderr and "Loans," not in run.stderr and "published" not in run.stdout

def test_production_without_temporary_items(tmp_path):
    run = deploy(tmp_path, "production", "Loans")
    assert run.returncode == 0 and "published to Prod" in run.stdout

def test_development_accepts_temporary_items(tmp_path):
    run = deploy(tmp_path, "development", "tmp_loans_test")
    assert run.returncode == 0 and "published to Dev" in run.stdout

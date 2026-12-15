import os, pathlib, subprocess, sys

SCRIPT = pathlib.Path(__file__).parents[1] / "template/scripts/deploy.py"

def test_production_only_from_the_workflow():
    run = subprocess.run([sys.executable, str(SCRIPT), "production"], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"})
    assert run.returncode == 1 and "deployment workflow" in run.stderr

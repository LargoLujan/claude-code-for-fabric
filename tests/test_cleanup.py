import importlib.util, json, pathlib
import pytest

spec = importlib.util.spec_from_file_location("cleanup", pathlib.Path(__file__).parents[1] / "template/scripts/cleanup.py"); cleanup = importlib.util.module_from_spec(spec); spec.loader.exec_module(cleanup)
LIST = "Sales.Lakehouse\ntmp_a.Notebook\ntmp_lh.Lakehouse\ntmp_lh.SQLEndpoint\ntmp_run.DataPipeline\nmy tmp_x.Notebook\n"

@pytest.fixture
def project(tmp_path, monkeypatch):
    def write(**change): (tmp_path / "fabric.config.json").write_text(json.dumps({"development": {"workspace": "Dev"}, "production": {"workspace": "Prod"}, "test_prefix": "tmp_", **change}))
    write(); monkeypatch.setattr(cleanup, "ROOT", tmp_path); return write

def fake(fails=()):
    calls = []
    def call(*args): calls.append(args); return (True, LIST) if args[0] == "ls" else (not any(f in args[1] for f in fails), "error")
    return calls, call

def test_only_lists_by_default(project): calls, call = fake(); cleanup.main(False, call); assert [c[0] for c in calls] == ["ls"]
def test_deletes_only_the_prefix_and_pipelines_first(project):
    calls, call = fake(); cleanup.main(True, call); assert [c[1] for c in calls[1:]] == ["Dev.Workspace/tmp_run.DataPipeline", "Dev.Workspace/tmp_a.Notebook", "Dev.Workspace/tmp_lh.Lakehouse"]
def test_one_failure_does_not_stop_the_rest(project):
    calls, call = fake(fails=["tmp_run"])
    with pytest.raises(SystemExit, match="1 items"): cleanup.main(True, call)
    assert len(calls) == 4
@pytest.mark.parametrize("change", [{"test_prefix": ""}, {"test_prefix": "t"}, {"production": {"workspace": "dev"}}])
def test_refuses_when_unsafe(project, change):
    project(**change); calls, call = fake()
    with pytest.raises(SystemExit, match="refusing"): cleanup.main(True, call)
    assert not calls

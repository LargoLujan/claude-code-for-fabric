import importlib.util, json, pathlib
import pytest

spec = importlib.util.spec_from_file_location("fabric_check", pathlib.Path(__file__).parents[1] / "template/scripts/fabric_check.py"); fc = importlib.util.module_from_spec(spec); spec.loader.exec_module(fc)
S = "*" * 20; META = f"# METADATA {S}\n\n# META {{}}\n"
GOOD = f"# Fabric notebook source\n\n{META}\n# MARKDOWN {S}\n\n# # Title\n# \n# Text\n\n# PARAMETERS CELL {S}\n\nday = \"2026-11-30\"\n\n{META}\n# CELL {S}\n\nx = 1\n\n{META}"
says = lambda text: " | ".join(message for _, message in fc.check_notebook(text))

def test_good_notebook(): assert says(GOOD) == ""
def test_bare_magic_is_fine(): assert says(GOOD.replace("x = 1", "%%sql\nSELECT 1")) == ""  # Fabric adds "# MAGIC" itself

@pytest.mark.parametrize("old, new, expected", [
    ("# \n# Text", "#\n# Text", "into a heading"), ("# # Title", "# MARKDOWN # Title", "not with '# MARKDOWN '"), ("# Text", "Text", "first two characters"),
    (f"# CELL {S}\n\nx", f"# CELL {S}\nx", "blank line after '# CELL'"), (f"source\n\n# METADATA {S}\n\n", f"source\n\n# METADATA {S}\n\n\n", "exactly one"),
    ("x = 1", 'spark.sql(f"CREATE TABLE IF NOT EXISTS delta.`{path}` (id INT)")', "second run"), ("# Fabric notebook source", "print(1)", "not a Fabric notebook")])
def test_bad_notebook(old, new, expected): assert old in GOOD and expected in says(GOOD.replace(old, new, 1))

def pipeline(conditions, extra=None):
    step = lambda name, after=(): {"name": name, "type": "TridentNotebook", "dependsOn": [{"activity": a, "dependencyConditions": c} for a, c in after], "typeProperties": {"notebookId": "n1"}}
    return json.dumps({"properties": {"activities": [step("Start"), step("Load", [("Start", ["Succeeded"])]), step("Close", [("Load", conditions)])], **(extra or {})}})
@pytest.mark.parametrize("conditions, expected", [(["Completed", "Skipped"], ""), (["Succeeded"], ""), (["Failed"], ""), (["Succeeded", "Failed", "Skipped"], ""), (["Completed"], "will not run"), (["Succeeded", "Completed"], "fails to start")])
def test_pipeline_links(conditions, expected):
    result = " | ".join(m for _, m in fc.check_pipeline(pipeline(conditions))); assert expected in result and bool(result) == bool(expected)

def test_library_variables():
    text = pipeline(["Succeeded"]).replace('"notebookId": "n1"', '"notebookId": "@pipeline().libraryVariables.nb"', 1); assert "declare 'nb'" in str(list(fc.check_pipeline(text)))
    ok = json.loads(text); ok["properties"]["libraryVariables"] = {"nb": {"type": "String", "variableName": "nb", "libraryName": "VL"}}; assert not list(fc.check_pipeline(json.dumps(ok)))

def project(tmp_path, cell):
    nb, pl = tmp_path / "a.Notebook", tmp_path / "p.DataPipeline"; nb.mkdir(); pl.mkdir(); (nb / ".platform").write_text('{"config": {"logicalId": "N1"}}'); (nb / "notebook-content.py").write_text(GOOD.replace("PARAMETERS CELL", cell), encoding="utf-8")
    (pl / "pipeline-content.json").write_text(json.dumps({"properties": {"activities": [{"name": "Run", "type": "TridentNotebook", "typeProperties": {"notebookId": "n1", "parameters": {"day": {}}}}]}})); return fc.check(tmp_path)
def test_parameters(tmp_path): assert project(tmp_path, "PARAMETERS CELL") == []
def test_parameters_missing(tmp_path): assert "drops the value" in str(project(tmp_path, "CELL"))
def test_broken_json(tmp_path): (tmp_path / "pipeline-content.json").write_text("{"); assert "not valid JSON" in str(fc.check(tmp_path))
def test_table_by_path_is_fine_with_a_default_lakehouse():
    text = GOOD.replace("x = 1", 'spark.sql(f"CREATE TABLE IF NOT EXISTS delta.`{path}` (id INT)")').replace("# META {}", '# META {"dependencies": {"lakehouse": {"default_lakehouse": "a1"}}}', 1); assert says(text) == ""
def test_notes_do_not_fail(tmp_path):
    import subprocess, sys
    (tmp_path / "pipeline-content.json").write_text(pipeline(["Completed"])); run = subprocess.run([sys.executable, fc.__file__, str(tmp_path)], capture_output=True, text=True); assert run.returncode == 0 and "note:" in run.stdout

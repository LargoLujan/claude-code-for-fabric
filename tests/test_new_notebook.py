import pathlib, shutil, subprocess, sys

T = pathlib.Path(__file__).parents[1] / "template/scripts"

def run(root, script, *args): return subprocess.run([sys.executable, str(root / "scripts" / script), *args], cwd=root, capture_output=True, text=True)

def test_new_notebook_passes_the_check_and_is_not_overwritten(tmp_path):
    shutil.copytree(T, tmp_path / "scripts"); assert run(tmp_path, "new_notebook.py", "sales").returncode == 0
    assert run(tmp_path, "fabric_check.py", "fabric").returncode == 0 and run(tmp_path, "new_notebook.py", "sales").returncode == 1

def test_names_cannot_leave_the_folder(tmp_path):
    shutil.copytree(T, tmp_path / "scripts"); assert run(tmp_path, "new_notebook.py", "../x").returncode == 1

def test_fix_adds_the_space_only_in_markdown(tmp_path):
    shutil.copytree(T, tmp_path / "scripts"); run(tmp_path, "new_notebook.py", "sales"); file = tmp_path / "fabric/sales.Notebook/notebook-content.py"
    good = file.read_bytes(); file.write_bytes(good.replace(b"\n# \n", b"\n#\n").replace(b"print(day)", b"#\nprint(day)")); assert run(tmp_path, "fabric_check.py", "fabric").returncode == 1
    assert run(tmp_path, "fabric_check.py", "fabric", "--fix").returncode == 0 and file.read_bytes() == good.replace(b"print(day)", b"#\nprint(day)")

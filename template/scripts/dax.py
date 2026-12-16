"""Run a DAX query on a semantic model in the development workspace and print the rows.

Usage: python scripts/dax.py "<model name>" "EVALUATE ROW(\"Total\", [My Measure])" [--refresh]
       python scripts/dax.py "<model name>" query.dax
--refresh loads the data of the model first. Prints at most 20 rows.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]


def fab(*args):
    run = subprocess.run([shutil.which("fab") or "fab", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode:
        sys.exit((run.stderr or run.stdout).strip())
    return run.stdout.strip()


def power_bi(path, body=None):
    if body is None:
        answer = fab("api", "-A", "powerbi", path)
    else:
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder, "body.json")
            file.write_text(json.dumps(body), encoding="utf-8")
            answer = fab("api", "-A", "powerbi", "-X", "post", path, "-i", str(file))
    answer = json.loads(answer)
    if answer["status_code"] >= 400:
        sys.exit(json.dumps(answer["text"], indent=2)[:1500])
    return answer["text"]


def main(model, query, refresh):
    workspace = json.loads((ROOT / "fabric.config.json").read_text(encoding="utf-8-sig"))["development"]["workspace"]
    group = fab("get", f"{workspace}.Workspace", "-q", "id")
    dataset = fab("get", f"{workspace}.Workspace/{model}.SemanticModel", "-q", "id")
    base = f"groups/{group}/datasets/{dataset}"
    if refresh:
        power_bi(f"{base}/refreshes", {"type": "Full"})
        for _ in range(60):
            time.sleep(5)
            status = power_bi(f"{base}/refreshes?$top=1")["value"][0]["status"]
            if status != "Unknown":  # Unknown means it is still running
                break
        print("Refresh:", status)
        if status != "Completed":
            sys.exit(1)
    rows = power_bi(f"{base}/executeQueries", {"queries": [{"query": query}], "serializerSettings": {"includeNulls": True}})["results"][0]["tables"][0]["rows"]
    for row in rows[:20]:
        print(" | ".join(f"{name.split('[')[-1].rstrip(']')}: {value}" for name, value in row.items()))
    print(f"({len(rows)} {'row' if len(rows) == 1 else 'rows'})" if len(rows) <= 20 else f"(first 20 of {len(rows)} rows)")


if __name__ == "__main__":
    words = [word for word in sys.argv[1:] if word != "--refresh"]
    if len(words) != 2:
        sys.exit(__doc__)
    file = pathlib.Path(words[1]) if words[1].lower().endswith(".dax") else None
    main(words[0], file.read_text(encoding="utf-8-sig") if file else words[1], "--refresh" in sys.argv)

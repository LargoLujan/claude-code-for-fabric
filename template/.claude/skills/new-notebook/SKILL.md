---
name: new-notebook
description: Create a Fabric notebook in Git format
disable-model-invocation: true
---
Create the Fabric notebook described here: $ARGUMENTS

1. Ask for whatever is missing: source table, target table, key, and whether it runs every day.
2. Look at one existing notebook under `fabric/` and follow its style.
3. Run `python scripts/new_notebook.py <name>`. It creates the folder, the id and the cells. Then edit `notebook-content.py`.
4. Run `python scripts/fabric_check.py fabric --fix` and solve what it still reports.
5. Offer to import it into development as `tmp_<name>` (`fab import <workspace>.Workspace/tmp_<name>.Notebook -i fabric/<name>.Notebook --format .py -f`) and run it. Wait for a yes.
6. Finish with what was tested and what was not.

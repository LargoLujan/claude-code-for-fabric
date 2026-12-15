# Fabric project

Microsoft Fabric items live in `fabric/`, in the format Fabric's Git integration uses. Workspace names are in `fabric.config.json`.

## How we work
- Development is the only workspace you change. Production changes only through the deployment workflow.
- Before writing to Fabric, say which item you will create or change and in which workspace.
- Use `fab` (Fabric CLI) to talk to Fabric. `fab <command> --help` is the reference; do not guess flags.
- Give every temporary item the prefix `tmp_` so `/cleanup` can find it.
- After editing anything under `fabric/`, run `python scripts/fabric_check.py fabric` and fix what it reports.
- If you could not run or load something, say so. Do not report it as tested.
- Never print tokens, connection strings or real data rows in files, commits or pull requests.

## Fabric rules that are easy to break
- In a `# MARKDOWN` cell every line starts with `# `. An empty line is `# ` (hash and one space), never a lone `#`.
- To create a Delta table by path, check first with `DeltaTable.isDeltaTable(spark, path)`. ``CREATE TABLE IF NOT EXISTS delta.`path` `` fails on the second run when the notebook has no default lakehouse.
- An activity that must always run depends on the previous one with `["Completed", "Skipped"]`. Never put `Succeeded` and `Completed` together: the pipeline does not start.
- A value a pipeline passes to a notebook only arrives if a `# PARAMETERS CELL` defines it.

## Saving context
- Read the part of a file you need, not the whole file. Ask for counts and schemas before rows.
- For a new subject, suggest starting a new conversation.

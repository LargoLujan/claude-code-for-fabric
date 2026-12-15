---
name: check
description: Review the Fabric items that changed before a pull request
disable-model-invocation: true
---
Review the changes in this branch before the pull request.

1. Run `python scripts/fabric_check.py fabric`.
2. Read the diff against `main` and look for: hard-coded workspace or lakehouse ids, real data, writes that lose rows when run twice, and columns renamed or removed that a report may use.
3. List what you found, most serious first, with file and line. Say clearly if there is nothing.
4. Do not fix anything until I choose what to fix.

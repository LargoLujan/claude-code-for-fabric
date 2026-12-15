---
name: cleanup
description: Delete the temporary items left in the development workspace
disable-model-invocation: true
---
1. Run `python scripts/cleanup.py` (it only lists) and show me the list.
2. Wait for my yes. Then run `python scripts/cleanup.py --delete`.
3. Run `git status` and `git branch --merged main`, and tell me which local files and branches are no longer needed. Delete none of them without asking.

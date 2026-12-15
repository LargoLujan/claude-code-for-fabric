---
name: ship
description: Commit the finished work and open the pull request
disable-model-invocation: true
---
1. Run `python scripts/fabric_check.py fabric`. Stop if it reports a problem.
2. Show me the files that will be committed. Leave out anything unrelated to this task.
3. Commit on a branch, never on `main`, with a message that says what changes for whoever uses the data.
4. Ask before pushing. Then open the pull request with: what changes, how it was tested, what was not tested, and how to undo it.

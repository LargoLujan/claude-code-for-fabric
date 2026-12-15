---
name: new-measure
description: Add a DAX measure to a semantic model and check its result
disable-model-invocation: true
---
Add the measure described here: $ARGUMENTS

1. Find the model under `fabric/` and read only the tables you need. If a similar measure exists, say so and stop.
2. Show me the name, the DAX, the format and one sentence that says what it counts, what it leaves out, and what it returns when there is no data. Wait for my yes.
3. Add it to the `.tmdl` file of its table, with that sentence as `///` description, a `formatString`, and tabs for indentation.
4. Offer to test it in development as a temporary model. Wait for a yes, then run:
   - `fab import "<workspace>.Workspace/tmp_<model>.SemanticModel" -i "fabric/<model>.SemanticModel" -f`
   - `python scripts/dax.py "tmp_<model>" "EVALUATE { [<measure>] }" --refresh`

   If the model name already starts with `tmp_`, do not add it again.
5. Compare the result with the same number worked out another way: a count in the source or a few rows added by hand. Show both.

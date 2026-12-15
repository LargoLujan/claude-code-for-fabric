# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {}
# META }

# MARKDOWN ********************

# # Clean loans
# 
# Builds a few invented library loans, removes duplicates, marks the late ones and writes them to the lakehouse. It can run twice: the result is the same.

# PARAMETERS CELL ********************

day = "2026-11-30"
lakehouse = "tmp_library_lh"

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from datetime import date

from delta.tables import DeltaTable
from pyspark.sql import functions as F

today = date.fromisoformat(day)
base = notebookutils.lakehouse.getWithProperties(lakehouse)["properties"]["abfsPath"]
target = f"{base}/Tables/loans"

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

rows = [
    (1, "North", "2026-11-01", "2026-11-15", "2026-11-20"),
    (2, "North", "2026-11-05", "2026-11-19", "2026-11-12"),
    (2, "North", "2026-11-05", "2026-11-19", "2026-11-12"),
    (3, "South", "2026-11-10", "2026-11-24", None),
    (4, "South", "2026-11-28", "2026-12-12", None),
]
loans = (
    spark.createDataFrame(rows, "LoanId INT, Branch STRING, LoanDate STRING, DueDate STRING, ReturnDate STRING")
    .dropDuplicates(["LoanId"])
    .withColumns({name: F.to_date(name) for name in ("LoanDate", "DueDate", "ReturnDate")})
    .withColumn("IsLate", F.coalesce("ReturnDate", F.lit(today)) > F.col("DueDate"))
)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

if DeltaTable.isDeltaTable(spark, target):
    (
        DeltaTable.forPath(spark, target).alias("old")
        .merge(loans.alias("new"), "old.LoanId = new.LoanId")
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )
else:
    loans.write.format("delta").save(target)

result = spark.read.format("delta").load(target)
summary = {"day": day, "loans": result.count(), "late": result.filter("IsLate").count()}
print(summary)
notebookutils.notebook.exit(str(summary))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

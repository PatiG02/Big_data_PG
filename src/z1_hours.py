import sys
from pyspark.sql import SparkSession, functions as F

mode = sys.argv[1] if len(sys.argv) > 1 else "jan"

spark = SparkSession.builder.appName(f"z1-hours-{mode}").getOrCreate()

if mode == "year":
    trips = spark.read.parquet("s3a://taxi/parquet/")
else:
    trips = spark.read.parquet("s3a://taxi/parquet/yellow_tripdata_2024-01.parquet")

hours = (
    trips
    .withColumn("hour", F.hour("tpep_pickup_datetime"))
    .withColumn(
        "duration_min",
        (F.unix_timestamp("tpep_dropoff_datetime") - F.unix_timestamp("tpep_pickup_datetime")) / 60.0
    )
)

rows = (
    hours.groupBy("hour")
    .agg(
        F.count("*").alias("cnt"),
        F.median("duration_min").alias("med_min"),
        F.median("trip_distance").alias("med_miles"),
    )
    .orderBy("hour")
    .collect()
)

for r in rows:
    print(f"{r['hour']}\t{r['cnt']}\t{r['med_min']:.2f}\t{r['med_miles']:.2f}")

spark.stop()

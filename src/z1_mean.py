import sys
import time
from pyspark.sql import SparkSession, functions as F

fmt = sys.argv[1] if len(sys.argv) > 1 else "parquet"
sleep_sec = float(sys.argv[2]) if len(sys.argv) > 2 else 0

spark = SparkSession.builder.appName(f"z1-mean-{fmt}").getOrCreate()

if fmt == "csv":
    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv("hdfs://namenode:9000/csv/")
    )
else:
    df = spark.read.parquet("hdfs://namenode:9000/taxi/yellow_tripdata_2024-01.parquet")

rows = (
    df.groupBy("PULocationID")
    .agg(F.avg("trip_distance").alias("mean_dist"), F.count("*").alias("cnt"))
    .collect()
)

for r in rows:
    print(f"{r['PULocationID']}\t{r['mean_dist']:.4f}\t{r['cnt']}")

time.sleep(sleep_sec)
spark.stop()

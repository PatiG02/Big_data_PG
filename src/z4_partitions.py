import sys
from pyspark.sql import SparkSession, functions as F

mode = sys.argv[1] if len(sys.argv) > 1 else "raw"

spark = SparkSession.builder.appName(f"z4-partitions-{mode}").getOrCreate()

if mode == "write":
    df = (
        spark.read.parquet("s3a://taxi/parquet/")
        .withColumn("year", F.year("tpep_pickup_datetime"))
        .withColumn("month", F.month("tpep_pickup_datetime"))
    )
    df.write.mode("overwrite").partitionBy("year", "month").parquet("s3a://taxi/by-month/")
    print("Zapisano partycje do s3a://taxi/by-month/")

elif mode == "raw":
    df = spark.read.parquet("s3a://taxi/parquet/")
    march = df.filter(
        (F.year("tpep_pickup_datetime") == 2024) &
        (F.month("tpep_pickup_datetime") == 3)
    )
    res = march.agg(F.count("*").alias("trips"), F.avg("trip_distance").alias("mean_dist"))
    r = res.collect()[0]
    print(f"trips: {r['trips']}\tmean: {r['mean_dist']:.4f}")
    res.explain()

elif mode == "split":
    df = spark.read.parquet("s3a://taxi/by-month/")
    march = df.filter((F.col("year") == 2024) & (F.col("month") == 3))
    res = march.agg(F.count("*").alias("trips"), F.avg("trip_distance").alias("mean_dist"))
    r = res.collect()[0]
    print(f"trips: {r['trips']}\tmean: {r['mean_dist']:.4f}")
    res.explain()

spark.stop()

from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("z2-median").getOrCreate()

df = spark.read.parquet("hdfs://namenode:9000/taxi/yellow_tripdata_2024-01.parquet")

rows = (
    df.groupBy("PULocationID")
    .agg(
        F.median("trip_distance").alias("med_exact"),
        F.percentile_approx("trip_distance", 0.5).alias("med_approx"),
        F.count("*").alias("cnt"),
    )
    .orderBy("PULocationID")
    .collect()
)

for r in rows:
    print(f"{r['PULocationID']}\t{r['med_exact']:.4f}\t{r['cnt']}\t{r['med_approx']:.4f}")

spark.stop()

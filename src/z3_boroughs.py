from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("z3-boroughs").getOrCreate()

trips = spark.read.parquet("s3a://taxi/parquet/")
zones = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv("s3a://taxi/zones/taxi_zone_lookup.csv")
)

joined = trips.join(zones, trips["PULocationID"] == zones["LocationID"], "inner")

by_borough = (
    joined.groupBy("Borough")
    .agg(
        F.count("*").alias("cnt"),
        F.median("trip_distance").alias("med_dist"),
    )
    .orderBy(F.desc("cnt"))
)

print("=== PLAN ZAPYTANIA (BOROUGHS) ===")
by_borough.explain()

print("\n=== DZIELNICE ===")
for r in by_borough.collect():
    print(f"{r['Borough']}\t{r['cnt']}\t{r['med_dist']:.2f}")

top_zones = (
    joined.groupBy("Zone")
    .agg(F.count("*").alias("cnt"))
    .orderBy(F.desc("cnt"))
    .limit(10)
)

print("\n=== TOP 10 STREF ===")
for r in top_zones.collect():
    print(f"{r['Zone']}\t{r['cnt']}")

spark.stop()

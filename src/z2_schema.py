import sys
from pyspark.sql import SparkSession, functions as F

mode = sys.argv[1] if len(sys.argv) > 1 else "ddl"

spark = SparkSession.builder.appName(f"z2-schema-{mode}").getOrCreate()

DDL_SCHEMA = """
    VendorID INT,
    tpep_pickup_datetime TIMESTAMP,
    tpep_dropoff_datetime TIMESTAMP,
    passenger_count BIGINT,
    trip_distance DOUBLE,
    RatecodeID BIGINT,
    store_and_fwd_flag STRING,
    PULocationID INT,
    DOLocationID INT,
    payment_type BIGINT,
    fare_amount DOUBLE,
    extra DOUBLE,
    mta_tax DOUBLE,
    tip_amount DOUBLE,
    tolls_amount DOUBLE,
    improvement_surcharge DOUBLE,
    total_amount DOUBLE,
    congestion_surcharge DOUBLE,
    Airport_fee DOUBLE
"""

if mode =="infer":
    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv("s3a://taxi/csv/")
    )
else:
    df = (
        spark.read
        .option("header", True)
        .schema(DDL_SCHEMA)
        .csv("s3a://taxi/csv/")
    )

rows = (
    df.groupBy("PULocationID")
    .agg(F.avg("trip_distance").alias("mean_dist"), F.count("*").alias("cnt"))
    .collect()
)

for r in rows:
    print(f"{r['PULocationID']}\t{r['mean_dist']:.4f}\t{r['cnt']}")

spark.stop()

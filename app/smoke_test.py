# end-to-end check: spark -> kafka -> spark
import os
import time

from pyspark.sql import SparkSession, functions as F

BOOTSTRAP = os.environ["KAFKA_BOOTSTRAP_SERVERS"]
TOPIC = "smoke-test"
N = 10_000

spark = SparkSession.builder.appName("smoke-test").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

# unique tag so reruns don't mix
run_id = str(int(time.time()))
start = time.perf_counter()

# write n messages
(
    spark.range(N)
    .select(
        F.col("id").cast("string").alias("key"),
        F.concat(F.lit(run_id + "-"), F.col("id").cast("string")).alias("value"),
    )
    .write.format("kafka")
    .option("kafka.bootstrap.servers", BOOTSTRAP)
    .option("topic", TOPIC)
    .save()
)

# read them back
df = (
    spark.read.format("kafka")
    .option("kafka.bootstrap.servers", BOOTSTRAP)
    .option("subscribe", TOPIC)
    .option("startingOffsets", "earliest")
    .load()
    .select(F.col("value").cast("string").alias("value"), "partition")
    .filter(F.col("value").startswith(run_id + "-"))
)

received = df.count()
elapsed = time.perf_counter() - start

print("\nmessages per partition:")
df.groupBy("partition").count().orderBy("partition").show()
print(f"sent {N}, received {received} in {elapsed:.1f}s")

spark.stop()

if received != N:
    raise SystemExit("smoke test FAILED")
print("smoke test OK")

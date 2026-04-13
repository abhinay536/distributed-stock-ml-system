from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when

spark = SparkSession.builder \
    .appName("Preprocess Data") \
    .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
    .getOrCreate()

df = spark.read.option("header","true").option("inferSchema","true") \
    .csv("hdfs://namenode:9000/data/stocks.csv")

df2 = df.withColumn("Return", col("Close") - col("Open"))

df3 = df2.withColumn("Label", when(col("Return") > 0, 1).otherwise(0))

df3.select("Open","Close","Return","Label").show(10)

spark.stop()
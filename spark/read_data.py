from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Read HDFS Data") \
    .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
    .getOrCreate()

df = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv("hdfs://namenode:9000/data/stocks.csv")

df.show(5)
print("Rows:", df.count())

spark.stop()
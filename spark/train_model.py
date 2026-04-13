from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator

# Create Spark session
spark = SparkSession.builder \
    .appName("Train Model") \
    .getOrCreate()

# HDFS config
spark.sparkContext._jsc.hadoopConfiguration().set("fs.defaultFS", "hdfs://namenode:9000")

# Load data
df = spark.read.option("header","true").option("inferSchema","true") \
    .csv("hdfs://namenode:9000/data/stocks.csv")

# Feature engineering
df = df.withColumn("Return", col("Close") - col("Open"))
df = df.withColumn("Label", when(col("Return") > 0, 1).otherwise(0))

# Features
assembler = VectorAssembler(
    inputCols=["Open", "High", "Low", "Close", "Volume"],
    outputCol="features"
)

df = assembler.transform(df).select("features", "Label")

# Train-test split
train_df, test_df = df.randomSplit([0.8, 0.2], seed=42)

# ✅ CORRECT evaluator for accuracy
evaluator = MulticlassClassificationEvaluator(
    labelCol="Label",
    predictionCol="prediction",
    metricName="accuracy"
)

print("\n\n========== FINAL RESULTS ==========\n")

# ========================
# Logistic Regression
# ========================
lr = LogisticRegression(labelCol="Label", featuresCol="features")
lr_model = lr.fit(train_df)

lr_model.write().overwrite().save("/model/lr_model")

lr_predictions = lr_model.transform(test_df)
lr_accuracy = evaluator.evaluate(lr_predictions)

print(f"📊 Logistic Regression Accuracy: {lr_accuracy:.4f}")

# ========================
# Random Forest
# ========================
rf = RandomForestClassifier(labelCol="Label", featuresCol="features")
rf_model = rf.fit(train_df)

rf_model.write().overwrite().save("/model/rf_model")

rf_predictions = rf_model.transform(test_df)
rf_accuracy = evaluator.evaluate(rf_predictions)

print(f"🌲 Random Forest Accuracy: {rf_accuracy:.4f}")

print("\n===================================\n")

spark.stop()
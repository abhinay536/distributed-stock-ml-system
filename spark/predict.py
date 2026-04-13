from pyspark.sql import SparkSession
from pyspark.sql.functions import col
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.classification import LogisticRegressionModel, RandomForestClassificationModel
import sys
import json

ticker = sys.argv[1] if len(sys.argv) > 1 else None

spark = SparkSession.builder.appName("Prediction").getOrCreate()
spark.sparkContext._jsc.hadoopConfiguration().set("fs.defaultFS", "hdfs://namenode:9000")

response = {
    "ticker": ticker,
    "total_rows": 0,
    "predictions": [],
    "model_summary": {
        "logistic_regression_up_count": 0,
        "random_forest_up_count": 0,
        "agreement_count": 0,
    },
}

try:
    df = spark.read.option("header", "true").option("inferSchema", "true").csv("hdfs://namenode:9000/data/stocks.csv")

    if ticker:
        df = df.filter(col("Ticker") == ticker.upper())

    row_count = df.count()
    response["total_rows"] = row_count

    if row_count == 0:
        print(json.dumps(response))
        spark.stop()
        sys.exit(0)

    assembler = VectorAssembler(
        inputCols=["Open", "High", "Low", "Close", "Volume"],
        outputCol="features",
    )
    df_features = assembler.transform(df)

    lr_model = LogisticRegressionModel.load("/model/lr_model")
    rf_model = RandomForestClassificationModel.load("/model/rf_model")

    lr_pred = lr_model.transform(df_features).select(
        "Date",
        "Ticker",
        "Open",
        "Close",
        col("prediction").alias("lr_prediction"),
    )
    rf_pred = rf_model.transform(df_features).select(
        "Date",
        "Ticker",
        col("prediction").alias("rf_prediction"),
    )

    combined = lr_pred.join(rf_pred, on=["Date", "Ticker"], how="inner").orderBy(col("Date").desc())

    top_rows = combined.limit(30).collect()
    lr_up = 0
    rf_up = 0
    agree = 0

    for row in top_rows:
        lr_value = int(row["lr_prediction"])
        rf_value = int(row["rf_prediction"])
        lr_signal = "UP" if lr_value == 1 else "DOWN"
        rf_signal = "UP" if rf_value == 1 else "DOWN"
        if lr_value == 1:
            lr_up += 1
        if rf_value == 1:
            rf_up += 1
        if lr_value == rf_value:
            agree += 1

        response["predictions"].append(
            {
                "date": str(row["Date"]),
                "ticker": row["Ticker"],
                "open": float(row["Open"]),
                "close": float(row["Close"]),
                "lr_prediction": lr_value,
                "rf_prediction": rf_value,
                "lr_signal": lr_signal,
                "rf_signal": rf_signal,
            }
        )

    response["model_summary"]["logistic_regression_up_count"] = lr_up
    response["model_summary"]["random_forest_up_count"] = rf_up
    response["model_summary"]["agreement_count"] = agree

except Exception as exc:  # Keep output parseable for API
    response = {"error": str(exc), "ticker": ticker}

print(json.dumps(response))
spark.stop()
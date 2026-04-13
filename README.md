# Distributed Stock Prediction System

Simple, demo-ready distributed pipeline for stock movement prediction using Hadoop + Spark + FastAPI + Streamlit.

## Architecture

- **Ingestion**: `ingestion/fetch_data.py` downloads OHLCV data with `yfinance` and writes `data/stocks.csv` (run via Docker profile)
- **Storage**: CSV is uploaded to **HDFS** at `/data/stocks.csv`
- **Training**: `spark/train_model.py` trains:
  - Logistic Regression
  - Random Forest
- **Model Storage**: Models saved in HDFS path `/model/lr_model` and `/model/rf_model`
- **Inference**:
  - `spark/predict.py` loads both models, predicts, emits clean JSON
  - `api/main.py` runs `spark-submit` inside API container and returns structured API response
- **UI**: `ui/app.py` shows summary metrics, prediction table, and trend chart

## Important Correction Notes

- Use one consistent HDFS endpoint across scripts and compose (`hdfs://namenode:9000` inside containers).
- Spark model save/load paths use HDFS mounted path format (`/model/...`) from inside Spark container.
- FastAPI should parse prediction JSON, not return raw Spark console text.
- Streamlit should render API fields in tables/charts, not `st.code()` raw output.
- **NumPy** must be installed **inside** the Spark and API images (`pip` on Windows does not apply to containers). The custom Spark image and API image install `numpy` for PySpark ML.

## Docker-First Run Sequence

1. Build and start all core services:
   - `docker compose -f docker/docker-compose.yml up -d --build`
2. Generate fresh CSV inside Docker (optional):
   - `docker compose -f docker/docker-compose.yml --profile tools run --rm ingestion`
3. Upload CSV to HDFS:
   - `docker cp ./data/stocks.csv namenode:/tmp/stocks.csv`
   - `docker exec namenode hdfs dfs -mkdir -p /data`
   - `docker exec namenode hdfs dfs -put -f /tmp/stocks.csv /data/stocks.csv`
4. Train models in Spark container:
   - `docker exec spark /opt/spark/bin/spark-submit /opt/spark/work-dir/spark/train_model.py`
5. Use app:
   - API: [http://localhost:8000](http://localhost:8000)
   - UI: [http://localhost:8501](http://localhost:8501)

## FastAPI Response Format

`GET /predict/{ticker}` now returns:

- `ticker`
- `total_rows`
- `predictions`: list of date-wise predictions from both models
- `model_summary`:
  - `logistic_regression_up_count`
  - `random_forest_up_count`
  - `agreement_count`

## Teammate DataNode Setup (Same WiFi)

Use this only if you want a truly distributed physical setup:

1. On your laptop (NameNode host):
   - Ensure port `9000` (RPC) and `9864/9866` (DataNode web/data) are allowed in firewall.
2. On teammate laptop:
   - Install Docker + Docker Compose.
   - Run only a DataNode container with:
     - `CORE_CONF_fs_defaultFS=hdfs://<YOUR_WIFI_IP>:9000`
     - NameNode address pointing to your machine.
3. Verify from your HDFS UI:
   - Open [http://localhost:9870](http://localhost:9870)
   - Go to **Datanodes** tab
   - Confirm new remote DataNode appears as **Live**.

If deadlines are near, keep all 3 DataNodes on one machine for stability and mention remote scaling as future scope.

## Viva Talking Points (Short)

- Why distributed: scalable storage + parallel processing for large financial data.
- Why two models: compare linear baseline (LR) vs ensemble (RF).
- Why FastAPI + Streamlit: quick separation of backend inference and demo UI.
- Biggest engineering fix: converting Spark print output into structured JSON API response.
- Future scope: LSTM/Transformer model, Kafka streaming ingestion, model retraining schedule.

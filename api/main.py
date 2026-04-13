from fastapi import FastAPI, HTTPException
import subprocess
import json

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Stock Prediction API Running"}

@app.get("/predict/{ticker}")
def predict(ticker: str):
    cmd = [
        "/opt/spark/bin/spark-submit",
        "/opt/spark/work-dir/spark/predict.py",
        ticker,
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Prediction job failed",
                "stderr": exc.stderr,
            },
        ) from exc

    stdout_lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]

    for line in reversed(stdout_lines):
        try:
            payload = json.loads(line)
            if "error" in payload:
                raise HTTPException(status_code=500, detail=payload)
            return payload
        except json.JSONDecodeError:
            continue

    raise HTTPException(
        status_code=500,
        detail={
            "message": "Could not parse prediction output",
            "stdout_tail": stdout_lines[-5:],
            "stderr": result.stderr,
        },
    )
import streamlit as st
import requests
import pandas as pd
import os

st.set_page_config(page_title="Stock ML System", layout="wide")

st.title("📈 Distributed Stock Prediction System")
st.caption("Hadoop + Spark + FastAPI + Streamlit")

stocks = ["AAPL", "MSFT", "GOOG", "AMZN", "TSLA", "META", "NVDA", "JPM", "NFLX", "IBM"]
selected_stock = st.selectbox("Select Stock", stocks)

if st.button("Run Prediction"):
    with st.spinner("Running prediction on cluster..."):
        try:
            api_base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
            url = f"{api_base_url}/predict/{selected_stock}"
            res = requests.get(url, timeout=180)
            res.raise_for_status()
            payload = res.json()

            rows = payload.get("predictions", [])
            if not rows:
                st.warning(f"No prediction rows found for {selected_stock}.")
                st.stop()

            st.success(f"Prediction generated for {selected_stock}")

            summary = payload.get("model_summary", {})
            c1, c2, c3 = st.columns(3)
            c1.metric("LR: UP predictions", summary.get("logistic_regression_up_count", 0))
            c2.metric("RF: UP predictions", summary.get("random_forest_up_count", 0))
            c3.metric("Model agreement", summary.get("agreement_count", 0))

            df = pd.DataFrame(rows)
            df["date"] = pd.to_datetime(df["date"])
            df = df.sort_values("date", ascending=False)

            view_df = df[["date", "ticker", "open", "close", "lr_signal", "rf_signal"]].rename(
                columns={
                    "date": "Date",
                    "ticker": "Ticker",
                    "open": "Open",
                    "close": "Close",
                    "lr_signal": "LR Signal",
                    "rf_signal": "RF Signal",
                }
            )
            st.subheader("Recent Predictions")
            st.dataframe(view_df, use_container_width=True)

            chart_df = df.sort_values("date")[["date", "close"]].set_index("date")
            st.subheader("Close Price Trend (Recent Window)")
            st.line_chart(chart_df)

        except requests.exceptions.RequestException as exc:
            st.error(f"API connection error: {exc}")
        except Exception as exc:
            st.error(f"Unexpected error: {exc}")
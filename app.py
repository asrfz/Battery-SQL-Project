import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).parent
DB_PATH = PROJECT_ROOT / "battery.db"


@st.cache_data
def load_data() -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            """
            SELECT battery_id, cycle, date, capacity_ah, internal_resistance_mohm, temp_c
            FROM readings
            ORDER BY battery_id, cycle
            """,
            conn,
        )


def main() -> None:
    st.set_page_config(page_title="Battery SQL Mini Dashboard", layout="wide")
    st.title("Battery Data Analysis (Python + SQL + Streamlit)")
    st.caption("Small demo project using fake battery cycle data.")

    if not DB_PATH.exists():
        st.error("Database not found. Run `python setup_data.py` first.")
        st.stop()

    df = load_data()
    battery_ids = sorted(df["battery_id"].unique())
    selected = st.selectbox("Choose a battery", battery_ids)
    bdf = df[df["battery_id"] == selected].copy()

    first_cap = bdf.iloc[0]["capacity_ah"]
    last_cap = bdf.iloc[-1]["capacity_ah"]
    loss_pct = 100 * (first_cap - last_cap) / first_cap

    c1, c2, c3 = st.columns(3)
    c1.metric("First Capacity (Ah)", f"{first_cap:.3f}")
    c2.metric("Last Capacity (Ah)", f"{last_cap:.3f}")
    c3.metric("Capacity Loss (%)", f"{loss_pct:.2f}%")

    st.subheader("Capacity Degradation Trend")
    st.line_chart(bdf.set_index("cycle")["capacity_ah"])

    st.subheader("Internal Resistance Trend")
    st.line_chart(bdf.set_index("cycle")["internal_resistance_mohm"])

    st.subheader("Average Trend Across All Batteries")
    trend = (
        df.groupby("cycle", as_index=False)
        .agg(avg_capacity_ah=("capacity_ah", "mean"), avg_internal_resistance=("internal_resistance_mohm", "mean"))
    )
    st.line_chart(trend.set_index("cycle")[["avg_capacity_ah", "avg_internal_resistance"]])

    with st.expander("Show sample data"):
        st.dataframe(df.head(30), use_container_width=True)


if __name__ == "__main__":
    main()

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


PROJECT_ROOT = Path(__file__).parent
DB_PATH = PROJECT_ROOT / "battery.db"
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def run_query(conn: sqlite3.Connection, sql: str) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn)


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        degradation_sql = """
        WITH first_last AS (
            SELECT battery_id, MIN(cycle) AS first_cycle, MAX(cycle) AS last_cycle
            FROM readings
            GROUP BY battery_id
        )
        SELECT
            r1.battery_id,
            r1.capacity_ah AS first_capacity_ah,
            r2.capacity_ah AS last_capacity_ah,
            ROUND((r1.capacity_ah - r2.capacity_ah), 4) AS capacity_loss_ah,
            ROUND(100.0 * (r1.capacity_ah - r2.capacity_ah) / r1.capacity_ah, 2) AS loss_pct
        FROM first_last fl
        JOIN readings r1 ON r1.battery_id = fl.battery_id AND r1.cycle = fl.first_cycle
        JOIN readings r2 ON r2.battery_id = fl.battery_id AND r2.cycle = fl.last_cycle
        ORDER BY loss_pct DESC;
        """
        degradation_df = run_query(conn, degradation_sql)
        print("\n=== Degradation summary (SQL) ===")
        print(degradation_df.to_string(index=False))

        trend_sql = """
        SELECT
            cycle,
            AVG(capacity_ah) AS avg_capacity_ah,
            AVG(internal_resistance_mohm) AS avg_internal_resistance_mohm
        FROM readings
        GROUP BY cycle
        ORDER BY cycle;
        """
        trend_df = run_query(conn, trend_sql)

    plt.figure(figsize=(8, 4))
    plt.plot(trend_df["cycle"], trend_df["avg_capacity_ah"], linewidth=2)
    plt.title("Average Capacity vs Cycle")
    plt.xlabel("Cycle")
    plt.ylabel("Capacity (Ah)")
    plt.tight_layout()
    cap_plot = OUTPUT_DIR / "avg_capacity_trend.png"
    plt.savefig(cap_plot, dpi=130)
    plt.close()

    plt.figure(figsize=(8, 4))
    plt.plot(
        trend_df["cycle"],
        trend_df["avg_internal_resistance_mohm"],
        linewidth=2,
        color="orange",
    )
    plt.title("Average Internal Resistance vs Cycle")
    plt.xlabel("Cycle")
    plt.ylabel("Internal Resistance (mOhm)")
    plt.tight_layout()
    ir_plot = OUTPUT_DIR / "avg_resistance_trend.png"
    plt.savefig(ir_plot, dpi=130)
    plt.close()

    print(f"\nSaved: {cap_plot}")
    print(f"Saved: {ir_plot}")


if __name__ == "__main__":
    main()

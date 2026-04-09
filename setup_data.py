import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = PROJECT_ROOT / "battery.db"
CSV_PATH = DATA_DIR / "battery_readings.csv"


def make_fake_data(n_batteries: int = 6, n_cycles: int = 180, seed: int = 42) -> pd.DataFrame:
    """Create a small fake battery degradation dataset."""
    rng = np.random.default_rng(seed)
    rows = []
    start_date = pd.Timestamp("2024-01-01")

    for b in range(1, n_batteries + 1):
        battery_id = f"B{b:02d}"
        initial_capacity = rng.normal(3.0, 0.06)  # Ah
        degradation_rate = rng.uniform(0.0009, 0.0018)  # Ah loss per cycle
        resistance_start = rng.uniform(28, 36)  # mOhm

        for cycle in range(1, n_cycles + 1):
            date = start_date + pd.Timedelta(days=cycle)
            capacity_ah = initial_capacity - degradation_rate * cycle + rng.normal(0, 0.015)
            capacity_ah = max(capacity_ah, 1.8)
            internal_resistance_mohm = resistance_start + 0.06 * cycle + rng.normal(0, 0.5)
            temp_c = rng.normal(25, 2.5)

            rows.append(
                {
                    "battery_id": battery_id,
                    "cycle": cycle,
                    "date": date.date().isoformat(),
                    "capacity_ah": round(float(capacity_ah), 4),
                    "internal_resistance_mohm": round(float(internal_resistance_mohm), 3),
                    "temp_c": round(float(temp_c), 2),
                }
            )

    return pd.DataFrame(rows)


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    df = make_fake_data()
    df.to_csv(CSV_PATH, index=False)

    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("readings", conn, if_exists="replace", index=False)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_readings_battery_cycle ON readings(battery_id, cycle)"
        )

    print(f"Saved CSV: {CSV_PATH}")
    print(f"Saved SQLite DB: {DB_PATH}")
    print(f"Rows inserted: {len(df)}")


if __name__ == "__main__":
    main()

# Battery SQL Mini Project

Tiny, beginner-friendly battery data analysis project using:
- Python + Pandas
- SQL (SQLite)
- Streamlit dashboard

## What this project does

1. Generates a fake battery cycle dataset (`setup_data.py`)
2. Saves it to:
   - CSV: `data/battery_readings.csv`
   - SQLite DB: `battery.db` (table: `readings`)
3. Runs SQL analysis + plots trends (`analysis.py`)
4. Shows a simple dashboard (`app.py`)

## Project files

- `setup_data.py` - fake data generator + SQLite loader
- `analysis.py` - SQL queries + trend plots
- `app.py` - Streamlit mini dashboard
- `requirements.txt` - dependencies

## Run steps

From this folder:

```bash
pip install -r requirements.txt
python setup_data.py
python analysis.py
streamlit run app.py
```

Then open the local Streamlit URL in your browser.

## SQL example used

```sql
SELECT cycle, AVG(capacity_ah) AS avg_capacity_ah
FROM readings
GROUP BY cycle
ORDER BY cycle;
```

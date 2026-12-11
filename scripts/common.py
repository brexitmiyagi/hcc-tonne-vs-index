# Shared loaders. Everything comes from the CSVs in data/.
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
RESULTS = os.path.join(HERE, "..", "results")
ST_PER_MT = 0.907185  # 1 short ton = 0.907185 metric tons


def rows(name):
    with open(os.path.join(DATA, name)) as f:
        return list(csv.DictReader(f))


def num(x):
    return float(x) if x not in ("", None) else None


def market():
    return {r["item"]: float(r["value"]) for r in rows("market_inputs.csv")}


def kpis():
    return {r["quarter"]: r for r in rows("quarterly_kpis.csv")}


def indices():
    return {r["quarter"]: r for r in rows("index_prices_from_calls.csv")}


def save(name, header, data):
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)

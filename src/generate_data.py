import os

import holidays
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
dates = pd.date_range("2023-01-01", "2026-11-30", freq="D")
pl = holidays.country_holidays("PL", years=range(2023, 2027))
is_holiday = np.array([d.date() in pl for d in dates])
t = np.arange(len(dates))
dow = dates.day_of_week.to_numpy()
doy = dates.day_of_year.to_numpy()
month = dates.month.to_numpy()

weekday = np.array([0.90, 0.90, 0.95, 1.00, 1.15, 1.35, 0.80])[dow]
season = (1 + 0.20 * np.sin(2 * np.pi * (doy - 80) / 365)) * np.where(month == 12, 1.25, 1.0)
promo_week = rng.random(len(dates) // 7 + 1) < 0.15
promo = np.repeat(promo_week, 7)[: len(dates)]

stores = {"Warszawa": 1.0, "Krakow": 0.7, "Gdansk": 0.5}
frames = []
for store, size in stores.items():
    units = (
        220 * size * (1 + 0.0004 * t) * weekday * season
        * np.where(promo, 1.25, 1.0)
        * np.where(is_holiday, 0.5, 1.0)
        * rng.lognormal(0, 0.08, len(dates))
    )
    frames.append(pd.DataFrame({
        "date": dates,
        "store": store,
        "units": units.round().astype(int),
        "price_pln": np.where(promo, 22.5, 25.0),
        "promo": promo.astype(int),
        "holiday": is_holiday.astype(int),
    }))

df = pd.concat(frames, ignore_index=True)
df["revenue_pln"] = df["units"] * df["price_pln"]
df["cogs_pln"] = df["units"] * 14.0
fixed = pd.DataFrame({"store": list(stores), "fixed_cost_pln_month": [60000, 42000, 30000]})

os.makedirs("data/raw/synthetic", exist_ok=True)
df.to_csv("data/raw/synthetic/sales_synthetic.csv", index=False)
fixed.to_csv("data/raw/synthetic/fixed_costs.csv", index=False)
print("Zapisano wierszy:", len(df))

import datetime as dt
import os

import pandas as pd
import requests

rows = []
today = dt.date.today()
for year in range(2023, 2027):
    start = dt.date(year, 1, 1)
    end = min(dt.date(year, 12, 31), today)
    url = (
        "https://api.nbp.pl/api/exchangerates/rates/A/EUR/"
        f"{start}/{end}/?format=json"
    )
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    rows += response.json()["rates"]

fx = pd.DataFrame(rows)[["effectiveDate", "mid"]]
fx.columns = ["date", "eur_pln"]
os.makedirs("data/raw", exist_ok=True)
fx.to_csv("data/raw/nbp_eur_pln.csv", index=False)
print("Zapisano wierszy:", len(fx))

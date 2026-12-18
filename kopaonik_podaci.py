import os
import requests
import pandas as pd

os.chdir(os.path.dirname(os.path.abspath(__file__)))

url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": 43.28, "longitude": 20.80,
    "start_date": "1950-01-01", "end_date": "2026-12-10",
    "hourly": "snow_depth",
    "daily": "temperature_2m_mean",
    "models": "era5_land",
    "timezone": "Europe/Belgrade",
}
r = requests.get(url, params=params, timeout=120).json()
if "error" in r:
    raise SystemExit(r)
print("Nadmorska visina:", r.get("elevation"), "m")

sneg = pd.DataFrame(r["hourly"]).assign(time=lambda d: pd.to_datetime(d.time))
sneg = sneg.set_index("time").resample("D").max()
dnevno = pd.DataFrame(r["daily"]).assign(time=lambda d: pd.to_datetime(d.time)).set_index("time")
df = dnevno.join(sneg)
df.to_csv("kopaonik_dnevno.csv")

print("Broj redova i kolona:", df.shape)
print("Nedostajuce vrednosti:\n", df.isna().sum())
print(df.describe())
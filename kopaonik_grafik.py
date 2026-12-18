import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

os.chdir(os.path.dirname(os.path.abspath(__file__)))

df = pd.read_csv("kopaonik_dnevno.csv", parse_dates=["time"], index_col="time")

PRAG_M = 0.30
PRAG_SP = 0.01
# sezona: 1.12. - 15.4.
df["sezona"] = np.where(df.index.month >= 12, df.index.year, df.index.year - 1)
u_sezoni = (df.index.month == 12) | (df.index.month <= 3) | \
           ((df.index.month == 4) & (df.index.day <= 15))
s = df[u_sezoni]

po_sezoni = s.groupby("sezona").agg(
    skijaski_dani=("snow_depth", lambda x: (x >= PRAG_M).sum()),
    dani_sa_snegom=("snow_depth", lambda x: (x >= PRAG_SP).sum()),
    broj_dana=("snow_depth", "count"),
)
po_sezoni = po_sezoni[po_sezoni["broj_dana"] >= 130]
po_sezoni.to_csv("kopaonik_po_sezoni.csv")

x = po_sezoni.index.values
y1 = po_sezoni["dani_sa_snegom"].values
y2 = po_sezoni["skijaski_dani"].values
k1, n1 = np.polyfit(x, y1, 1)
k2, n2 = np.polyfit(x, y2, 1)

fig, ax = plt.subplots(figsize=(10, 4.8))
ax.bar(x, y1, color="#b9d0e4", label="Dani sa snegom (≥ 1 cm)")
ax.bar(x, y2, color="#2f6b9a", label="Skijaški dani (≥ 30 cm)")
ax.plot(x, k1 * x + n1, color="#c0392b", lw=2, label=f"Trend ≥ 1 cm: {k1*10:+.1f} dana/dec.")
ax.plot(x, k2 * x + n2, color="#c0392b", lw=2, ls=":", label=f"Trend ≥ 30 cm: {k2*10:+.1f} dana/dec.")
ax.axhline(100, color="black", ls="--", lw=1, label="Pravilo 100 dana")
ax.set_xlabel("Sezona (godina početka)")
ax.set_ylabel("Broj dana u sezoni (1.12. – 15.4.)")
ax.set_title("Kopaonik (ERA5-Land, 1681 m): trajanje snežnog pokrivača po sezoni")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, fontsize=9, frameon=False)
ax.margins(x=0.01)
fig.tight_layout()
fig.savefig("kopaonik_skijaski_dani.png", dpi=200)

print(po_sezoni.describe())
print(f"Trend dani sa snegom (>=1 cm): {k1*10:+.2f} dana po deceniji")
print(f"Trend skijaski dani (>=30 cm): {k2*10:+.2f} dana po deceniji")
print("Sezona sa >= 100 skijaskih dana:", (y2 >= 100).sum(), "od", len(y2))
print("Poslednjih 15 sezona:")
print(po_sezoni[["dani_sa_snegom", "skijaski_dani"]].tail(15))
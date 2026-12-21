"""Grafici dei KPI con Python (matplotlib), salvati in immagini/.
Anteprima dei risultati in attesa della dashboard Power BI.

Uso:  python analisi/grafici_kpi.py
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).parent.parent
D, IMG = R / "dati", R / "immagini"
IMG.mkdir(exist_ok=True)
c = pd.read_csv(D / "consegne.csv", parse_dates=["data"])
f = pd.read_csv(D / "filiali.csv").set_index("id_filiale")["filiale"]
inv = pd.read_csv(D / "inventari.csv")
c["filiale"] = c.id_filiale.map(f)
c["mese"] = c.data.dt.month
MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]

GRIGIO, EVID, TESTO = "#B8BCC4", "#C8102E", "#222222"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#888", "axes.titleweight": "bold",
                     "axes.titlesize": 13, "axes.titlelocation": "left"})

# 1. OTD % mensile per filiale, Filiale Ovest evidenziata
otd = c.pivot_table(index="mese", columns="filiale", values="puntuale", aggfunc="mean") * 100
fig, ax = plt.subplots(figsize=(10, 5.2))
for col in otd.columns:
    ev = col == "Filiale Ovest"
    ax.plot(otd.index, otd[col], color=EVID if ev else GRIGIO, lw=2.8 if ev else 1.6, zorder=3 if ev else 2)
ax.text(12.15, otd.loc[12, "Filiale Ovest"], "Filiale Ovest", va="center", fontsize=10, color=EVID, fontweight="bold")
ax.text(12.15, otd.drop(columns="Filiale Ovest").loc[12].mean(), "altre filiali", va="center", fontsize=10, color="#666")
ax.axhline(85, ls="--", color="#555", lw=1)
ax.text(3.6, 83.6, "obiettivo 85%", fontsize=9, color="#555")
ax.set_xticks(range(1, 13), MESI); ax.set_ylim(50, 95); ax.set_xlim(0.8, 13.6)
ax.set_ylabel("consegne puntuali (%)")
ax.set_title("Da settembre la Filiale Ovest perde 25 punti di puntualità")
fig.tight_layout(); fig.savefig(IMG / "puntualita.png", dpi=150); plt.close(fig)

# 2. Fuori temperatura sul fresco per mese, Filiale Sud evidenziata
fr = c[c.tipo_prodotto == "Fresco"].pivot_table(index="mese", columns="filiale",
                                                values="fuori_temperatura", aggfunc="mean") * 100
fig, ax = plt.subplots(figsize=(10, 5.2))
for col in fr.columns:
    ev = col == "Filiale Sud"
    ax.plot(fr.index, fr[col], color=EVID if ev else GRIGIO, lw=2.8 if ev else 1.6, zorder=3 if ev else 2)
ax.text(5.8, fr.loc[6, "Filiale Sud"], "Filiale Sud ", color=EVID, fontweight="bold", ha="right", va="center")
ax.text(12.15, fr.drop(columns="Filiale Sud").iloc[-1].mean(), "altre filiali", va="center", color="#666", fontsize=10)
ax.set_xticks(range(1, 13), MESI); ax.set_xlim(0.8, 13.4)
ax.set_ylabel("consegne di fresco oltre 4 °C (%)")
ax.set_title("Catena del freddo: d'estate la Filiale Sud supera i 4 °C in un caso su cinque")
fig.tight_layout(); fig.savefig(IMG / "catena_freddo.png", dpi=150); plt.close(fig)

# 3. Accuratezza inventario per filiale
inv["scarto"] = (inv.colli_contati - inv.colli_sistema).abs()
acc = inv.groupby("id_filiale").apply(lambda g: (1 - g.scarto.sum() / g.colli_sistema.sum()) * 100,
                                      include_groups=False).rename(index=f).sort_values()
fig, ax = plt.subplots(figsize=(10, 4.2))
cols = [EVID if v == acc.min() else GRIGIO for v in acc]
ax.barh(acc.index, acc.values, color=cols)
for i, v in enumerate(acc.values):
    ax.text(v + 0.03, i, f"{v:.1f}%".replace(".", ","), va="center", fontsize=10)
ax.axvline(99, ls="--", color="#555", lw=1); ax.text(99.02, 4.45, "obiettivo 99%", fontsize=9, color="#555")
ax.set_xlim(96, 100); ax.set_xlabel("accuratezza dell'inventario (%)")
ax.set_title("La Filiale Est è l'unica lontana dal 99% di accuratezza dell'inventario")
fig.tight_layout(); fig.savefig(IMG / "magazzino.png", dpi=150); plt.close(fig)

# 4. Panoramica: KPI per filiale
c["perfetto"] = c.puntuale & c.ordine_completo & ~c.merce_danneggiata.astype(bool) & ~c.fuori_temperatura.astype(bool)
t = c.groupby("filiale").agg(OTD=("puntuale", "mean"), Perfetti=("perfetto", "mean")).mul(100).sort_values("OTD")
fig, ax = plt.subplots(figsize=(10, 4.6))
y = range(len(t))
ax.barh([i + 0.2 for i in y], t.OTD, height=0.38, color=[EVID if n == "Filiale Ovest" else "#4A5568" for n in t.index], label="consegne puntuali")
ax.barh([i - 0.2 for i in y], t.Perfetti, height=0.38, color=GRIGIO, label="ordini perfetti")
ax.set_yticks(list(y), t.index)
for i, (a, b) in enumerate(zip(t.OTD, t.Perfetti)):
    ax.text(a + 0.5, i + 0.2, f"{a:.1f}%".replace(".", ","), va="center", fontsize=9)
    ax.text(b + 0.5, i - 0.2, f"{b:.1f}%".replace(".", ","), va="center", fontsize=9, color="#666")
ax.set_xlim(0, 100)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color="#4A5568", label="consegne puntuali"), Patch(color=GRIGIO, label="ordini perfetti")], loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
tot = f"{c.puntuale.mean() * 100:.1f}".replace(".", ",")
n = f"{len(c):,}".replace(",", ".")
ax.set_title(f"Rete 2026: {n} consegne, puntualità {tot}% (obiettivo 85%)")
fig.tight_layout(); fig.savefig(IMG / "panoramica.png", dpi=150); plt.close(fig)
print("grafici salvati in", IMG)

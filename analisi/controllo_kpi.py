"""Calcola i KPI con Pandas per controllare i numeri della dashboard Power BI.
Se un numero in Power BI non coincide con questo, c'è un errore in una misura DAX.

Uso:  python analisi/controllo_kpi.py
"""
from pathlib import Path
import pandas as pd

D = Path(__file__).parent.parent / "dati"
c = pd.read_csv(D / "consegne.csv", parse_dates=["data"])
f = pd.read_csv(D / "filiali.csv")
inv = pd.read_csv(D / "inventari.csv")
p = pd.read_csv(D / "produttivita.csv")

# controllo dei totali: colli in consegne = colli preparati in produttività
assert c.colli.sum() == p.colli_preparati.sum(), "i colli non tornano tra le tabelle"

c["ordine_perfetto"] = (c.puntuale & c.ordine_completo & (1 - c.merce_danneggiata) & (1 - c.fuori_temperatura)).astype(int)

def kpi(g):
    return pd.Series({
        "consegne": len(g),
        "OTD %": round(g.puntuale.mean() * 100, 1),
        "ordini perfetti %": round(g.ordine_perfetto.mean() * 100, 1),
        "fuori temperatura %": round(g.fuori_temperatura.mean() * 100, 2),
        "costo per collo EUR": round(g.costo_eur.sum() / g.colli.sum(), 2),
    })

print("=== Totale 2026 ===")
print(kpi(c).to_string())
print("\n=== Per filiale ===")
t = c.groupby("id_filiale").apply(kpi).join(f.set_index("id_filiale")[["filiale"]])
print(t.to_string())

inv["scarto_ass"] = (inv.colli_contati - inv.colli_sistema).abs()
acc = inv.groupby("id_filiale").apply(lambda g: round((1 - g.scarto_ass.sum() / g.colli_sistema.sum()) * 100, 2))
print("\n=== Accuratezza inventario % ===")
print(acc.to_string())

prod = p.groupby("id_filiale").apply(lambda g: round(g.colli_preparati.sum() / g.ore_lavorate.sum(), 2))
print("\n=== Colli preparati per ora ===")
print(prod.to_string())

print("\n=== OTD % per mese, Filiale Ovest (F04) vs altre ===")
c["mese"] = c.data.dt.month
m = c.assign(gruppo=c.id_filiale.eq("F04").map({True: "F04", False: "altre"})).pivot_table(
    index="mese", columns="gruppo", values="puntuale", aggfunc="mean").mul(100).round(1)
print(m.to_string())

print("\n=== Fuori temperatura % fresco, estate (giu-ago) per filiale ===")
e = c[(c.tipo_prodotto == "Fresco") & c.mese.isin([6, 7, 8])]
print(e.groupby("id_filiale").fuori_temperatura.mean().mul(100).round(2).to_string())

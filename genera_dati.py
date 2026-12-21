"""Genera i dati SIMULATI del progetto: consegne a temperatura controllata di 5 filiali, 2026.

I dati sono inventati (seed fisso, quindi sempre uguali) e servono solo a costruire e
provare la dashboard dei KPI. Non sono dati di nessuna azienda reale.

Uso:  python genera_dati.py      -> scrive i CSV nella cartella dati/
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
OUT = Path(__file__).parent / "dati"
OUT.mkdir(exist_ok=True)

# --- Filiali -------------------------------------------------------------
filiali = pd.DataFrame({
    "id_filiale": ["F01", "F02", "F03", "F04", "F05"],
    "filiale": ["Filiale Nord", "Filiale Centro", "Filiale Est", "Filiale Ovest", "Filiale Sud"],
    "regione": ["Lombardia", "Emilia-Romagna", "Veneto", "Piemonte", "Puglia"],
    "operatori_magazzino": [22, 30, 18, 16, 20],
})

# --- Clienti -------------------------------------------------------------
tipi = ["Grande distribuzione", "Discount", "Ristorazione", "Industria alimentare"]
n_cli = 60
clienti = pd.DataFrame({
    "id_cliente": [f"C{i:03d}" for i in range(1, n_cli + 1)],
    "tipo_cliente": rng.choice(tipi, n_cli, p=[0.45, 0.2, 0.2, 0.15]),
    "id_filiale": rng.choice(filiali["id_filiale"], n_cli),
})

# --- Consegne ------------------------------------------------------------
giorni = pd.bdate_range("2026-01-02", "2026-12-18")
righe = []
id_c = 0
for g in giorni:
    for _, f in filiali.iterrows():
        n = rng.poisson(14 if f.id_filiale != "F02" else 20)
        cli_f = clienti[clienti.id_filiale == f.id_filiale]
        for _ in range(n):
            id_c += 1
            cli = cli_f.sample(1, random_state=int(rng.integers(1e9))).iloc[0]
            prodotto = rng.choice(["Fresco", "Surgelato"], p=[0.65, 0.35])
            colli = int(rng.integers(5, 120))
            km = float(np.round(rng.gamma(4, 18), 1))
            # ritardo in minuti: di base piccolo, peggiora per F04 da settembre (problema simulato)
            base = rng.normal(-5, 18)
            if f.id_filiale == "F04" and g.month >= 9:
                base += rng.normal(14, 12)
            if g.month in (7, 8):
                base += 6  # traffico estivo
            ritardo = max(-30, int(round(base)))  # anticipo massimo 30 minuti
            # temperatura: target fresco 0/+4 C, surgelato <= -18 C
            if prodotto == "Fresco":
                t_max = rng.normal(2.6, 0.55)
                if g.month in (6, 7, 8) and f.id_filiale == "F05":
                    t_max += max(0, rng.normal(0.7, 0.8))  # estate al Sud: più escursioni
                t_max = round(float(t_max), 1)
                fuori_temp = t_max > 4.0
            else:
                t_max = round(float(rng.normal(-20.0, 0.7)), 1)
                fuori_temp = t_max > -18.0
            completo = rng.random() > (0.03 if f.id_filiale != "F04" else 0.06)
            danni = rng.random() < 0.012
            costo = np.round(35 + km * 1.15 + colli * 0.42 + rng.normal(0, 6), 2)
            righe.append({
                "id_consegna": f"D{id_c:06d}",
                "data": g.date().isoformat(),
                "id_filiale": f.id_filiale,
                "id_cliente": cli.id_cliente,
                "tipo_prodotto": prodotto,
                "colli": colli,
                "km": km,
                "ritardo_min": ritardo,
                "puntuale": int(ritardo <= 15),          # tolleranza 15 minuti
                "ordine_completo": int(completo),
                "merce_danneggiata": int(danni),
                "temp_max_c": t_max,
                "fuori_temperatura": int(fuori_temp),
                "costo_eur": float(costo),
            })
consegne = pd.DataFrame(righe)

# --- Inventari mensili (giacenza a sistema vs conteggio fisico) ----------
inv = []
for _, f in filiali.iterrows():
    for m in range(1, 13):
        for cat in ["Latticini", "Carni", "Ortofrutta", "Surgelati", "Piatti pronti"]:
            sistema = int(rng.integers(800, 4000))
            err = rng.normal(0, 0.012 if f.id_filiale != "F03" else 0.03)
            fisico = int(round(sistema * (1 + err)))
            inv.append({"mese": f"2026-{m:02d}", "id_filiale": f.id_filiale, "categoria": cat,
                        "colli_sistema": sistema, "colli_contati": fisico})
inventari = pd.DataFrame(inv)

# --- Produttività di magazzino (giornaliera) -----------------------------
prod = []
for g in giorni:
    for _, f in filiali.iterrows():
        ore = round(f.operatori_magazzino * 7.5 * rng.uniform(0.85, 1.0), 1)
        colli_prep = int(consegne[(consegne.data == g.date().isoformat()) &
                                  (consegne.id_filiale == f.id_filiale)].colli.sum())
        prod.append({"data": g.date().isoformat(), "id_filiale": f.id_filiale,
                     "ore_lavorate": ore, "colli_preparati": colli_prep})
produttivita = pd.DataFrame(prod)

for nome, df in [("filiali", filiali), ("clienti", clienti), ("consegne", consegne),
                 ("inventari", inventari), ("produttivita", produttivita)]:
    df.to_csv(OUT / f"{nome}.csv", index=False)
    print(f"{nome}.csv: {len(df)} righe")

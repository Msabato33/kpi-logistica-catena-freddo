# Come costruire la dashboard in Power BI Desktop (circa 2-3 ore)

## 1. Dati
1. Lancia `python genera_dati.py` (crea i CSV in `dati/`).
2. Power BI Desktop > Recupera dati > Testo/CSV: carica `consegne`, `filiali`, `clienti`, `inventari`, `produttivita`.
3. In Power Query controlla i tipi: `data` = Data, `km`, `temp_max_c`, `costo_eur` = Numero decimale, i flag 0/1 = Numero intero. Per `inventari[mese]` aggiungi una colonna `data_mese` = primo giorno del mese (Aggiungi colonna > Colonna personalizzata: `Date.FromText([mese] & "-01")`).

## 2. Modello (vista Modello)
Schema a stella:
- `filiali[id_filiale]` 1 → * `consegne`, `inventari`, `produttivita`, `clienti`
- `clienti[id_cliente]` 1 → * `consegne`
- `Calendario[Data]` 1 → * `consegne[data]`, `produttivita[data]`, `inventari[data_mese]`
Direzione del filtro: singola. Nascondi le colonne chiave nelle tabelle dei fatti.

## 3. Misure
Copia le misure da `misure_dax.md`.

## 4. Pagine del report

**Pagina 1 - Panoramica**
- 5 schede: Consegne, OTD %, Ordini perfetti %, Fuori temperatura %, Costo per collo
- Grafico a linee: OTD % per Mese, con linea costante Obiettivo OTD (85%)
- Istogramma: OTD % per filiale, ordinato
- Filtri (slicer): Filiale, Tipo prodotto, Mese

**Pagina 2 - Puntualità**
- Matrice: righe Filiale, colonne Mese, valori OTD %, con formattazione condizionale (scala rosso-verde)
- Grafico a barre: Ritardo medio per Tipo cliente
- Tabella: top 10 clienti per consegne in ritardo

**Pagina 3 - Catena del freddo**
- Grafico a linee: Fuori temperatura % per Mese, legenda Filiale, filtro Tipo prodotto = Fresco
- Scheda: numero di consegne fuori temperatura

**Pagina 4 - Magazzino**
- Istogramma: Accuratezza inventario % per filiale (con linea al 99%)
- Grafico: Colli per ora per filiale

## 5. Controllo dei numeri
Lancia `python analisi/controllo_kpi.py` e confronta: i KPI totali e per filiale in Power BI devono essere uguali. Se non tornano, una misura è sbagliata.

## 6. Per GitHub
- Salva il file come `powerbi/kpi_logistica.pbix`.
- Fai uno screenshot di ogni pagina e salvalo in `immagini/` (`panoramica.png`, `puntualita.png`, `catena_freddo.png`, `magazzino.png`).
- File > Esporta > PDF, salvalo come `powerbi/kpi_logistica.pdf` (chi non ha Power BI lo può aprire).

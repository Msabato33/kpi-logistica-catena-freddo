# KPI di una rete logistica a temperatura controllata creato da Sabato Mario 

Progetto per monitorare la qualità delle consegne di una rete di 5 filiali che trasportano prodotti alimentari freschi e surgelati: modello dei dati, KPI calcolati in SQL e Python, analisi e grafici. Serve a esercitarmi sui KPI della logistica, il settore che sto studiando

## In breve
Un'azienda di trasporti porta ogni giorno cibo fresco (latticini, carne, verdura) e surgelato dai suoi magazzini ai supermercati e ai ristoranti. Per sapere se lavora bene deve misurare poche cose: se i camion arrivano in orario, se la merce arriva completa e intatta, se il fresco resta freddo per tutto il viaggio, se il magazzino sa davvero quanta merce ha. Questi numeri si chiamano **KPI** (Key Performance Indicator, indicatori di performance).

Il progetto calcola questi KPI per 5 filiali, mese per mese, e li mette in grafici che fanno vedere subito dove c'è un problema

 **Dati simulati.** I dati sono generati da `genera_dati.py` (seed fisso) e non appartengono a nessuna azienda. Servono a costruire e provare il calcolo dei KPI

![Panoramica](immagini/panoramica.png)

## Le domande a cui risponde
1. Le consegne arrivano in orario? Quali filiali sono sotto l'obiettivo dell'85%?
2. Da quando nasce un calo di puntualità, e in quale filiale?
3. La catena del freddo regge anche d'estate?
4. La giacenza a sistema corrisponde a quella reale in magazzino?

## I KPI
| KPI | Come si calcola |
|---|---|
| Consegne puntuali (OTD, On Time Delivery) | consegne arrivate entro 15 minuti dall'orario previsto / consegne totali |
| Ordini perfetti | consegne puntuali, complete, senza danni e senza escursioni di temperatura / consegne totali |
| Fuori temperatura | consegne con temperatura oltre soglia (fresco > 4 °C, surgelato > -18 °C) / consegne totali |
| Costo per collo | costo di trasporto / colli consegnati |
| Accuratezza inventario | 1 - scarti assoluti tra colli contati e colli a sistema / colli a sistema |
| Produttività di magazzino | colli preparati / ore lavorate |

## Cosa mostrano i dati (2026)
- **Puntualità complessiva 84,1%** (84 consegne su 100 arrivano entro 15 minuti dall'orario previsto), appena sotto l'obiettivo dell'85%. Il calo di luglio e agosto riguarda tutte le filiali (traffico estivo).
- **Filiale Ovest:** da settembre la puntualità scende dall'86-89% a circa il 61%, mentre le altre filiali restano intorno all'86%. È la causa principale dei ritardi della rete e il primo punto da indagare (cambio di giri, mezzi, personale).
- **Filiale Sud:** da giugno ad agosto il 19% delle consegne di fresco (circa una su cinque) supera i 4 °C, contro meno dell'1% delle altre filiali. Problema di catena del freddo stagionale: da controllare mezzi refrigerati e tempi di scarico.
- **Filiale Est:** accuratezza dell'inventario al 97,3%, la più bassa della rete (le altre sono tra 99,0% e 99,2%).
- **Costo per collo:** 2,32 € in media, quasi uguale in tutte le filiali (da 2,31 a 2,34 €).
- **Produttività di magazzino:** da 5,5 colli per ora lavorata (Filiale Nord) a 7,8 (Filiale Ovest).

![Puntualità](immagini/puntualita.png)
![Catena del freddo](immagini/catena_freddo.png)
![Magazzino](immagini/magazzino.png)

## Parole usate
| Parola | Cosa vuol dire |
|---|---|
| Filiale | sede operativa con magazzino da cui partono le consegne di una zona |
| Collo | singolo pacco o cassa consegnato |
| Catena del freddo | mantenere il prodotto alla temperatura giusta dal produttore al cliente: fresco tra 0 e 4 °C, surgelato a -18 °C o meno |
| Escursione termica | quando la temperatura esce da quei limiti, anche per poco |
| Inventario | conteggio fisico della merce in magazzino, da confrontare con quella registrata nel sistema |

## SQL e Python: chi fa cosa
| Strumento | A cosa serve qui |
|---|---|
| SQL (`sql/schema_e_kpi.sql`) | crea le tabelle del database e interroga i dati per calcolare i KPI |
| Python (`genera_dati.py`, `analisi/`) | genera i dati simulati, ricalcola i KPI per controllarli e disegna i grafici |

## Struttura
```
genera_dati.py            genera i CSV simulati
dati/                     consegne, filiali, clienti, inventari, produttivita
sql/schema_e_kpi.sql      tabelle MySQL e query dei KPI
analisi/controllo_kpi.py  calcola i KPI in Python e controlla i totali
analisi/grafici_kpi.py    grafici dei KPI (matplotlib)
immagini/                 grafici
```

## Strumenti
MySQL, Python (Pandas, matplotlib).

## Come riprodurlo
**Grafici e controllo dei numeri (Python)**
```
pip install pandas numpy matplotlib
python genera_dati.py
python analisi/controllo_kpi.py
python analisi/grafici_kpi.py
```

**Database (MySQL Workbench)**
1. In `sql/schema_e_kpi.sql` eseguire la parte iniziale, fino alla riga "Import dei CSV": crea il database e le tabelle.
2. Importare i file della cartella `dati/` con Table Data Import Wizard, in quest'ordine: filiali, clienti, consegne, inventari, produttivita.
3. Eseguire le query da 1 a 6.

---
Mario Sabato · [LinkedIn](https://www.linkedin.com/in/mariosabato)

# Misure DAX

Crea una tabella vuota `_Misure` (Home > Inserisci dati > OK) e aggiungi queste misure.

```DAX
Consegne = COUNTROWS ( consegne )

OTD % = DIVIDE ( SUM ( consegne[puntuale] ), [Consegne] )

Ordini perfetti % =
DIVIDE (
    COUNTROWS (
        FILTER (
            consegne,
            consegne[puntuale] = 1
                && consegne[ordine_completo] = 1
                && consegne[merce_danneggiata] = 0
                && consegne[fuori_temperatura] = 0
        )
    ),
    [Consegne]
)

Fuori temperatura % = DIVIDE ( SUM ( consegne[fuori_temperatura] ), [Consegne] )

Costo per collo = DIVIDE ( SUM ( consegne[costo_eur] ), SUM ( consegne[colli] ) )

Ritardo medio (min) = AVERAGEX ( FILTER ( consegne, consegne[puntuale] = 0 ), consegne[ritardo_min] )

Accuratezza inventario % =
1 - DIVIDE (
    SUMX ( inventari, ABS ( inventari[colli_contati] - inventari[colli_sistema] ) ),
    SUM ( inventari[colli_sistema] )
)

Colli per ora = DIVIDE ( SUM ( produttivita[colli_preparati] ), SUM ( produttivita[ore_lavorate] ) )

OTD % mese precedente = CALCULATE ( [OTD %], DATEADD ( Calendario[Data], -1, MONTH ) )

Variazione OTD vs mese prec. = [OTD %] - [OTD % mese precedente]

Obiettivo OTD = 0.85
```

Formato: le misure con % in "Percentuale", 1 decimale. `Costo per collo` in Valuta €.

Tabella calendario (Modellazione > Nuova tabella):

```DAX
Calendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2026, 1, 1 ), DATE ( 2026, 12, 31 ) ),
    "Anno", YEAR ( [Date] ),
    "Mese num", MONTH ( [Date] ),
    "Mese", FORMAT ( [Date], "mmm" ),
    "Trimestre", "T" & QUARTER ( [Date] )
)
```
Rinomina la colonna `Date` in `Data`, ordina `Mese` per `Mese num` e segnala la tabella come tabella di date.

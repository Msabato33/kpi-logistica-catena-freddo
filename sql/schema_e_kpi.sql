-- KPI logistica a temperatura controllata - MySQL 8
-- Dati simulati generati da genera_dati.py

CREATE DATABASE IF NOT EXISTS kpi_logistica;
USE kpi_logistica;

CREATE TABLE filiali (
  id_filiale CHAR(3) PRIMARY KEY,
  filiale VARCHAR(40),
  regione VARCHAR(40),
  operatori_magazzino INT
);

CREATE TABLE clienti (
  id_cliente CHAR(4) PRIMARY KEY,
  tipo_cliente VARCHAR(40),
  id_filiale CHAR(3),
  FOREIGN KEY (id_filiale) REFERENCES filiali(id_filiale)
);

CREATE TABLE consegne (
  id_consegna CHAR(7) PRIMARY KEY,
  data DATE,
  id_filiale CHAR(3),
  id_cliente CHAR(4),
  tipo_prodotto VARCHAR(10),
  colli INT,
  km DECIMAL(6,1),
  ritardo_min INT,
  puntuale TINYINT,
  ordine_completo TINYINT,
  merce_danneggiata TINYINT,
  temp_max_c DECIMAL(4,1),
  fuori_temperatura TINYINT,
  costo_eur DECIMAL(8,2),
  FOREIGN KEY (id_filiale) REFERENCES filiali(id_filiale),
  FOREIGN KEY (id_cliente) REFERENCES clienti(id_cliente)
);

CREATE TABLE inventari (
  mese CHAR(7),
  id_filiale CHAR(3),
  categoria VARCHAR(20),
  colli_sistema INT,
  colli_contati INT,
  PRIMARY KEY (mese, id_filiale, categoria),
  FOREIGN KEY (id_filiale) REFERENCES filiali(id_filiale)
);

CREATE TABLE produttivita (
  data DATE,
  id_filiale CHAR(3),
  ore_lavorate DECIMAL(6,1),
  colli_preparati INT,
  PRIMARY KEY (data, id_filiale),
  FOREIGN KEY (id_filiale) REFERENCES filiali(id_filiale)
);

-- Import dei CSV (da MySQL Workbench: Table Data Import Wizard, oppure LOAD DATA LOCAL INFILE)

-- 1. KPI per filiale: puntualità (OTD), ordini perfetti, catena del freddo, costo per collo
SELECT f.filiale,
       COUNT(*)                                           AS consegne,
       ROUND(AVG(c.puntuale) * 100, 1)                    AS otd_pct,
       ROUND(AVG(c.puntuale AND c.ordine_completo
                 AND NOT c.merce_danneggiata
                 AND NOT c.fuori_temperatura) * 100, 1)   AS ordini_perfetti_pct,
       ROUND(AVG(c.fuori_temperatura) * 100, 2)           AS fuori_temp_pct,
       ROUND(SUM(c.costo_eur) / SUM(c.colli), 2)          AS costo_per_collo
FROM consegne c
JOIN filiali f ON f.id_filiale = c.id_filiale
GROUP BY f.filiale
ORDER BY otd_pct;

-- 2. Andamento mensile della puntualità per filiale (per trovare quando nasce un problema)
SELECT f.filiale,
       DATE_FORMAT(c.data, '%Y-%m')        AS mese,
       ROUND(AVG(c.puntuale) * 100, 1)     AS otd_pct
FROM consegne c
JOIN filiali f ON f.id_filiale = c.id_filiale
GROUP BY f.filiale, mese
ORDER BY f.filiale, mese;

-- 3. Catena del freddo: escursioni sul fresco nei mesi estivi
SELECT f.filiale,
       COUNT(*)                                  AS consegne_fresco_estate,
       SUM(c.fuori_temperatura)                  AS fuori_temperatura,
       ROUND(AVG(c.fuori_temperatura) * 100, 2)  AS fuori_temp_pct
FROM consegne c
JOIN filiali f ON f.id_filiale = c.id_filiale
WHERE c.tipo_prodotto = 'Fresco' AND MONTH(c.data) BETWEEN 6 AND 8
GROUP BY f.filiale
ORDER BY fuori_temp_pct DESC;

-- 4. I 10 clienti con più consegne in ritardo
SELECT c.id_cliente, cl.tipo_cliente,
       COUNT(*) AS consegne,
       SUM(1 - c.puntuale) AS in_ritardo
FROM consegne c
JOIN clienti cl ON cl.id_cliente = c.id_cliente
GROUP BY c.id_cliente, cl.tipo_cliente
ORDER BY in_ritardo DESC
LIMIT 10;

-- 5. Accuratezza dell'inventario per filiale: quanto il contato si scosta dal sistema
--    ABS toglie il segno: un collo in più e uno in meno sono due errori
SELECT f.filiale,
       ROUND((1 - SUM(ABS(i.colli_contati - i.colli_sistema))
                  / SUM(i.colli_sistema)) * 100, 2)        AS accuratezza_pct
FROM inventari i
JOIN filiali f ON f.id_filiale = i.id_filiale
GROUP BY f.filiale
ORDER BY accuratezza_pct;

-- 6. Produttività di magazzino per filiale: colli preparati per ora lavorata
SELECT f.filiale,
       ROUND(SUM(p.colli_preparati) / SUM(p.ore_lavorate), 2) AS colli_per_ora
FROM produttivita p
JOIN filiali f ON f.id_filiale = p.id_filiale
GROUP BY f.filiale
ORDER BY colli_per_ora DESC;

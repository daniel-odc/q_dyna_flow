# Comportamento statico: curve velocità / densità

La scelta del percorso rallenta le tratte caricate dalla domanda assegnata: la velocità di una tratta caricata diventa
`velocità libera x fattore`, il fattore essendo letto in queste curve alla **densità statica** della tratta (le persone
o i veicoli assegnati a essa per m² per i pedoni, per km e corsia per le auto, come se tutta la domanda fosse nella rete
contemporaneamente). I percorsi successivi (algoritmo multi-percorso) possono quindi evitare le tratte caricate. I tipi
di tratta senza curva mantengono la loro velocità.

## Pulsanti

- **Predefinite**: sostituisce le curve con quelle del modello del tipo di scenario (`templates/curves/<type>/static`).
- **Importa...**: sostituisce le curve con quelle di un file csv: le densità nella prima colonna, una colonna per tipo
  di tratta (il formato `speed_curves.csv` della cartella di uno scenario).
- **Esporta...**: salva le curve come file csv.

Un avviso mostra i tipi di tratta della rete (connettori e archi ignorati esclusi) che non hanno colonna.

## Grafico e tabella

Il grafico disegna una curva per tipo di tratta: la quota della velocità libera mantenuta (Y) in funzione della densità
(X). La tabella contiene i valori, nell'unità di densità del tipo di scenario; le curve sono lineari tra le sue righe e
costanti oltre. I valori si possono modificare, e copiare (Ctrl+C) e incollare (Ctrl+V) da o verso un foglio di
calcolo; le etichette e il numero di righe e colonne non si possono cambiare (non c'è un pulsante per aggiungerle o
rimuoverle): le curve si caricano con *Predefinite* e *Importa...*. Un clic sulla prima cella seleziona tutta la
tabella.

## Auto

I modelli per le auto sono curve BPR (Bureau of Public Roads, 1964) dei tipi di strada da 1 a 4; le formule e le fonti
sono in `docs/model.md` (*Cars: density curves*, in inglese).

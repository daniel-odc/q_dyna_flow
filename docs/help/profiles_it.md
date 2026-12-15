# Profili

> **Solo assegnazione dinamica.** I profili dicono *quando* la domanda entra nella rete: sono usati dall'assegnazione
> dinamica, non dall'assegnazione statica (scelta del percorso e volumi statici). Se si eseguono solo assegnazioni
> statiche, si possono ignorare questa scheda e la scheda *Profili OD*.

Un profilo distribuisce nel tempo la domanda di una coppia OD: una colonna per intervallo di tempo, la quota della
domanda che entra durante l'intervallo, in %. Ogni coppia OD segue un profilo, scelto nella scheda *Profili OD*.

## Opzioni (prima riga)

- **Partenze / Arrivi**: i profili danno le partenze dalle origini, o gli arrivi alle destinazioni. Con *Arrivi*, ogni
  percorso parte prima del suo tempo di percorrenza in modo che la sua domanda arrivi come indicato (opzione della
  scheda Calcolo *Profili dati come arrivi*, spuntata con essa).
- **Partenze su** (o *Arrivi su*): durata dei profili, in ore, minuti o secondi.
- **Passo temporale**: durata di ogni intervallo (una colonna ciascuno), nell'unità della durata o in una più piccola.
  Non dovrebbe essere più corto del passo temporale della simulazione (scheda Calcolo).

Cambiare la durata o il passo temporale ricampiona i profili: ogni quota è distribuita uniformemente sul suo
intervallo. Con una durata più corta, la domanda oltre di essa va persa (il suo profilo somma allora meno di 100 %).

## Profili

- Il **profilo 0** è sempre **al più presto**: tutta la domanda all'inizio. È il profilo predefinito delle coppie OD e
  non può essere modificato.
- **Aggiungi profilo** aggiunge un profilo del **Tipo di profilo** scelto:
  - *Al più presto*: 100 % nel primo intervallo;
  - *Uniforme*: la stessa quota in ogni intervallo;
  - *Esponenziale*: decrescente, la maggior parte della domanda all'inizio;
  - *Gaussiano*: una campana centrata a metà della durata.
- I valori possono poi essere modificati: sono **percentuali** (digitare `20` per 20 %, `0.5` per 0,5 %). La colonna
  **Somma** è verde al 100 %, rossa altrimenti.
- **Copia / incolla**: selezionare celle e premere *Ctrl+C* per incollarle in un foglio di calcolo (come percentuali);
  selezionare una cella e premere *Ctrl+V* per incollare da essa un blocco di percentuali (il profilo 0 e le somme non
  vengono incollati); *Canc* porta a 0 % le celle selezionate. La colonna *Somma* non viene copiata.
- **Clic destro su un id di profilo**:
  - *Porta a 100 %*: i valori scalati per sommare 100 %, mantenendone la distribuzione;
  - *Sposta su* / *Sposta giù*: il profilo rinumerato (il profilo 0 resta il primo);
  - *Elimina profilo*: le coppie OD che lo seguivano seguono il profilo 0, i profili successivi salgono di una
    posizione.

  I profili OD seguono i nuovi numeri.

## Grafico e avvisi

Il grafico mostra i profili (tranne il profilo 0) in funzione del tempo; il separatore tra la tabella e il grafico può
essere spostato. Sotto, gli avvisi: profili usati nei *Profili OD* ma non definiti qui (rosso), profili definiti qui ma
non seguiti da nessuna coppia OD (arancione).

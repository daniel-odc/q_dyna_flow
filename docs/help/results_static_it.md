# Risultati statici

L'assegnazione statica (scelta del percorso) mette tutta la domanda di ogni coppia OD sul/sui suo/i percorso/i, senza
tempo: mostra **dove vanno le persone**, non quando. I suoi risultati sono scritti da *Calcola statico* o *Calcola
dinamico* (scheda Calcolo). Ogni pulsante di opzione carica il layer dello scenario selezionato nell'elenco degli
scenari (se non è ancora sulla mappa), gli applica lo stile e lo mostra da solo tra i layer dei risultati; le tratte
sono etichettate con il loro valore sotto la scala impostata nelle impostazioni della simbologia (la stessa scala delle
etichette della scheda Rete).

## Risultati

- **Assegnazione statica**: le persone assegnate a ogni tratta dalla scelta del percorso, entrambi i sensi insieme
  (campo `static`).
- **Statica per senso**: le persone assegnate a ogni tratta in ogni senso, disegnate su ciascun lato della tratta
  (campi `static_d1`, nel senso di digitalizzazione della tratta, e `static_d2`, quello opposto). Un senso che nessuno
  prende non è disegnato.
- **Tempo di sgombero statico**: il tempo necessario per sgomberare le persone assegnate a una tratta al suo flusso
  massimo (campo `static_clearance_time`, in secondi): `persone / (flusso x larghezza)`. Si usa il flusso a doppio
  senso quando il senso minoritario porta più del 2 % delle persone. I connettori non ne hanno. È un limite inferiore
  del tempo che la tratta richiede nella simulazione (nessuna coda, nessuna interazione tra le tratte).

## Percorsi

Disponibile se il calcolo ha salvato i percorsi (*Salva il file dei percorsi* spuntato nella scheda Calcolo) e ce ne
sono al massimo 10 000 (oltre, il file dei percorsi non ha geometria).

Il pulsante di opzione **Percorsi** mostra il riquadro sotto e sostituisce gli altri risultati sulla mappa (scegliere
un altro risultato nasconde i percorsi). Mostra i percorsi di una coppia OD, mantenendo lo zoom della mappa quando sono
tutti visibili (altrimenti la mappa si sposta su di essi): linee rosse con una punta di freccia alla fine (la
destinazione), ciascuna etichettata con le persone che la prendono (la domanda della coppia OD per la quota del
percorso).

- Digitare nelle caselle **Origine** e **Destinazione** per cercarle (scegliere un'origine elenca le sue destinazioni
  e mostra la prima).
- I pulsanti **precedente** e **successiva** scorrono le coppie OD una per una (la prima segue l'ultima).

Il testo sotto le caselle dà la posizione della coppia nell'elenco, le sue persone e il suo numero di percorsi.

## Avvisi

- *Gli input sono cambiati dopo questo calcolo*: un file dello scenario (matrice OD, profili, curve, impostazioni...) o
  uno dei suoi layer è stato modificato dopo la scrittura dei risultati. Sono ancora mostrati, ma potrebbero non
  corrispondere agli input attuali: eseguire di nuovo lo scenario.
- Coppie OD senza percorso, o da un nodo a se stesso: le loro persone **non sono assegnate**, le coppie sono elencate.
- *L'ultimo calcolo non è riuscito*: i risultati mostrati sono quelli del calcolo precedente.

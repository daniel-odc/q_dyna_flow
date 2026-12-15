# Risultati dinamici

L'assegnazione dinamica simula le persone (o i veicoli) che si muovono lungo i loro percorsi nel tempo, per cella (una
tratta è divisa in celle lunghe "velocità libera x passo temporale"). I suoi risultati sono scritti da *Calcola
dinamico* (scheda Calcolo). Ogni pulsante di opzione carica il layer delle celle dello scenario selezionato
nell'elenco degli scenari (se non è ancora sulla mappa), gli applica lo stile e lo mostra da solo tra i layer dei
risultati; le celle sono etichettate con il loro valore sotto la scala impostata nelle impostazioni della simbologia
(la stessa scala delle etichette della scheda Rete).

## Aggregato

Un valore per cella per l'intera simulazione, etichettato **per tratta**: l'etichetta di una tratta è il valore più
grande delle sue celle (così è mostrata anche se le celle sono troppo piccole per portare un'etichetta). Le densità
sono etichettate al decimo, gli altri indicatori all'unità:

- **Densità max**: la densità più alta raggiunta dalla cella. Colorata per livello di servizio (da A a F, poi Q); le
  densità superiori dei livelli si impostano nei parametri dinamici della scheda Calcolo.
- **Coda max**: il numero più alto di persone (veicoli) che non hanno potuto lasciare la cella in un passo.
- **Densità all'ora di punta**: la densità della cella quando la rete contiene il numero più alto di persone, stessi
  colori della densità massima.
- **Flusso max** (**Capacità max** per uno scenario auto): il flusso più alto che lascia la cella, entrambi i sensi.
- **Tempo di sgombero**: il tempo dell'ultimo passo con persone nella cella.

## Animato

**Video**: la densità delle celle a ogni passo temporale sulla mappa (colori dei livelli di servizio, connettori
esclusi). I comandi sono centrati; il cursore sotto di essi segue i passi temporali e può essere spostato per
sceglierne uno (il suo tempo è mostrato alla sua destra).

- **Riproduci**: la mappa mostra l'evoluzione della densità nel tempo, un nuovo passo temporale ogni 1 / *velocità del
  video* secondi (i passi temporali al secondo impostati nelle impostazioni del video, il pulsante a ingranaggio a
  destra), e il tempo di simulazione (HH:MM:SS) in alto a destra della mappa. Il pulsante diventa **Stop**, che ferma il
  video dove si trova; il video riparte dall'inizio se era arrivato alla fine.
- **Precedente** / **successivo**: la densità al passo temporale precedente / successivo. **Riavvia**: il primo passo
  temporale.
- **Punti** (una casella delle impostazioni del video, salvata nello scenario, spuntata per un nuovo scenario): punti
  che si muovono lungo gli archi, accanto ai colori di densità, a destra del senso del flusso (una seconda linea
  dall'altro lato dove ci sono persone anche nel senso opposto, pedoni). I punti vanno veloci dove il flusso è libero
  (livello di servizio A) e quasi si fermano in una coda (F, Q). Sono schematici: non sono le persone né i veicoli, e
  la loro velocità è sullo schermo (la stessa a qualsiasi scala), non in metri al secondo. Punti e colori non
  richiedono altro che la tabella dinamica; con i punti, un modello grande è disegnato più lentamente (circa 0,1 s in
  più ogni 20 000 celle visibili: fare zoom per riprodurlo più velocemente).
- **Impostazioni** (ingranaggio), salvate nello scenario: la *velocità del video*, l'*ora di inizio* (l'etichetta del
  tempo mostra il tempo di simulazione a partire da essa: con un'ora di inizio 08:00:00 e un passo temporale di 1 s,
  l'etichetta mostra 08:00:00, 08:00:01...), la *posizione* dell'etichetta del tempo sulla mappa (in alto a destra,
  destra, in basso a destra, in basso, in basso a sinistra, sinistra, in alto a sinistra, in alto) e i *Punti* (sopra).
  **Cancella** (pennello): rimuove dalla mappa l'etichetta del tempo e i segnali di stop (sono rimossi anche alla
  chiusura del plugin).
- Scegliere un risultato della scheda *Aggregato*, o dei risultati statici, sostituisce il video sulla mappa.

**Serie temporali**: i risultati delle celle **selezionate sulla mappa** (selezionarle nel layer del video o in un
risultato aggregato) lungo la simulazione. Spuntare i risultati a sinistra (densità, popolazione in ogni senso, coda,
flusso, velocità); con risultati di unità diverse ci sono due assi Y (la prima unità a sinistra, le altre a destra).
L'asse del tempo mostra MM:SS, o HH:MM:SS se la simulazione dura più di un'ora. Una cella è indicata nella legenda con
il suo nome (il nome della sua tratta), altrimenti con il suo id. Sono rappresentate al massimo 12 celle.

## Avvisi

- *Gli input sono cambiati dopo questo calcolo*: un file dello scenario o uno dei suoi layer è stato modificato dopo
  la scrittura dei risultati. Sono ancora mostrati, ma potrebbero non corrispondere agli input attuali: eseguire di
  nuovo lo scenario.
- *La rete è bloccata da flussi opposti*: nessuno poteva più muoversi (persone che si incrociavano in sensi opposti su
  una tratta si sono bloccate a vicenda): la simulazione si è fermata, i tempi di sgombero non sono validi. Il
  messaggio (finestra di messaggio, console, avvisi della scheda Risultati) dà l'ora di arresto, le **tratte
  bloccate** (il loro `fid` nel layer della rete: le celle in cui entrambi i sensi sono occupati quando la simulazione
  si ferma) e le **coppie OD** delle persone bloccate lì, con il loro numero. Il `fid` non può essere modificato nel
  layer della rete caricato dal plugin. In uno scenario auto gli archi sono a senso unico, quindi non ci sono flussi
  opposti: il messaggio dice *La rete è bloccata* (veicoli che si bloccano a vicenda), le tratte bloccate sono le celle
  piene di veicoli (90 % della loro popolazione massima o più) e le coppie OD sono quelle dei veicoli bloccati lì.
- *L'ultimo calcolo non è riuscito*: per esempio il tempo di simulazione era troppo corto (c'erano ancora persone nella
  rete al tempo massimo di simulazione: aumentarlo, scheda Calcolo). I risultati mostrati sono quelli del calcolo
  precedente.

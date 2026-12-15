# Percorsi

La scheda mostra l'**algoritmo di scelta del percorso** dello scenario (impostato nella scheda Calcolo) e ha due
riquadri: i percorsi trovati dall'algoritmo (*Percorsi attuali*) e i percorsi che si forzano attraverso punti
(*Percorsi forzati*).

## Percorsi attuali

**Calcola percorsi** esegue la scelta del percorso (come il primo passo di un calcolo) ed elenca i percorsi: origine,
destinazione, persone, quota, profilo, lunghezza e tempo di viaggio. Cercare l'**origine** e la **destinazione** di
una coppia OD (digitare per cercare), scorrere le coppie OD una per una con i pulsanti **precedente / successiva**, o
selezionare una riga della tabella: i percorsi della coppia sono disegnati sulla mappa (linee rosse con una punta di
freccia alla destinazione, etichettate con le persone che prendono ogni percorso; lo zoom è mantenuto quando sono tutti
visibili, altrimenti la mappa si sposta su di essi). I pulsanti precedente / successiva sono in grigio finché i
percorsi non sono calcolati. È lo stesso componente del risultato *Percorsi* della scheda Risultati.

## Percorsi forzati

Un percorso forzato va da un'origine a una destinazione **passando per punti intermedi** (ciascuno ricondotto al nodo
più vicino della rete, i tratti tra di essi essendo percorsi minimi a velocità libera). I percorsi forzati di una
coppia OD **sostituiscono** i percorsi dell'algoritmo per quella coppia.

- **Aggiungi** / **rimuovi** un percorso; **precedente** / **successivo** mostrano i percorsi forzati uno per uno sulla
  mappa: il nodo di origine (verde), il nodo di destinazione (rosso), i punti intermedi (blu) con il loro ordine come
  etichetta, e l'itinerario seguito dal percorso (linea arancione tratteggiata). Gli stili sono
  `styles/manual_path.qml` (punti) e `styles/manual_route.qml` (itinerario): si possono modificare.
- La prima colonna della tabella è il **numero del percorso**: fare clic per selezionare la riga e mostrare il percorso
  sulla mappa, con gli altri percorsi forzati della sua coppia OD (trasparenza 50 %), il percorso minimo per la quota
  mancante quando la coppia è completata (vedere gli avvisi), e la quota di ogni percorso come etichetta.
- **Origine** e **destinazione**: id OD. **Domanda**: la domanda completa della coppia OD (100 %) dalla matrice OD, non
  modificabile; fare clic destro e scegliere *Aggiorna la domanda* per modificarla una volta, il che aggiorna la
  matrice OD. **Quota**: la quota della domanda della coppia OD che prende questo percorso (`70%`). **Profilo**: il
  profilo di domanda, scelto tra i profili dello scenario. **Punti intermedi**: `lat, lng; lat, lng` (WGS84, i punti
  sono conservati nel SR della rete).
- **Clic destro** sulla cella dell'origine o della destinazione, poi *Scegli sulla mappa*: fare clic sul nodo OD sulla
  mappa. Clic destro sulla cella dei punti intermedi, poi:
  - *Scegli sulla mappa*: fare clic sui punti intermedi sulla mappa, uno dopo l'altro (clic destro: fine, Esc:
    interrompi);
  - *Elimina i punti intermedi*;
  - *Riordina i punti intermedi*: il percorso è mostrato, poi fare clic sui suoi punti intermedi sulla mappa nel nuovo
    ordine (clic destro: applica con i punti non cliccati dopo gli altri, Esc: annulla).

### Avvisi

- Quando le quote dei percorsi forzati di una coppia OD **non sommano 100 %**, un riquadro di avviso lo segnala. Se la
  somma è inferiore a 100 %, spuntare **Completa la quota sul percorso minimo**: la quota mancante prende allora il/i
  percorso/i restituito/i dall'algoritmo per quella coppia (nelle proporzioni delle loro quote). Altrimenti la domanda
  della coppia non è tutta assegnata.
- Quando non esiste nessun percorso con i punti intermedi di un percorso (o un id OD non è un nodo OD), un riquadro di
  avviso indica il percorso.
- Quando i punti intermedi fanno **ripassare un percorso su una tratta** (un'inversione a U: la simulazione non
  consente a un percorso di passare due volte sulla stessa tratta), un riquadro di avviso indica il percorso e la/le
  tratta/e con il loro fid, e compare una finestra di messaggio quando la causa è un punto intermedio scelto sulla
  mappa.

La scheda Calcolo, *Parametri statici*, ha una casella **Usa i percorsi forzati** quando ci sono percorsi forzati:
spuntata (predefinito), l'assegnazione li usa; non spuntata, solo l'algoritmo.

I percorsi forzati sono salvati con lo scenario (`manual_paths.csv`, con la colonna `complete`).

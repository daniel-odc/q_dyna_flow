# Calcolo

Uno scenario si esegue in due passi: l'**assegnazione statica** (scelta del percorso: i percorsi delle coppie OD e la
domanda su ogni tratta, sull'intera domanda) e, facoltativamente, l'**assegnazione dinamica** (la simulazione delle
persone o dei veicoli che si muovono lungo quei percorsi nel tempo, con i profili di domanda). I parametri di ogni passo
si impostano nel proprio riquadro, per lo scenario attuale.

## Parametri statici

**Algoritmo di scelta del percorso**

- **Percorso minimo**: tutta la domanda di una coppia OD prende il suo percorso minimo, **per tempo di viaggio**
  (predefinito, a velocità libere) o **per distanza**.
- **Multi-percorso**: la domanda di una coppia OD è ripartita tra più percorsi, nelle quote indicate nella tabella
  (vedere il pulsante di guida accanto): la prima quota sul percorso minimo, la seconda sul successivo, e così via.
  *Numero max di percorsi per OD* imposta il numero di quote (la tabella segue ciò che si digita); la colonna *Somma* è
  verde al 100 %, rossa altrimenti, e il pulsante *100 %* scala le quote a 100 % mantenendone le proporzioni.
- **Equilibrio**: la domanda ripartita tra i percorsi in modo che nessuno sia più veloce degli altri (*numero max di
  percorsi per OD*). **Non ancora implementato**: in grigio, non può essere selezionato.

Il pulsante di guida della riga spiega la scelta del percorso.

**Salva il file dei percorsi**: spuntato (predefinito), il calcolo scrive i percorsi delle coppie OD (una riga per
percorso), che il risultato *Percorsi* della scheda Risultati mostra sulla mappa. Oltre 10 000 percorsi il file è una
tabella senza geometria (molto più leggera: un modello grande ha milioni di percorsi), e i percorsi non possono essere
mostrati sulla mappa. Non spuntato, non viene scritto nessun file dei percorsi e il risultato *Percorsi* è disattivato.

I percorsi forzati attraverso punti nel modulo *Percorsi* (avanzato) sostituiscono i percorsi della loro coppia OD,
qualunque sia l'algoritmo.

## Parametri dinamici

- **Passo temporale della simulazione** e **Tempo massimo di simulazione**: vedere il pulsante di guida del riquadro.
- **Impostazioni...**: impostazioni avanzate dell'assegnazione dinamica:
  - *Livelli di servizio da A a F*: le densità superiori dei livelli di servizio (oltre F: Q), usate per colorare i
    risultati;
  - *Bloccata dopo (passi)*: la simulazione si ferma, considerando la rete bloccata, dopo questo numero di passi senza
    alcun movimento;
  - *Velocità e flussi in funzione della densità*: applica le curve flusso / densità (modulo *Comportamento dinamico*)
    invece di velocità e flussi costanti;
  - *Leviga i profili di domanda*: la domanda varia linearmente all'interno di ogni intervallo dei profili invece di
    essere costante;
  - *Profili dati come arrivi*: i profili danno gli arrivi alle destinazioni: ogni percorso parte prima del suo tempo di
    percorrenza (impostato anche nella scheda *Profili*);
  - *Lunghezza del veicolo* (auto): lunghezza media di un veicolo in coda, che dà la densità massima delle tratte.

I profili di domanda sono usati solo dall'assegnazione dinamica (schede *Profili* e *Profili OD*).

## Esecuzione

- **Eseguire più scenari?** spuntato: l'elenco degli scenari mostra una casella per scenario, e i pulsanti eseguono gli
  scenari spuntati uno dopo l'altro (altrimenti lo scenario attuale).
- **Calcola statico**: la scelta del percorso e l'assegnazione statica; i risultati sono i layer dell'assegnazione
  statica (totale e per senso) e i percorsi.
- **Calcola dinamico**: l'assegnazione statica poi l'assegnazione dinamica (non ci sono risultati dinamici senza quelli
  statici); i risultati sono i layer dell'assegnazione statica, il layer delle celle, che può essere animato con il
  controller temporale di QGIS, e le serie temporali. Non disponibile (in grigio) per uno scenario con più di 1000
  coppie OD con domanda (`DYNAMIC_MAX_OD`): questo limite è temporaneo.

Ogni scenario viene eseguito con **i propri parametri** (quelli salvati nel suo `scenario.json`), non con quelli
mostrati per lo scenario attuale. La barra di avanzamento segue gli scenari; **Annulla** si ferma dopo lo scenario in
corso. I parametri di ogni calcolo e i suoi messaggi sono scritti nella console dei messaggi (pulsante per svuotarla);
la scheda Calcolo resta visibile: aprire la scheda *Risultati* per vedere i risultati.

# Stop and go

Lo stop and go chiude e apre gli archi a cicli, per esempio per simulare semafori o varchi che lasciano passare le
persone a turno.

## 1. Id di stop and go

Selezionare archi del layer della rete dello scenario sulla mappa, digitare un id e fare clic su **Imposta l'id sugli
archi selezionati**. L'id è scritto nel campo `stop_and_go_id` del layer della rete (il campo è aggiunto se non c'è).
Gli archi con lo stesso id si chiudono e si aprono insieme. Spuntare la casella dell'occhio (*Mostra le tratte stop and
go*) per vederli sulla mappa: un cerchio al centro di ogni tratta con il suo id (`styles/stop_and_go.qml`). I cerchi e
gli id degli archi di un ciclo hanno lo stesso colore, mostrato accanto al nome del ciclo nella tabella.

## 2. Cicli

Un ciclo ha un'**unità** (secondi come predefinito, o minuti: come sono mostrati i suoi tempi), un **nome**, un'**ora di
inizio**, una **durata** (nell'unità) e un'**ora di fine** (vuota: fino alla fine della simulazione). Si ripete a ogni
durata, dalla sua ora di inizio alla sua ora di fine. Fare clic sul pulsante **+** per aggiungerlo. La tabella dei cicli
è modificabile (doppio clic su una cella; l'unità è un elenco) e un clic destro su una riga offre *Rimuovi ciclo*
(con il suo fasaggio).

## 3. Gestione dello stop and go

Scegliere un ciclo e un id di stop and go (*Arco*), poi fare clic sul pulsante **+** (*Aggiungi archi al ciclo*):
compare una riga nella tabella del fasaggio, con un asse del tempo nell'unità del ciclo (tacche principali ogni 10
unità). In ogni riga il rettangolo **verde** è il tempo di via (gli archi sono aperti) e la parte **rossa** è il tempo
di arresto (chiusi). Spostare il rettangolo verde con il mouse, o trascinarne i bordi, per impostare quando il via
inizia e finisce. Fare clic destro su una riga per passare il suo schema da **stop / go / stop** (verde al centro) a
**go / stop / go** (rosso al centro), o per rimuoverla dal ciclo.

Un **avviso** è mostrato quando il piano non è coerente: gli archi di un id sono in più cicli attivi
contemporaneamente, o nessun arco della rete ha un id del piano.

## Calcolo e animazione

Nella scheda Calcolo, *Parametri dinamici*, la casella **Usa lo Stop & Go** (visibile una volta definito lo stop and go)
applica i cicli all'assegnazione dinamica; non spuntata, sono ignorati. Nell'animazione dei risultati (scheda
*Animato*) un **segnale di stop** è mostrato al centro di ogni tratta chiusa e rimosso mentre è aperta (tempo di via).

Le vecchie regole per nome di tratta (delle versioni precedenti) sono ancora applicate; la scheda le segnala e può
rimuoverle.

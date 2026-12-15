# Matrice OD

La domanda da ogni **origine** (righe) a ogni **destinazione** (colonne), identificate dal loro id OD (campo `od_id`
del layer dei nodi OD). Ogni nodo OD è un'origine e una destinazione. Una **cella vuota** è una coppia OD senza record
(nessuna domanda); **0** è il record di una domanda nulla. Digitare un valore in una cella vuota crea il record;
svuotare una cella (testo vuoto o *Canc*) lo elimina.

Sono salvati solo i record, subito dopo ogni modifica, in `od_matrix` (colonne `origin`, `destination`, `volume`) e
`od_profiles` (colonne `origin`, `destination`, `profile_id`, le coppie che non seguono il profilo 0). I file sono CSV
sotto un numero di coppie OD e Parquet da quel numero in su (*Impostazioni > Impostazioni delle matrici*, 1000 come
predefinito); uno scenario aperto con file nell'altro formato viene convertito.

## Creare la matrice

- **Tabelle dai nodi OD** (mostrato finché la matrice è vuota o senza volumi): una matrice vuota, con una riga e una
  colonna per nodo del layer dei nodi OD.
- **Importa file di matrice**: file csv, xls, xlsx o dbf, in
  - **colonne**: una riga per coppia OD, con un campo delle origini, un campo delle destinazioni e un campo dei volumi,
    scelti nella finestra di dialogo (gli altri campi sono ignorati; una coppia indicata due volte viene sommata);
  - **quadrata**: prima colonna = origini, prima riga = destinazioni, celle = volumi.

  Gli id OD sono interi, i volumi numeri positivi (celle vuote: 0, virgola decimale accettata). La matrice importata
  sostituisce quella attuale.

## Modifica

- **Ripristina la matrice precedente**: la matrice (e i profili OD) come salvata prima dell'ultima modifica; ogni clic
  torna indietro di una modifica (le ultime 10 modifiche della sessione, per scenario).
- **Celle**: digitare un valore (vuoto: 0).
- **Totali** (blu, prima riga e colonna): il totale attratto da ogni destinazione ed emesso da ogni origine. Modificare
  un totale scala le celle della sua riga o colonna per raggiungerlo (una riga di zeri lo riceve in modo uniforme,
  esclusa la coppia del nodo con se stesso). Il totale diventa **verde** se è diminuito, **rosso** se è aumentato.
- **Clic destro su un id OD**: *Zoom sul centroide* (la mappa centrata sul nodo OD), *Aggiungi riga* / *Aggiungi
  colonna* (nuovo id OD, di zeri), *Elimina riga* / *Elimina colonna* (dopo conferma).
- **Copia / incolla**: selezionare celle e premere *Ctrl+C* per incollarle in un foglio di calcolo; selezionare una
  cella e premere *Ctrl+V* per incollare da essa un blocco copiato da un foglio di calcolo (le celle dei totali non
  vengono incollate); *Canc* porta a 0 le celle selezionate.

## Controlli

Il riquadro arancione (fare clic per aprirlo) elenca le origini e le destinazioni assenti dal layer dei nodi OD, e
quelle non collegate alla rete: nessuna estremità di una tratta connettore (tipo 0) entro la tolleranza dei nodi.

## Matrici grandi

Oltre 1000 origini o 10 000 celle, viene mostrata una finestra delle prime 100 origini x 100 destinazioni (in ordine
crescente di id OD), anche subito dopo l'importazione di un file di matrice: digitare un id OD (mostrato a partire da
esso) o id OD e intervalli (`12, 20-35`) in *Origini* e *Destinazioni*, poi *Mostra*. I totali sono quelli dell'intera
matrice. La scheda Profili OD ha le proprie caselle di ricerca *Origini* e *Destinazioni*.

## Mostra attributi dei nodi

Stile del layer dei nodi OD sulla mappa:

- *Stile grezzo*: lo stile di base dei nodi OD;
- *Emissioni/Attrazioni*: cerchi dimensionati sul totale emesso + attratto da ogni nodo, torta delle quote emessa e
  attratta;
- *Origini*: i nodi che emettono domanda, cerchi dimensionati sul totale emesso;
- *Destinazioni*: i nodi che attraggono domanda, cerchi dimensionati sul totale attratto.

I tre stili condividono la scala (area proporzionale al valore, 15 mm per il maggiore totale emesso + attratto). Gli
stili sono i file `styles/od_nodes_*.qml`; i totali provengono dalla matrice (campi `qdf_emitted`, `qdf_attracted` e
`qdf_total` uniti al layer, non scritti in esso; totali maggiori nelle variabili del layer `qdf_max_emitted`,
`qdf_max_attracted`, `qdf_max_total`). Quando nessun nodo può essere mostrato, la riga di stato indica il motivo
(nessun volume, o nessun id OD del layer nella matrice).

Selezionare uno scenario spunta i suoi layer della rete e dei nodi OD nel pannello dei layer e toglie la spunta a
quelli degli altri scenari.

# Guida utente di QDynaFlow

*[English](user_guide.md) · [Français](user_guide_fr.md) · [Español](user_guide_es.md) ·
[Português (Brasil)](user_guide_pt.md)*

# Introduzione

`QDynaFlow` è uno strumento di simulazione statica e dinamica dei **flussi di pedoni e di auto**.

È un'alternativa libera e open source a software commerciali come
[PTV Visum](https://www.ptvgroup.com/en/products/ptv-visum), [Aimsun](https://www.aimsun.com/),
[Legion](https://www.bentley.com/software/legion/) o [Pathfinder](https://www.thunderheadeng.com/pathfinder). Non
intende sostituire questi strumenti completi e affermati: è un'opzione più semplice per chi vuole modelli leggeri ed
economici, con ipotesi e risultati facili da condividere.

`QDynaFlow` è pensato soprattutto per i pedoni, per modellizzare i movimenti di folla:

* in ambienti chiusi: edifici, stadi, stazioni ferroviarie...
* in ambienti aperti: parchi divertimento, quartieri, zone turistiche...

Non è ottimizzato per modelli molto grandi, come i modelli strategici regionali. Può anche modellizzare le auto, con
alcune differenze nella modifica della rete rispetto ai modelli pedonali.

Gli input sono quelli dei classici strumenti di modellizzazione statica:

* un layer di **rete**;
* un layer di **nodi OD** (le origini e le destinazioni);
* una **matrice OD**, che dà la domanda tra ogni coppia di nodi OD.

La parte dinamica viene dai **profili di domanda**: le partenze (o gli arrivi) di ogni coppia OD nel tempo.

Lo strumento funziona in QGIS per sfruttarne al meglio le capacità di modifica e di cartografia. Il motore può essere
usato anche senza QGIS, con un'altra interfaccia o dalla riga di comando (vedere la [guida del motore](engine_guide.md),
in inglese).

Questa guida contiene:

* una [presentazione rapida](#presentazione-rapida): un video che mostra come creare un progetto da zero, costruire un
  modello pedonale e analizzarne i risultati;
* le [funzioni principali](#funzioni-principali) e i [moduli avanzati](#moduli-avanzati) del plugin;
* [come funziona davvero](#come-funziona-davvero);
* le [impostazioni](#impostazioni).

# Presentazione rapida

Guardate il video di presentazione rapida su YouTube (13 min, sottotitolato in italiano):

[![Video di presentazione rapida di QDynaFlow](https://img.youtube.com/vi/Psk9GFKJVvI/maxresdefault.jpg)](https://www.youtube.com/watch?v=Psk9GFKJVvI&cc_load_policy=1&cc_lang_pref=it)

In breve, un modello si costruisce in sei passi, una scheda ciascuno:

1. **Progetto**: *Progetto > Nuovo progetto...*, scegliere un SR[^sr] e una cartella vuota.
2. **Scenario**: aggiungere uno scenario (pedoni o auto) con un layer di rete e un layer di nodi OD.
3. **Rete**: disegnare o importare gli archi, compilarne gli attributi, poi controllare la rete.
4. **Domanda**: compilare la matrice OD e, per un calcolo dinamico, i profili.
5. **Calcolo**: scegliere l'algoritmo di scelta del percorso, poi *Calcola statico* o *Calcola dinamico*.
6. **Risultati**: mostrare sulla mappa l'assegnazione statica, i percorsi, gli indicatori dinamici e l'animazione.

# Funzioni principali

*Plugin > QDynaFlow* apre la finestra del plugin:

* i menu in alto;
* l'**elenco degli scenari** a sinistra;
* **una scheda per passo** a destra;
* i **messaggi** in basso.

Ogni modifica è salvata subito nella cartella del progetto: non c'è un pulsante *Salva*.

![La finestra del plugin](images/it/02_scenario.png)

Il pannello dei messaggi (e la scheda *QDynaFlow* del pannello *Messaggi di log* di QGIS) mostra cosa fanno il plugin e
il motore: layer letti, celle incollate, archi aggiornati, calcoli avviati... Gli avvisi sono in arancione e gli errori
in rosso. Il pulsante con la scopa, in alto a destra, lo svuota.

Le operazioni lunghe mostrano un riquadro di attesa; i calcoli mostrano una barra di avanzamento con un pulsante
*Annulla*.

## Creazione del progetto

**Progetto > Nuovo progetto...** apre un riquadro nella scheda Progetto per scegliere:

* il **SR**: scegliere un SR proiettato (in metri). Non può essere cambiato in seguito. Per impostazione predefinita è
  il SR del progetto QGIS se proiettato, altrimenti il SR ufficiale del paese delle impostazioni regionali di Windows,
  altrimenti EPSG:3857;
* il **nome** (per impostazione predefinita, il nome della cartella);
* una **cartella vuota**.

**Progetto > Apri progetto...** apre una cartella che contiene un `project.json`.

La scheda **Progetto** mostra:

* il nome, il cliente e la descrizione dello studio (modificabili);
* la cartella e il SR (sola lettura).

![Scheda Progetto](images/it/01_project.png)

Un progetto è una cartella autonoma che può essere spostata o condivisa. I nomi tra [parentesi quadre] sono liberi:

```
[progetto]/
    project.json                    nome, SR, cliente, descrizione, tipi di arco
    layers/
        [rete].gpkg                 layer GIS del progetto, un layer per GeoPackage
        [nodi_od].gpkg
    scenarios/
        [scenario]/
            scenario.json           tipo, impostazioni e layer dello scenario
            od_matrix.csv           matrice OD (.parquet per le matrici grandi), profili, curve, percorsi forzati...
            results/
                [scenario]_sections.parquet   assegnazione statica per tratta
                [scenario]_routes.parquet     percorsi
                [scenario]_cells.parquet      indicatori dinamici per cella
                [scenario]_dynamic.parquet    ogni cella a ogni passo temporale
                [scenario]_summary.json       indicatori della rete
```

La cartella di uno scenario contiene i suoi input e i suoi risultati, quindi può essere copiata per intero.

## Scenari

Uno scenario è un insieme di input (rete, nodi OD, domanda, parametri) con i suoi risultati.

L'**elenco degli scenari**, a sinistra, seleziona lo scenario che le schede modificano. I suoi pulsanti:

* **aggiungere** uno scenario;
* **copiare** uno scenario: i suoi input, non i suoi risultati;
* **rinominare** uno scenario;
* **eliminare** uno scenario: la sua cartella viene cancellata, risultati compresi.

Gli scenari sono ordinati per nome finché non se ne sposta uno con un clic destro (*Sposta su*, *Sposta giù*).
Trascinare il separatore per ridimensionare l'elenco, o nasconderlo con *Visualizza > Elenco degli scenari*.

Selezionando uno scenario, i suoi layer di rete e di nodi OD vengono aggiunti alla mappa, nel gruppo
`QDynaFlow > inputs` del pannello dei layer. Mantengono il proprio stile se ne hanno uno, altrimenti ricevono lo stile
del plugin.

Ogni scenario ha un **tipo**, scelto alla creazione e poi in sola lettura:

| | Pedoni | Auto |
|---|---|---|
| Archi | doppio senso (o senso unico) | senso unico: disegnare entrambi i sensi |
| Capacità | larghezza (m), densità max (pers./m²), flussi in un senso e in due sensi (pers./m/min) | numero di corsie, capacità (veic./h/corsia) |
| Velocità libera | m/s | km/h |
| Densità nei risultati | pers./m² | veic./km/corsia |

**Nuovo scenario** (*Aggiungi* o *Copia* nell'elenco) chiede:

* un nome;
* il tipo;
* l'inizio: uno scenario vuoto o una copia di un altro scenario.

Il layer di rete (linee) e il layer di nodi OD (punti) possono essere, ciascuno:

* un **layer del progetto** (la cartella `layers`), condiviso con gli altri scenari che lo usano;
* una **copia** di un layer del progetto;
* **importato da un file** (shapefile, GeoPackage, GeoJSON, GeoParquet...): il file viene riproiettato nel SR del
  progetto e i suoi campi vengono associati ai campi standard (quelli obbligatori in grassetto). Un campo standard
  assente dal file riceve un valore predefinito;
* un **nuovo layer vuoto** con i campi standard.

La scheda **Scenario** mostra il tipo, il nome e i layer dello scenario:

* il pulsante accanto al nome rinomina lo scenario;
* il pulsante accanto a un layer lo sostituisce;
* sotto ogni layer, **Controlli** elenca gli errori che impediscono un calcolo (campo obbligatorio mancante, valori non
  positivi, linee multiparte, id OD duplicati, nodi OD troppo vicini, SR errato...) e gli avvisi;
* gli id OD duplicati possono essere eliminati con il pulsante della chiave inglese.

I nomi degli scenari sono nomi di cartella: non possono essere `results`, contenere `< > : " / \ | ? *` o terminare con
uno spazio o un punto.

## Modifica della rete

La rete è fatta di **archi** (linee):

* i **connettori** (tipo 0) collegano i nodi OD alla rete: ogni arco che tocca un nodo OD deve essere un connettore;
* gli altri tipi sono
    * **piano**, **rampa**, **scale**, **scala mobile** e **ascensore** per i *pedoni*, e
    * **strada locale**, **strada urbana**, **strada principale** e **autostrada** per le *auto*.

Si gestiscono in

> *Impostazioni > Impostazioni della rete...*.

I campi standard sono:

| Campo         | Tipo    | Tipo di scenario | Descrizione                                                                                                     | Obbligatorio |
|---------------|---------|------------------|-----------------------------------------------------------------------------------------------------------------|--------------|
| `type`        | `int`   | tutti            | Codice del tipo di arco: `0` connettore, `1` piano, `2` rampa, `3` scale, `4` scala mobile, `5` ascensore (auto: `1` strada locale, `2` strada urbana, `3` strada principale, `4` autostrada) | sì           |
| `speed`       | `float` | tutti            | Velocità libera: `m/s` per i pedoni, `km/h` per le auto                                                         | sì           |
| `width`       | `float` | pedoni           | Larghezza dell'arco, in `m`                                                                                     | sì           |
| `max_density` | `float` | pedoni           | Densità massima, in `pers./m²`: quando è raggiunta, nessuno può entrare nell'arco e la coda risale sugli archi precedenti | sì           |
| `fr_1w`       | `int`   | pedoni           | Flusso massimo quando tutti camminano nello stesso senso, in `pers./m/min`                                       | sì           |
| `fr_2w`       | `int`   | pedoni           | Flusso massimo quando si cammina nei due sensi, in `pers./m/min` (predefinito: `fr_1w`)                          | no           |
| `nb_lanes`    | `int`   | auto             | Numero di corsie                                                                                                | sì           |
| `throughput`  | `int`   | auto             | Capacità massima, in `veic./h/corsia`                                                                            | sì           |
| `id`          | `int`   | tutti            | Identificativo libero. I messaggi identificano gli archi con il loro `fid`, che QGIS assegna e mantiene unico   | no           |
| `name`        | `str`   | tutti            | Nome dell'arco                                                                                                  | no           |
| `status`      | `str`   | tutti            | Vuoto: l'arco è disponibile. Qualsiasi valore: l'arco è ignorato e nessun percorso può usarlo                   | no           |
| `pop_init`    | `int`   | tutti            | Persone (veicoli) sull'arco all'inizio della simulazione                                                        | no           |
| `z_start`     | `float` | tutti            | Quota dell'inizio dell'arco, in `m` (con `z_end`, serve per la lunghezza dell'arco)                             | no           |
| `z_end`       | `float` | tutti            | Quota della fine dell'arco, in `m`                                                                              | no           |
| `area`        | `float` | pedoni           | Superficie dell'arco, in `m²` (predefinita: larghezza x lunghezza)                                              | no           |
| `one_way`     | `str`   | pedoni           | Qualsiasi valore: l'arco si percorre solo nel suo senso di digitalizzazione. Vuoto: nei due sensi               | no           |

In tutti i messaggi, gli archi sono identificati dal loro `fid` (in QGIS: *Seleziona per espressione* `$id`).

![Scheda Rete](images/it/03_network.png)

La scheda **Rete** modifica il layer di rete dello scenario; le modifiche sono salvate subito nel layer.

**Zoom sulla rete attuale** mostra solo la rete di questo scenario e vi fa lo zoom.

**Controlla** (pulsante con il punto interrogativo) elenca i problemi del layer salvato:

* **errori** (rosso): un attributo obbligatorio è vuoto, o un arco che tocca un nodo OD non è un connettore;
* **avvisi** (arancione):
  * archi divisi senza motivo: un arco dovrebbe terminare solo a un incrocio, a un nodo OD o dove cambiano i suoi
    attributi;
  * archi il cui flusso l'assegnazione dinamica non può raggiungere (vedere le
    [buone pratiche di modellizzazione](#buone-pratiche-di-modellizzazione)).

La vista *Archi da controllare* mostra allora gli archi con errori in rosso e quelli con avvisi in arancione.

**Mostra attributi della rete** rappresenta la rete secondo un attributo (larghezza, velocità, tipo, flusso...), con
etichette quando si fa zoom, o nel suo *Stile grezzo*:

* pedoni: un punto a ciascuna estremità degli archi a doppio senso, una freccia alla fine degli archi a senso unico
  (`one_way` compilato), i connettori tratteggiati in grigio;
* auto: una mezza freccia sul lato destro di ogni arco.

![Attributi della rete sulla mappa](images/it/03_network_map.png)

**Aggiungi archi**:

* *Modifica* (matita) avvia la modifica, con aggancio sulle estremità degli archi e sui nodi OD;
* *Aggiungi* (+) digitalizza un arco: clic sinistro per ogni vertice, clic destro per terminare, Esc per annullare,
  Backspace per rimuovere l'ultimo vertice. L'arco riceve i valori della tabella;
* *Salva* (disco, rosso finché ci sono modifiche in sospeso) salva e termina la modifica.

**Imposta le proprietà degli archi selezionati** scrive i valori della tabella negli archi selezionati sulla mappa
(celle vuote: invariati). Scegliere un tipo compila i suoi valori predefiniti.

**Imposta i valori predefiniti per i valori mancanti** contiene il valore predefinito di ogni campo per tipo di arco.
*Applica* compila ogni valore mancante. Il suo titolo dà il numero di archi con valori mancanti.

**Senso opposto** (auto) crea l'arco inverso di ogni arco selezionato, con gli stessi attributi.

## Gestione della domanda

La scheda **Domanda** ha tre sottoschede:

* la **matrice OD**, usata dalle assegnazioni statica e dinamica;
* i **Profili** e i **Profili OD**, che aggiungono la dimensione temporale dell'assegnazione dinamica.

### Matrice OD

Le persone (o i veicoli) da ogni origine (righe) verso ogni destinazione (colonne).

![Matrice OD](images/it/04_demand_od_matrix.png)

* Una **cella vuota** è una coppia OD senza domanda; **0** è una domanda nulla registrata. Ogni modifica è salvata
  subito.
* *Tabelle dai nodi OD* crea una matrice vuota con una riga e una colonna per nodo OD.
* *Importa file di matrice* legge un file csv, xls, xlsx o dbf, organizzato in **colonne** (origine, destinazione,
  volume) o come tabella **quadrata**.
* La prima riga e la prima colonna, in blu, sono i **totali**: modificarne uno scala la sua riga o la sua colonna.
* *Ctrl+C* / *Ctrl+V* copiano e incollano con un foglio di calcolo; *Canc* porta le celle a 0.
* *Ripristina la matrice precedente* annulla le ultime modifiche (10 per sessione).
* Clic destro su un id OD per fare zoom sul suo nodo, o per aggiungere o eliminare una riga o una colonna.
* Le matrici grandi sono mostrate per finestre di id OD: digitare id o intervalli (`12, 20-35`) in *Origini* e
  *Destinazioni*.
* *Mostra attributi dei nodi* rappresenta sulla mappa le emissioni e le attrazioni dei nodi OD.
* *Aggiungi nodi* digitalizza nuovi nodi OD.
* Riquadri arancioni elencano gli id OD che non sono nel layer dei nodi OD o non sono collegati alla rete.

### Profili

Solo assegnazione dinamica: come la domanda di una coppia OD si distribuisce nel tempo.

* I profili danno le **partenze**, o gli **arrivi** alla destinazione (ogni percorso parte allora prima del suo tempo
  di percorrenza).
* Impostare la durata e il passo temporale degli intervalli.
* *Aggiungi profilo* di un tipo: al più presto, uniforme, esponenziale o gaussiano.
* Le quote si digitano in % e devono sommare 100 % (verde).
* Il profilo 0 (al più presto: tutti all'inizio) non può essere modificato.

![Profili](images/it/06_demand_profiles.png)

### Profili OD

Solo assegnazione dinamica: il profilo seguito da ogni coppia OD, organizzato come la matrice OD. Le coppie senza
valore seguono il profilo 0.

![Profili OD](images/it/05_demand_od_profiles.png)

## Calcoli

La scheda **Calcolo** imposta i parametri dello scenario attuale e lo esegue.

![Scheda Calcolo](images/it/11_run.png)

**Parametri statici**

* **Algoritmo di scelta del percorso**:
  * *Percorso minimo*, per tempo di viaggio o per distanza;
  * *Multi-percorso*: la domanda è ripartita tra più percorsi (vedere
    [Multi-percorso](#multi-percorso---comportamento-statico));
  * *Equilibrio*: non ancora implementato.
* **Salva il file dei percorsi**: scrive i percorsi per la scheda Risultati. Oltre 10.000 percorsi il file non ha
  geometria (molto più leggero) e i percorsi non possono essere mostrati sulla mappa.
* **Usa i percorsi forzati**: mostrato quando esistono percorsi forzati (vedere
  [Selezione dei percorsi](#selezione-dei-percorsi)).

**Parametri dinamici**

* **Usa lo Stop & Go**: mostrato quando è definito uno stop and go (vedere
  [Gestione dello stop and go](#gestione-dello-stop-and-go)).
* Il pulsante con l'ingranaggio apre le **impostazioni avanzate della simulazione**:
  * il **passo temporale della simulazione** e il **tempo massimo di simulazione**, automatici per impostazione
    predefinita (vedere le [buone pratiche di modellizzazione](#buone-pratiche-di-modellizzazione));
  * le densità dei **livelli di servizio** da A a F;
  * *Bloccata dopo (passi)*: la simulazione si ferma quando nessuno si è mosso per questo numero di passi;
  * *Velocità e flussi in funzione della densità*: le
    [curve flusso / densità](#relazioni-flusso-densità---comportamento-dinamico);
  * *Leviga i profili di domanda* e *Profili dati come arrivi*;
  * la *lunghezza del veicolo* (auto).

**Esecuzione**

* *Calcola statico* calcola i percorsi e l'assegnazione statica.
* *Calcola dinamico* aggiunge l'assegnazione dinamica. Per ora è limitata a 1.000 coppie OD con domanda.
* Spuntare *Eseguire più scenari?* per eseguire gli scenari spuntati nell'elenco, ciascuno con i propri parametri.

I calcoli girano in background; *Annulla* si ferma dopo lo scenario in corso. I risultati sostituiscono quelli del
calcolo precedente.

## Risultati

La scheda **Risultati** mostra i risultati dello scenario selezionato. Ogni risultato:

* carica il suo layer nel gruppo `QDynaFlow > results`;
* gli applica uno stile e lo mostra da solo tra i layer dei risultati;
* etichetta i suoi valori quando si fa zoom.

### Risultati statici

* *Assegnazione statica*: persone per arco.
* *Statica per senso*: una linea su ciascun lato dell'arco.
* *Tempo di sgombero statico*: tempo per sgomberare le persone assegnate a un arco alla sua capacità.

![Risultati statici](images/it/12_results_static.png)

![Assegnazione statica sulla mappa](images/it/12_results_static_map.png)

**Percorsi**: i percorsi di una coppia OD, etichettati con le loro persone. Cercare l'origine e la destinazione, o
scorrere le coppie con precedente / successiva. La mappa si sposta solo se i percorsi non sono tutti visibili.

![Percorsi di una coppia OD](images/it/13_results_routes_map.png)

### Risultati dinamici

Scheda **Aggregato**, per cella:

* *Densità max* e *Densità all'ora di punta*, nei colori dei livelli di servizio;
* *Coda max*;
* *Flusso max* (*Capacità max* per le auto);
* *Tempo di sgombero*.

![Densità massima](images/it/14_results_dynamic_map.png)

Scheda **Animato**:

* **Video**: la densità di ogni cella lungo la simulazione, con riproduci, precedente / successivo e un cursore del
  tempo.
  * Il pulsante con l'ingranaggio imposta la velocità del video, l'ora di inizio dell'orologio mostrato sulla mappa e i
    **punti** opzionali che si muovono lungo gli archi (veloci in flusso libero, quasi fermi in una coda; spuntati per
    un nuovo scenario).
  * Gli archi stop and go chiusi mostrano un segnale di stop.
* **Serie temporali**: la densità, la coda, la popolazione, il flusso e la velocità delle celle selezionate sulla mappa,
  nel tempo.

![Risultati animati](images/it/15_results_animated.png)

![Un fotogramma del video](images/it/15_results_animated_map.png)

### Avvisi

Un avviso compare quando:

* gli input sono cambiati dopo il calcolo (i risultati potrebbero non essere aggiornati);
* alcune coppie OD non avevano un percorso;
* la rete si è bloccata;
* l'ultimo calcolo non è riuscito.

Ogni riquadro ha un pulsante di guida (?) che descrive i suoi risultati.

# Moduli avanzati

Il menu *Moduli avanzati* mostra o nasconde quattro schede per gli utenti esperti. Sono nascoste per impostazione
predefinita; la scelta viene mantenuta.

## Selezione dei percorsi

La scheda **Percorsi** mostra l'algoritmo di scelta del percorso dello scenario e due riquadri.

**Percorsi attuali**

* *Calcola percorsi* esegue la scelta del percorso ed elenca i percorsi: origine, destinazione, persone, quota,
  profilo, lunghezza, tempo di viaggio.
* Selezionare una coppia OD, o scorrerle con precedente / successiva, per disegnarne i percorsi sulla mappa.

**Percorsi forzati**: percorsi forzati attraverso **punti intermedi**, che sostituiscono i percorsi dell'algoritmo per
la loro coppia OD.

* Scegliere l'origine, la destinazione e i punti intermedi sulla mappa (clic destro su una cella, *Scegli sulla mappa*).
* Dare a ogni percorso una quota e un profilo.
* Un avviso mostra le coppie OD le cui quote non sommano 100 %: *Completa la quota sul percorso minimo* dà la quota
  mancante all'algoritmo.

![Scheda Percorsi](images/it/09_routes.png)

![Percorsi sulla mappa](images/it/09_routes_map.png)

## Multi-percorso - Comportamento statico

Con l'algoritmo *Multi-percorso* (scheda Calcolo), la domanda di ogni coppia OD è ripartita tra più percorsi, per
esempio 60 % / 30 % / 10 %:

1. la prima quota prende il percorso minimo;
2. gli archi che carica vengono rallentati;
3. la quota successiva prende il nuovo percorso minimo, e così via.

I percorsi identici vengono uniti.

La scheda **Comportamento statico** contiene le **curve velocità / densità** che rallentano gli archi carichi: la quota
della velocità libera mantenuta, per tipo di arco, in funzione della densità statica. La densità statica è il numero di
persone assegnate a un arco per m² (o di veicoli per km e per corsia), come se tutta la domanda fosse nella rete
contemporaneamente. Senza curve, tutte le quote prendono lo stesso percorso.

* *Predefinite* carica le curve del tipo di scenario (curve BPR per le auto).
* *Importa* ed *Esporta* leggono e scrivono file csv.

![Comportamento statico](images/it/07_static_behaviour.png)

## Relazioni flusso densità - Comportamento dinamico

La scheda **Comportamento dinamico** contiene le **curve flusso / densità** dell'assegnazione dinamica. Sono usate
quando *Velocità e flussi in funzione della densità* è spuntato nelle impostazioni avanzate della simulazione.

Per ogni tipo di arco, un fattore moltiplica la velocità e il flusso di una cella, in funzione di:

* la sua densità;
* per i pedoni, la quota di persone che camminano in senso opposto.

Le auto hanno una curva per tipo di strada: diagramma triangolare per impostazione predefinita, Greenshields in
alternativa (vedere il [modello](model.md), in inglese).

![Comportamento dinamico](images/it/08_dynamic_behaviour.png)

## Gestione dello stop and go

La scheda **Stop and go** chiude e apre archi per cicli, per modellizzare semafori o varchi che fanno passare le persone
a turno.

1. Selezionare archi sulla mappa, digitare un id e fare clic su *Imposta l'id sugli archi selezionati*: gli archi con lo
   stesso id si aprono e si chiudono insieme.
2. Aggiungere un **ciclo**: nome, inizio, durata e fine (vuoto: fino alla fine della simulazione).
3. Aggiungere un id a un ciclo. Nel diagramma delle fasi, la parte **verde** è il tempo di passaggio e la parte **rossa**
   il tempo di arresto: trascinare il rettangolo verde o i suoi bordi per impostarli.

Un avviso compare quando un id è in due cicli attivi contemporaneamente, o quando nessun arco ha un id del piano.

Spuntare *Usa lo Stop & Go* nella scheda Calcolo per applicare il piano.

![Stop and go](images/it/10_stop_and_go.png)

# Come funziona davvero

Le formule e i riferimenti sono nella pagina del [modello](model.md) (in inglese).

## Assegnazione statica

Ogni coppia OD prende il suo **percorso minimo**, in tempo di viaggio a velocità libera (lunghezza / velocità, pendenza
compresa) o in distanza.

* Con *Multi-percorso*, l'assegnazione è ripetuta per ogni quota; gli archi caricati dalle quote precedenti sono
  rallentati dalle curve velocità / densità.
* I percorsi forzati sostituiscono i percorsi della loro coppia OD.

Tutta la domanda è messa sui percorsi in una volta, senza tempo: l'assegnazione statica mostra **dove** passano le
persone, non quando.

Il **tempo di sgombero statico** di un arco è il tempo per far passare le persone assegnate alla sua capacità:
`persone / (flusso × larghezza)`. Ignora le code e le interazioni, quindi è un limite inferiore.

## Assegnazione dinamica

L'assegnazione dinamica è un **modello a trasmissione di celle** (*cell transmission model*). Ogni arco è diviso in
**celle** di lunghezza `velocità libera × passo temporale`: chi cammina a velocità libera attraversa una cella per passo
temporale. Una cella:

* contiene al massimo `densità max × larghezza × lunghezza` persone (connettori: illimitate);
* lascia uscire al massimo `flusso × larghezza × passo temporale` persone per passo.

A ogni passo temporale:

1. le persone entrano nella rete secondo il loro profilo;
2. ogni cella invia le sue persone alla cella successiva del loro percorso, nei limiti della sua capacità e dello spazio
   libero nella cella successiva;
3. si formano code dove una cella non riesce a inviare tutti.

Quando delle persone camminano in entrambi i sensi su un arco (più del 2 % nel senso minoritario), si applica il flusso
in due sensi. Le curve flusso / densità e i cicli stop and go moltiplicano queste capacità.

La simulazione si ferma quando tutti sono arrivati, o quando nessuno si è mosso per un certo numero di passi (la rete è
bloccata, per esempio da flussi opposti).

I risultati danno, per cella, la densità, la coda e il flusso massimi, il tempo di sgombero e il tempo trascorso in
ogni livello di servizio (Fruin per i pedoni, HCM per le auto).

## Buone pratiche di modellizzazione

**Lunghezza degli archi e passo temporale.** Un arco contiene un numero intero di celle, quindi il suo tempo di
attraversamento è arrotondato al passo temporale: fino a mezzo passo di errore per arco.

* Evitare di dividere gli archi senza motivo (il controllo della rete lo segnala).
* Mantenere il passo temporale automatico a meno di non averne bisogno di uno più fine: un passo più piccolo è più
  preciso, ma il tempo di calcolo e i file dei risultati crescono come 1 / passo².

**Passo temporale automatico.** Il passo tondo più grande (1 s, 2 s, 5 s, 10 s, 15 s, 30 s, 1 min...) che:

* divide gli intervalli dei profili;
* non è più lungo del tempo per attraversare gli archi corti (5° percentile);
* mantiene l'errore di arrotondamento medio sotto il 5 %.

Il log spiega il valore scelto.

**Tempo massimo di simulazione automatico.** (tempo di sgombero statico più lungo + tempo di viaggio più lungo + fine
dei profili) × 1,5. Se alla fine ci sono ancora persone nella rete, la simulazione viene rieseguita con il 50 % di tempo
in più (al massimo 4 volte).

**Capacità e accumulo.** Un arco fa passare il suo flusso solo se `densità max × velocità libera ≥ 2 × flusso` (auto:
`1 / lunghezza del veicolo` per corsia come densità massima).

* Altrimenti fa passare al massimo `densità max × velocità libera / 2`, e le sue densità si alternano da un passo
  temporale al successivo.
* Esempio: delle scale a 0,5 m/s con 3 pers./m² fanno passare al massimo 45 pers./m/min, qualunque sia il flusso
  inserito.
* Il controllo della rete segnala questi archi: aumentare la densità massima o ridurre il flusso.

**Flussi opposti.** Archi stretti a doppio senso con forti flussi in entrambi i sensi possono bloccarsi a vicenda. Il
calcolo si ferma allora ed elenca gli archi bloccati e le coppie OD interessate.

**I connettori** dovrebbero solo collegare i nodi OD alla rete. Un connettore è una sola cella senza limite di accumulo
(rappresenta l'esterno), e la sua lunghezza non è contata nelle lunghezze e nei tempi di viaggio dei percorsi.

**Domanda non assegnata.** Le coppie OD senza percorso e la domanda da un nodo verso sé stesso non vengono assegnate: i
risultati ne danno il numero.

# Impostazioni

## Impostazioni del plugin

*Impostazioni > Impostazioni del plugin...* vale per tutti i progetti:

* **Modalità**: colori *Come QGIS*, *Chiaro* o *Scuro* della finestra del plugin;
* **Lingua**: *Come QGIS*, *English*, *Français*, *Español*, *Italiano* o *Português (Brasil)*, applicata al riavvio del
  plugin;
* **Gruppo di layer**: il gruppo del pannello dei layer in cui il plugin carica i suoi layer (`QDynaFlow` per
  impostazione predefinita).

Sono salvate nella cartella del profilo di QGIS, quindi vengono mantenute quando il plugin viene aggiornato.

![Impostazioni del plugin](images/it/20_plugin_settings.png)

## Impostazioni della simulazione

*Impostazioni > Impostazioni della simulazione...* imposta la **tolleranza dei nodi** dello scenario: le estremità degli
archi più vicine di questa distanza (5 mm per impostazione predefinita) sono lo stesso nodo.

I parametri dell'assegnazione dinamica sono nella scheda Calcolo (pulsante con l'ingranaggio).

![Impostazioni della simulazione](images/it/21_simulation_settings.png)

## Impostazioni della rete

*Impostazioni > Impostazioni della rete...* gestisce i **tipi di arco**, con una scheda per le auto e una per i pedoni.

* **+** aggiunge un tipo:
  * *Nuovo tipo vuoto*: i valori predefiniti del plugin, senza effetto della densità;
  * *Copia dal tipo*: i valori predefiniti e le curve di un tipo esistente.
* La colonna *Valori predefiniti* imposta i valori dati ai nuovi archi del tipo.
* L'ultima colonna elimina un tipo (non il connettore).
* *Applica* salva i tipi nelle impostazioni del plugin (per i nuovi progetti) e nel progetto, e aggiorna i suoi
  scenari.

![Impostazioni della rete](images/it/22_network_settings.png)

## Impostazioni delle matrici

*Impostazioni > Impostazioni delle matrici...* imposta il formato di file della matrice OD e dei profili OD:

* csv sotto un numero di coppie OD (1.000 per impostazione predefinita);
* Parquet sopra.

Uno scenario viene convertito alla sua successiva apertura.

![Impostazioni delle matrici](images/it/23_matrix_settings.png)

## Impostazioni della simbologia

*Impostazioni > Impostazioni della simbologia...* imposta:

* la scala sotto la quale gli archi e i risultati sono etichettati (1:10.000 per impostazione predefinita);
* se mostrare un layer toglie la spunta agli altri layer QDynaFlow dello stesso tipo di geometria.

![Impostazioni della simbologia](images/it/24_symbology_settings.png)

[^sr]: **SR** (sistema di riferimento delle coordinate): il sistema che collega le coordinate di un layer a posizioni
    sulla Terra. Combina un modello della Terra (il datum) e, per un SR proiettato, una proiezione su un piano (vedere
    [Sistema di coordinate terrestri](https://it.wikipedia.org/wiki/Sistema_di_coordinate_terrestri) su Wikipedia).
    QDynaFlow misura la lunghezza degli archi nelle unità del SR del progetto, quindi scegliere un SR *proiettato* in
    metri, come il SR ufficiale del proprio paese. Per esempio, EPSG:7791 (RDN2008 / UTM zona 32N) in Italia,
    EPSG:2154 (RGF93 / Lambert-93) in Francia ed EPSG:27700 (OSGB36 / British National Grid) nel Regno Unito. Evitare
    i SR geografici in gradi, come EPSG:4326 (WGS 84).

<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1">
<context>
    <name>QDynaFlow</name>
    <message>
        <location filename="../edit_tools.py" line="216"/>
        <source>{count} added</source>
        <translation>{count} aggiunti</translation>
    </message>
    <message>
        <location filename="../edit_tools.py" line="216"/>
        <source>{count} deleted</source>
        <translation>{count} eliminati</translation>
    </message>
    <message>
        <location filename="../edit_tools.py" line="216"/>
        <source>{count} modified</source>
        <translation>{count} modificati</translation>
    </message>
    <message>
        <location filename="../edit_tools.py" line="218"/>
        <source>no change</source>
        <translation>nessuna modifica</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="305"/>
        <source>{layer} not saved: {errors}</source>
        <translation>{layer} non salvato: {errors}</translation>
    </message>
    <message>
        <location filename="../engine/cells.py" line="62"/>
        <source>A path goes twice through the same cell (U-turn or loop).</source>
        <translation>Un percorso passa due volte per la stessa cella (inversione a U o anello).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="34"/>
        <source>The layer is in {layer_crs}, the project CRS is {crs}.</source>
        <translation>Il layer è in {layer_crs}, il SR del progetto è {crs}.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="96"/>
        <source>no CRS</source>
        <translation>nessun SR</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="48"/>
        <source>The layer has no section.</source>
        <translation>Il layer non ha nessuna tratta.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="57"/>
        <source>{count} features are not lines (fid: {ids}).</source>
        <translation>{count} elementi non sono linee (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="62"/>
        <source>{count} sections have several parts (fid: {ids}).</source>
        <translation>{count} tratte hanno più parti (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="301"/>
        <source>Required field {field} not found.</source>
        <translation>Campo obbligatorio {field} non trovato.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="73"/>
        <source>{field}: {count} sections without a type (integer, {connector} = connector) (fid: {ids}).</source>
        <translation>{field}: {count} tratte senza tipo (intero, {connector} = connettore) (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="80"/>
        <source>{field}: {count} sections without a positive value (fid: {ids}).</source>
        <translation>{field}: {count} tratte senza valore positivo (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="87"/>
        <source>Every section has a status ({field} not empty): they are all ignored, the network is empty. Empty the field of the sections to use them.</source>
        <translation>Tutte le tratte hanno uno stato ({field} non vuoto): sono tutte ignorate, la rete è vuota. Svuotare il campo delle tratte per usarle.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="91"/>
        <source>{count} sections have a status ({field} not empty, e.g. &quot;closed&quot;): they are ignored by the simulation, as if they were not in the network (fid: {ids}). Empty the field to use them.</source>
        <translation>{count} tratte hanno uno stato ({field} non vuoto, ad es. &quot;chiuso&quot;): sono ignorate dalla simulazione, come se non fossero nella rete (fid: {ids}). Svuotare il campo per usarle.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="97"/>
        <source>No connector section (type {type}): the OD nodes are not connected.</source>
        <translation>Nessuna tratta connettore (tipo {type}): i nodi OD non sono collegati.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="111"/>
        <source>The layer has no OD node.</source>
        <translation>Il layer non ha nessun nodo OD.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="115"/>
        <source>{count} features are not points.</source>
        <translation>{count} elementi non sono punti.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="118"/>
        <source>Field {field} (OD ids) not found.</source>
        <translation>Campo {field} (id OD) non trovato.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="123"/>
        <source>{count} OD nodes without OD id.</source>
        <translation>{count} nodi OD senza id OD.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="126"/>
        <source>{count} duplicated node IDs: {ids}.</source>
        <translation>{count} id di nodo duplicati: {ids}.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="133"/>
        <source>{count} OD nodes are closer than the node tolerance ({tolerance:g} m) (OD ids: {ids}).</source>
        <translation>{count} nodi OD sono più vicini della tolleranza dei nodi ({tolerance:g} m) (id OD: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="223"/>
        <source>Origins</source>
        <translation>Origini</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="223"/>
        <source>Destinations</source>
        <translation>Destinazioni</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="184"/>
        <source>{what} not in the OD-node layer ({count}): {ids}</source>
        <translation>{what} non presenti nel layer dei nodi OD ({count}): {ids}</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="191"/>
        <source>{what} not connected to a connector section of the network ({count}): {ids}</source>
        <translation>{what} non collegati a una tratta connettore della rete ({count}): {ids}</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="310"/>
        <source>{field}: {count} links without a value (fid: {ids}).</source>
        <translation>{field}: {count} archi senza valore (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="327"/>
        <source>{count} links connected to an OD node are not connectors (type {type}) (fid: {ids}).</source>
        <translation>{count} archi collegati a un nodo OD non sono connettori (tipo {type}) (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="337"/>
        <source>{count} links have a flow rate the dynamic assignment cannot reach: their max density x free speed is less than twice their flow rate (cars: 1 / vehicle length x free speed). The model passes at most max density x free speed / 2 on them, and their densities alternate from a time step to the next (fid: {ids}).</source>
        <translation>{count} archi hanno un flusso che l'assegnazione dinamica non può raggiungere: la loro densità massima x velocità libera è inferiore al doppio del flusso (auto: 1 / lunghezza del veicolo x velocità libera). Il modello vi fa passare al massimo densità massima x velocità libera / 2, e le loro densità si alternano da un passo temporale al successivo (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="376"/>
        <source>{count} links are split for no reason: they meet at a vertex that is not a crossroad and their attributes do not change, so they could be one longer link (shorter links make a larger rounding error when they are split into cells) (fid: {ids}).</source>
        <translation>{count} archi sono divisi senza motivo: si incontrano in un vertice che non è un incrocio e i loro attributi non cambiano, quindi potrebbero essere un unico arco più lungo (archi più corti producono un errore di arrotondamento maggiore quando sono divisi in celle) (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="100"/>
        <source>Id</source>
        <translation>Id</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="101"/>
        <source>Identifier of the section</source>
        <translation>Identificativo della tratta</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>Name</source>
        <translation>Nome</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="104"/>
        <source>Name of the section (used by the stop and go rules)</source>
        <translation>Nome della tratta (usato dalle regole stop and go)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="106"/>
        <source>Status</source>
        <translation>Stato</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="107"/>
        <source>Status: the section is ignored when it is set</source>
        <translation>Stato: la tratta è ignorata quando è impostato</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="109"/>
        <source>Type</source>
        <translation>Tipo</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="110"/>
        <source>Type of link (0: connector between an OD node and the network)</source>
        <translation>Tipo di arco (0: connettore tra un nodo OD e la rete)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="112"/>
        <source>Width</source>
        <translation>Larghezza</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="113"/>
        <source>Width of the section</source>
        <translation>Larghezza della tratta</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="115"/>
        <source>Lanes</source>
        <translation>Corsie</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="116"/>
        <source>Number of lanes</source>
        <translation>Numero di corsie</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="163"/>
        <source>Max density</source>
        <translation>Densità max</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="119"/>
        <source>Maximum density</source>
        <translation>Densità massima</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="121"/>
        <source>Flow rate 1 way</source>
        <translation>Flusso 1 senso</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="122"/>
        <source>Maximum flow rate, flows in one direction</source>
        <translation>Flusso massimo, flussi in un solo senso</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="124"/>
        <source>Flow rate 2 ways</source>
        <translation>Flusso 2 sensi</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="125"/>
        <source>Maximum flow rate, flows in both directions</source>
        <translation>Flusso massimo, flussi in entrambi i sensi</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="63"/>
        <source>Throughput</source>
        <translation>Capacità</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="128"/>
        <source>Maximum throughput per lane</source>
        <translation>Capacità massima per corsia</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="130"/>
        <source>Free speed</source>
        <translation>Velocità libera</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="131"/>
        <source>Free speed (without congestion)</source>
        <translation>Velocità libera (senza congestione)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="133"/>
        <source>Area</source>
        <translation>Superficie</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="134"/>
        <source>Area of the section (default: length x width)</source>
        <translation>Superficie della tratta (predefinita: lunghezza x larghezza)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="136"/>
        <source>Initial population</source>
        <translation>Popolazione iniziale</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="137"/>
        <source>People or vehicles in the section at time 0</source>
        <translation>Persone o veicoli nella tratta al tempo 0</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="139"/>
        <source>One way</source>
        <translation>Senso unico</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="140"/>
        <source>One way: drawing direction only when it is set</source>
        <translation>Senso unico: solo nel senso di digitalizzazione quando è impostato</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="142"/>
        <source>Z start</source>
        <translation>Z inizio</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="143"/>
        <source>Altitude of the start of the section</source>
        <translation>Quota dell'inizio della tratta</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="145"/>
        <source>Z end</source>
        <translation>Z fine</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="146"/>
        <source>Altitude of the end of the section</source>
        <translation>Quota della fine della tratta</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="148"/>
        <source>Static</source>
        <translation>Statica</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="149"/>
        <source>Static assignment, both directions</source>
        <translation>Assegnazione statica, entrambi i sensi</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="151"/>
        <source>Static 1</source>
        <translation>Statica 1</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="152"/>
        <source>Static assignment, drawing direction</source>
        <translation>Assegnazione statica, senso di digitalizzazione</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="154"/>
        <source>Static 2</source>
        <translation>Statica 2</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="155"/>
        <source>Static assignment, opposite direction</source>
        <translation>Assegnazione statica, senso opposto</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="609"/>
        <source>Static clearance time</source>
        <translation>Tempo di sgombero statico</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="158"/>
        <source>Time to clear the static assignment of the section at its flow rate capacity</source>
        <translation>Tempo per sgomberare l'assegnazione statica della tratta al suo flusso massimo</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="160"/>
        <source>OD id</source>
        <translation>Id OD</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="161"/>
        <source>Id of the OD node (ids of the OD matrix)</source>
        <translation>Id del nodo OD (id della matrice OD)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="229"/>
        <source>CSV files</source>
        <translation>File CSV</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="230"/>
        <source>Excel 97-2003 files</source>
        <translation>File Excel 97-2003</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="231"/>
        <source>Excel files</source>
        <translation>File Excel</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="232"/>
        <source>dBase files</source>
        <translation>File dBase</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="246"/>
        <source>pedestrians</source>
        <translation>pedoni</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="246"/>
        <source>cars</source>
        <translation>auto</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="259"/>
        <source>Shortest path</source>
        <translation>Percorso minimo</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="260"/>
        <source>Multi-paths</source>
        <translation>Multi-percorso</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="261"/>
        <source>Equilibrium</source>
        <translation>Equilibrio</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="264"/>
        <source>by travel time</source>
        <translation>per tempo di viaggio</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="264"/>
        <source>by distance</source>
        <translation>per distanza</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="270"/>
        <source>ASAP</source>
        <translation>Al più presto</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="271"/>
        <source>Uniform</source>
        <translation>Uniforme</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="272"/>
        <source>Exponential</source>
        <translation>Esponenziale</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="273"/>
        <source>Gaussian</source>
        <translation>Gaussiano</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="278"/>
        <source>Hours</source>
        <translation>Ore</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="278"/>
        <source>Minutes</source>
        <translation>Minuti</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="279"/>
        <source>Seconds</source>
        <translation>Secondi</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>ppl</source>
        <translation>pers.</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>veh</source>
        <translation>veic.</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>lane</source>
        <translation>corsia</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>ppl/sqm</source>
        <translation>pers./m2</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>ppl/m/min</source>
        <translation>pers./m/min</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>veh/km/lane</source>
        <translation>veic./km/corsia</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>veh/h/lane</source>
        <translation>veic./h/corsia</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="401"/>
        <source>Connector</source>
        <translation>Connettore</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="394"/>
        <source>Flat ground</source>
        <translation>Piano</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="395"/>
        <source>Ramp</source>
        <translation>Rampa</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="396"/>
        <source>Stairs</source>
        <translation>Scale</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="397"/>
        <source>Escalator</source>
        <translation>Scala mobile</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="398"/>
        <source>Lift</source>
        <translation>Ascensore</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="402"/>
        <source>Local road</source>
        <translation>Strada locale</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="403"/>
        <source>Urban road</source>
        <translation>Strada urbana</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="404"/>
        <source>Main road</source>
        <translation>Strada principale</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="405"/>
        <source>Highway</source>
        <translation>Autostrada</translation>
    </message>
    <message>
        <location filename="../engine/demand.py" line="177"/>
        <source>Field {field} not found in the OD-node layer.</source>
        <translation>Campo {field} non trovato nel layer dei nodi OD.</translation>
    </message>
    <message>
        <location filename="../engine/demand.py" line="220"/>
        <source>The profile interval ({interval:.0f} s) is shorter than the time step.</source>
        <translation>L'intervallo dei profili ({interval:.0f} s) è più corto del passo temporale.</translation>
    </message>
    <message>
        <location filename="../engine/errors.py" line="18"/>
        <source>No route for OD pair(s): {pairs}</source>
        <translation>Nessun percorso per le coppie OD: {pairs}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="41"/>
        <source>Excel files cannot be read: {error}</source>
        <translation>Impossibile leggere i file Excel: {error}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="64"/>
        <source>Unknown matrix file format: {extension} (formats: {formats}).</source>
        <translation>Formato di file della matrice sconosciuto: {extension} (formati: {formats}).</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="67"/>
        <source>File not found: {path}</source>
        <translation>File non trovato: {path}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="103"/>
        <source>Column {number}</source>
        <translation>Colonna {number}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="136"/>
        <source>The matrix file is empty.</source>
        <translation>Il file della matrice è vuoto.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="144"/>
        <source>Choose 3 different columns for the origins, destinations and volumes.</source>
        <translation>Scegliere 3 colonne diverse per le origini, le destinazioni e i volumi.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="146"/>
        <source>The matrix file has only {count} columns.</source>
        <translation>Il file della matrice ha solo {count} colonne.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="187"/>
        <source>{what}: {count} values are not OD ids (integers): {values}</source>
        <translation>{what}: {count} valori non sono id OD (interi): {values}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="197"/>
        <source>{count} volumes are not numbers: {values}</source>
        <translation>{count} volumi non sono numeri: {values}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="201"/>
        <source>{count} volumes are negative.</source>
        <translation>{count} volumi sono negativi.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="220"/>
        <source>The matrix file has no OD pair.</source>
        <translation>Il file della matrice non ha nessuna coppia OD.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="221"/>
        <source>Destinations (first row)</source>
        <translation>Destinazioni (prima riga)</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="222"/>
        <source>Origins (first column)</source>
        <translation>Origini (prima colonna)</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="226"/>
        <source>{what} given twice: {ids}</source>
        <translation>{what} indicati due volte: {ids}</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="92"/>
        <source>The layers have different CRSs: {layers}.</source>
        <translation>I layer hanno SR diversi: {layers}.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="96"/>
        <source>The layers are in {layers_crs}, the project CRS is {crs}.</source>
        <translation>I layer sono in {layers_crs}, il SR del progetto è {crs}.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="139"/>
        <source>Field {field} not found in the network layer.</source>
        <translation>Campo {field} non trovato nel layer della rete.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="142"/>
        <source>The network must contain single lines (a multi-part section was found).</source>
        <translation>La rete deve contenere linee semplici (è stata trovata una tratta multiparte).</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="157"/>
        <source>{field} must be an integer, {connector} or more, on every section (fid {section}).</source>
        <translation>{field} deve essere un intero, {connector} o più, su ogni tratta (fid {section}).</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="164"/>
        <source>{field} must be positive on every section (fid {section}).</source>
        <translation>{field} deve essere positivo su ogni tratta (fid {section}).</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="187"/>
        <source>{count} OD nodes are closer than the node tolerance ({tolerance:g} m), OD ids: {ids}.</source>
        <translation>{count} nodi OD sono più vicini della tolleranza dei nodi ({tolerance:g} m), id OD: {ids}.</translation>
    </message>
    <message>
        <location filename="../engine/profiles.py" line="58"/>
        <source>Unknown profile type: {kind} (types: {kinds}).</source>
        <translation>Tipo di profilo sconosciuto: {kind} (tipi: {kinds}).</translation>
    </message>
    <message>
        <location filename="../engine/profiles.py" line="76"/>
        <source>The duration and the time step of the profiles must be positive.</source>
        <translation>La durata e il passo temporale dei profili devono essere positivi.</translation>
    </message>
    <message>
        <location filename="../engine/profiles.py" line="78"/>
        <source>The time step of the profiles is longer than their duration.</source>
        <translation>Il passo temporale dei profili è più lungo della loro durata.</translation>
    </message>
    <message>
        <location filename="../engine/profiles.py" line="81"/>
        <source>{count} intervals: {most} at most (longer time step or shorter duration).</source>
        <translation>{count} intervalli: {most} al massimo (passo temporale più lungo o durata più corta).</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="116"/>
        <source>{folder} is not a QDynaFlow project ({file} not found).</source>
        <translation>{folder} non è un progetto QDynaFlow ({file} non trovato).</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="123"/>
        <source>Project {name}: CRS {crs}, from its layers.</source>
        <translation>Progetto {name}: SR {crs}, preso dai suoi layer.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="354"/>
        <source>Scenario {name}: {error}</source>
        <translation>Scenario {name}: {error}</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="165"/>
        <source>&quot;{name}&quot; is not a valid layer name.</source>
        <translation>&quot;{name}&quot; non è un nome di layer valido.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="167"/>
        <source>The layer {name} already exists in the project.</source>
        <translation>Il layer {name} esiste già nel progetto.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="307"/>
        <source>A scenario named &quot;{name}&quot; already exists.</source>
        <translation>Esiste già uno scenario chiamato &quot;{name}&quot;.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="310"/>
        <source>&quot;{name}&quot; is not a valid scenario name: it cannot be &quot;{reserved}&quot;, contain {characters} or end with a space or a dot.</source>
        <translation>&quot;{name}&quot; non è un nome di scenario valido: non può essere &quot;{reserved}&quot;, contenere {characters} o terminare con uno spazio o un punto.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="381"/>
        <source>read the input files</source>
        <translation>lettura dei file di input</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="400"/>
        <source>write the results</source>
        <translation>scrittura dei risultati</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="401"/>
        <source>empty the results folder</source>
        <translation>svuotamento della cartella dei risultati</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="403"/>
        <source>result tables</source>
        <translation>tabelle dei risultati</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="406"/>
        <source>write {kind}</source>
        <translation>scrittura {kind}</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="434"/>
        <source>This version of GDAL cannot write Parquet files ({error}): the results are written as GeoPackage files.</source>
        <translation>Questa versione di GDAL non può scrivere file Parquet ({error}): i risultati sono scritti come file GeoPackage.</translation>
    </message>
    <message>
        <location filename="../engine/route_algorithms.py" line="107"/>
        <source>The equilibrium route choice is not implemented yet: choose the shortest path or the multi-paths.</source>
        <translation>La scelta del percorso all'equilibrio non è ancora implementata: scegliere il percorso minimo o il multi-percorso.</translation>
    </message>
    <message>
        <location filename="../engine/route_algorithms.py" line="118"/>
        <source>Unknown route choice algorithm: {name} (algorithms: {names}).</source>
        <translation>Algoritmo di scelta del percorso sconosciuto: {name} (algoritmi: {names}).</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="100"/>
        <source>{count} OD ids with demand are not in the OD-node layer: {ids}.</source>
        <translation>{count} id OD con domanda non sono nel layer dei nodi OD: {ids}.</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="106"/>
        <source>paths search</source>
        <translation>ricerca dei percorsi</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="437"/>
        <source>{count} OD pairs without route, {people:,.0f} people not assigned: {pairs}</source>
        <translation>{count} coppie OD senza percorso, {people:,.0f} persone non assegnate: {pairs}</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="441"/>
        <source>{count} OD pairs with the same origin and destination, {people:,.0f} people not assigned: {pairs}</source>
        <translation>{count} coppie OD con la stessa origine e destinazione, {people:,.0f} persone non assegnate: {pairs}</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="129"/>
        <source>static volumes</source>
        <translation>volumi statici</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="286"/>
        <source>Paths {paths} go back on the same section (check the manual paths).</source>
        <translation>I percorsi {paths} ripassano sulla stessa tratta (controllare i percorsi manuali).</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="74"/>
        <source>Unknown scenario type &quot;{type}&quot; (types: {types}).</source>
        <translation>Tipo di scenario sconosciuto &quot;{type}&quot; (tipi: {types}).</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="209"/>
        <source>Scenario {name}: input files not read: {error}</source>
        <translation>Scenario {name}: file di input non letti: {error}</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="228"/>
        <source>Scenario {name}: the network and OD-node layers are not defined.</source>
        <translation>Scenario {name}: i layer della rete e dei nodi OD non sono definiti.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="247"/>
        <source>route choice</source>
        <translation>scelta del percorso</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="397"/>
        <source>Profile {profile} is not in the profile list.</source>
        <translation>Il profilo {profile} non è nell'elenco dei profili.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="400"/>
        <source>time settings</source>
        <translation>impostazioni temporali</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="404"/>
        <source>dynamic assignment</source>
        <translation>assegnazione dinamica</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="405"/>
        <source>cells</source>
        <translation>celle</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="409"/>
        <source>demand profiles</source>
        <translation>profili di domanda</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="415"/>
        <source>simulation</source>
        <translation>simulazione</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="423"/>
        <source>{name}: the network is not empty after {time:.0f} s (the congestion lasts longer than estimated): max simulation time raised to {longer:.0f} s.</source>
        <translation>{name}: la rete non è vuota dopo {time:.0f} s (la congestione dura più del previsto): tempo massimo di simulazione portato a {longer:.0f} s.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="428"/>
        <source>{name}: clearance time {time:.0f} s</source>
        <translation>{name}: tempo di sgombero {time:.0f} s</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="453"/>
        <source>The network is gridlocked at {time:.0f} s (the vehicles block each other and cannot move any more): the dynamic assignment stopped.</source>
        <translation>La rete è bloccata a {time:.0f} s (i veicoli si bloccano a vicenda e non possono più muoversi): l'assegnazione dinamica si è fermata.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="456"/>
        <source>The network is blocked by opposite flows at {time:.0f} s: the dynamic assignment stopped.</source>
        <translation>La rete è bloccata da flussi opposti a {time:.0f} s: l'assegnazione dinamica si è fermata.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="469"/>
        <source>Blocked sections (fid): {sections}.</source>
        <translation>Tratte bloccate (fid): {sections}.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="471"/>
        <source>{count:,.0f} veh</source>
        <translation>{count:,.0f} veic.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="471"/>
        <source>{count:,.0f} people</source>
        <translation>{count:,.0f} persone</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="473"/>
        <source>OD pairs of the vehicles stuck there: {pairs}.</source>
        <translation>Coppie OD dei veicoli bloccati lì: {pairs}.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="473"/>
        <source>OD pairs of the people stuck there: {pairs}.</source>
        <translation>Coppie OD delle persone bloccate lì: {pairs}.</translation>
    </message>
    <message>
        <location filename="../engine/simulation.py" line="122"/>
        <source>{people:.0f} people are still in the network at the end of the simulation: increase the simulation time.</source>
        <translation>{people:.0f} persone sono ancora nella rete alla fine della simulazione: aumentare il tempo di simulazione.</translation>
    </message>
    <message>
        <location filename="../engine/time_settings.py" line="156"/>
        <source>automatic max simulation time {time:.0f} s = (static clearance {clearance:.0f} s + longest travel {travel:.0f} s + last entry {entries:.0f} s) x {ratio:g}</source>
        <translation>tempo massimo di simulazione automatico {time:.0f} s = (sgombero statico {clearance:.0f} s + viaggio più lungo {travel:.0f} s + ultimo ingresso {entries:.0f} s) x {ratio:g}</translation>
    </message>
    <message>
        <location filename="../engine/time_settings.py" line="161"/>
        <source>automatic time step {step:g} s (shortest section {shortest:.1f} s, rounding error of the sections {error:.1%}, {cells:,.0f} cells x {steps:,.0f} steps){budget}</source>
        <translation>passo temporale automatico {step:g} s (tratta più corta {shortest:.1f} s, errore di arrotondamento delle tratte {error:.1%}, {cells:,.0f} celle x {steps:,.0f} passi){budget}</translation>
    </message>
    <message>
        <location filename="../engine/time_settings.py" line="161"/>
        <source>(larger than the accuracy needs: the cells x steps would be above {budget:,.0f})</source>
        <translation>(più grande di quanto richieda la precisione: le celle x passi supererebbero {budget:,.0f})</translation>
    </message>
    <message>
        <location filename="../engine/time_settings.py" line="161"/>
        <source>(above the budget of {budget:,.0f} cells x steps: the network is large for its short sections)</source>
        <translation>(oltre il budget di {budget:,.0f} celle x passi: la rete è grande per le sue tratte corte)</translation>
    </message>
    <message>
        <location filename="../help_dialog.py" line="71"/>
        <source>No help found for &quot;{topic}&quot; (docs/help/{topic}.md).</source>
        <translation>Nessuna guida trovata per &quot;{topic}&quot; (docs/help/{topic}.md).</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="129"/>
        <source>Help</source>
        <translation>Guida</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="64"/>
        <source>Checks: {errors} error(s), {warnings} warning(s)</source>
        <translation>Controlli: {errors} errore/i, {warnings} avviso/i</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="64"/>
        <source>Checks: no issue found</source>
        <translation>Controlli: nessun problema trovato</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="67"/>
        <source>Error: {message}</source>
        <translation>Errore: {message}</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="67"/>
        <source>Warning: {message}</source>
        <translation>Avviso: {message}</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="68"/>
        <source>Info: {message}</source>
        <translation>Info: {message}</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/curves_widgets.py" line="85"/>
        <source>No curve.</source>
        <translation>Nessuna curva.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/curves_widgets.py" line="107"/>
        <source>Density ({unit})</source>
        <translation>Densità ({unit})</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/curves_widgets.py" line="70"/>
        <source>Share of the free speed</source>
        <translation>Quota della velocità libera</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="304"/>
        <source>Factor on speed and flow</source>
        <translation>Fattore su velocità e flusso</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/curves_widgets.py" line="112"/>
        <source>Opposite flows</source>
        <translation>Flussi opposti</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="34"/>
        <source>Share of the free speed kept as a function of the static density (rows, {unit}), one column per section type. Types without curve keep their speed.</source>
        <translation>Quota della velocità libera mantenuta in funzione della densità statica (righe, {unit}), una colonna per tipo di tratta. I tipi senza curva mantengono la loro velocità.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="36"/>
        <source>Factor applied to the flow and the speed as a function of the density (rows, {unit}) and of the share of the people walking the other way (columns, %: 0 = one direction only, 50 = as many people each way). Used with &quot;Speeds and flow rates depending on the density&quot; (Run tab, dynamic settings).</source>
        <translation>Fattore applicato al flusso e alla velocità in funzione della densità (righe, {unit}) e della quota di persone che camminano in senso opposto (colonne, %: 0 = un solo senso, 50 = tante persone in ogni senso). Usato con &quot;Velocità e flussi in funzione della densità&quot; (scheda Calcolo, impostazioni dinamiche).</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="41"/>
        <source>Factor applied to the flow and the speed as a function of the density (rows, {unit}), one column per road type. The links are one way: no opposite flow. Used with &quot;Speeds and flow rates depending on the density&quot; (Run tab, dynamic settings).</source>
        <translation>Fattore applicato al flusso e alla velocità in funzione della densità (righe, {unit}), una colonna per tipo di strada. Gli archi sono a senso unico: nessun flusso opposto. Usato con &quot;Velocità e flussi in funzione della densità&quot; (scheda Calcolo, impostazioni dinamiche).</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.py" line="230"/>
        <source>Import a csv file</source>
        <translation>Importa un file csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="353"/>
        <source>{path} not read: {error}</source>
        <translation>{path} non letto: {error}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="58"/>
        <source>Static behaviour</source>
        <translation>Comportamento statico</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="320"/>
        <source>No default curves for this scenario type.</source>
        <translation>Nessuna curva predefinita per questo tipo di scenario.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="322"/>
        <source>Replace the curves with the default ones?</source>
        <translation>Sostituire le curve con quelle predefinite?</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="335"/>
        <source>{count} curves imported.</source>
        <translation>{count} curve importate.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="362"/>
        <source>No curve to export.</source>
        <translation>Nessuna curva da esportare.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.py" line="238"/>
        <source>Export as a csv file</source>
        <translation>Esporta come file csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="192"/>
        <source>Section types of the network without curve (their speed is not reduced): {types}.</source>
        <translation>Tipi di tratta della rete senza curva (la loro velocità non è ridotta): {types}.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="421"/>
        <source>density \ type</source>
        <translation>densità \ tipo</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="59"/>
        <source>Dynamic behaviour</source>
        <translation>Comportamento dinamico</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="269"/>
        <source>A curve needs two densities (rows) and two shares of opposite flow (columns): not applied.</source>
        <translation>Una curva richiede due densità (righe) e due quote di flusso opposto (colonne): non applicata.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="279"/>
        <source>A curve needs two densities (rows): not applied.</source>
        <translation>Una curva richiede due densità (righe): non applicata.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="287"/>
        <source>Curve not applied: {error}</source>
        <translation>Curva non applicata: {error}</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="296"/>
        <source>density \ opposite flows (%)</source>
        <translation>densità \ flussi opposti (%)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="312"/>
        <source>Section types of the network without curve (constant speed and flow rate): {types}.</source>
        <translation>Tipi di tratta della rete senza curva (velocità e flusso costanti): {types}.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="337"/>
        <source>Import csv files</source>
        <translation>Importa file csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="343"/>
        <source>Flow / density curve</source>
        <translation>Curva flusso / densità</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="343"/>
        <source>Section type (TYPE field):</source>
        <translation>Tipo di tratta (campo TYPE):</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="347"/>
        <source>{path}: section type not found (name the file flow_density_type_&lt;type&gt;.csv).</source>
        <translation>{path}: tipo di tratta non trovato (chiamare il file flow_density_type_&lt;type&gt;.csv).</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="358"/>
        <source>Curves of the section types {types} imported.</source>
        <translation>Curve dei tipi di tratta {types} importate.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="401"/>
        <source>No curve for this section type: use Default or Import.</source>
        <translation>Nessuna curva per questo tipo di tratta: usare Predefinite o Importa.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="386"/>
        <source>{count} cells copied.</source>
        <translation>{count} celle copiate.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="415"/>
        <source>{count} cells pasted.</source>
        <translation>{count} celle incollate.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="39"/>
        <source>Matrix files</source>
        <translation>File di matrice</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="74"/>
        <source>OD id {id} not found.</source>
        <translation>Id OD {id} non trovato.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="81"/>
        <source>&quot;{text}&quot; is not an OD id or a range of OD ids (e.g. 12, 20-35).</source>
        <translation>&quot;{text}&quot; non è un id OD o un intervallo di id OD (ad es. 12, 20-35).</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="86"/>
        <source>No OD id found in {text}.</source>
        <translation>Nessun id OD trovato in {text}.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="138"/>
        <source>OD matrix</source>
        <translation>Matrice OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="174"/>
        <source>Warnings on the OD nodes ({count})</source>
        <translation>Avvisi sui nodi OD ({count})</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="241"/>
        <source>Total</source>
        <translation>Totale</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="242"/>
        <source>Total attracted by each destination</source>
        <translation>Totale attratto da ogni destinazione</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="243"/>
        <source>Total emitted by each origin</source>
        <translation>Totale emesso da ogni origine</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="263"/>
        <source>Total of the matrix</source>
        <translation>Totale della matrice</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="278"/>
        <source>Total decreased</source>
        <translation>Totale diminuito</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="278"/>
        <source>Total increased</source>
        <translation>Totale aumentato</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="278"/>
        <source>Edit the total to scale the cells of the row or column</source>
        <translation>Modificare il totale per scalare le celle della riga o della colonna</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="289"/>
        <source>Total emitted: {total} {unit}</source>
        <translation>Totale emesso: {total} {unit}</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="132"/>
        <source>Large matrix ({origins} origins x {destinations} destinations): {rows} origins and {columns} destinations shown.</source>
        <translation>Matrice grande ({origins} origini x {destinations} destinazioni): mostrate {rows} origini e {columns} destinazioni.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="311"/>
        <source>&quot;{text}&quot; is not a positive number.</source>
        <translation>&quot;{text}&quot; non è un numero positivo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="343"/>
        <source>Zoom to centroid</source>
        <translation>Zoom sul centroide</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="346"/>
        <source>Add row</source>
        <translation>Aggiungi riga</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="348"/>
        <source>Add column</source>
        <translation>Aggiungi colonna</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="350"/>
        <source>Delete row {id}</source>
        <translation>Elimina riga {id}</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="350"/>
        <source>Delete column {id}</source>
        <translation>Elimina colonna {id}</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="365"/>
        <source>OD id of the new origin (row):</source>
        <translation>Id OD della nuova origine (riga):</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="365"/>
        <source>OD id of the new destination (column):</source>
        <translation>Id OD della nuova destinazione (colonna):</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="371"/>
        <source>OD id {id} is already in the matrix.</source>
        <translation>L'id OD {id} è già nella matrice.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="378"/>
        <source>Row {id} added.</source>
        <translation>Riga {id} aggiunta.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="378"/>
        <source>Column {id} added.</source>
        <translation>Colonna {id} aggiunta.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="383"/>
        <source>Delete the row of origin {id} (total {total})?</source>
        <translation>Eliminare la riga dell'origine {id} (totale {total})?</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="383"/>
        <source>Delete the column of destination {id} (total {total})?</source>
        <translation>Eliminare la colonna della destinazione {id} (totale {total})?</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="395"/>
        <source>Row {id} deleted.</source>
        <translation>Riga {id} eliminata.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="395"/>
        <source>Column {id} deleted.</source>
        <translation>Colonna {id} eliminata.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="420"/>
        <source>Restore the matrix saved before the last change ({count} previous versions kept, {most} at most, during the session)</source>
        <translation>Ripristina la matrice salvata prima dell'ultima modifica ({count} versioni precedenti conservate, {most} al massimo, durante la sessione)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="437"/>
        <source>Previous matrix restored ({origins} origins x {destinations} destinations).</source>
        <translation>Matrice precedente ripristinata ({origins} origini x {destinations} destinazioni).</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="451"/>
        <source>Import matrix file</source>
        <translation>Importa file di matrice</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="455"/>
        <source>Reading the file...</source>
        <translation>Lettura del file...</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="472"/>
        <source>Matrix not imported: {error}</source>
        <translation>Matrice non importata: {error}</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="463"/>
        <source>Replace the current matrix ({origins} origins x {destinations} destinations)?</source>
        <translation>Sostituire la matrice attuale ({origins} origini x {destinations} destinazioni)?</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="468"/>
        <source>Importing the matrix...</source>
        <translation>Importazione della matrice...</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="478"/>
        <source>{origins} origins x {destinations} destinations imported.</source>
        <translation>{origins} origini x {destinations} destinazioni importate.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="534"/>
        <source>Not pasted: &quot;{text}&quot; is not a positive number.</source>
        <translation>Non incollato: &quot;{text}&quot; non è un numero positivo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import_dialog.py" line="56"/>
        <source>{file}: {rows} rows x {columns} columns</source>
        <translation>{file}: {rows} righe x {columns} colonne</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import_dialog.py" line="83"/>
        <source>First rows of the file: origins (rows) to destinations (columns)</source>
        <translation>Prime righe del file: origini (righe) verso destinazioni (colonne)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import_dialog.py" line="89"/>
        <source>First rows of the file:</source>
        <translation>Prime righe del file:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import_dialog.py" line="112"/>
        <source>Choose 3 different fields.</source>
        <translation>Scegliere 3 campi diversi.</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="57"/>
        <source>Profile followed by each OD pair (origins in rows, destinations in columns).</source>
        <translation>Profilo seguito da ogni coppia OD (origini nelle righe, destinazioni nelle colonne).</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="70"/>
        <source>OD profiles</source>
        <translation>Profili OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="164"/>
        <source>Profile {id} is not defined (Profiles tab).</source>
        <translation>Il profilo {id} non è definito (scheda Profili).</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="183"/>
        <source>&quot;{text}&quot; is not a profile id (0, 1, 2...).</source>
        <translation>&quot;{text}&quot; non è un id di profilo (0, 1, 2...).</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="226"/>
        <source>Not pasted: &quot;{text}&quot; is not a profile id (0, 1, 2...).</source>
        <translation>Non incollato: &quot;{text}&quot; non è un id di profilo (0, 1, 2...).</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="259"/>
        <source>Apply profile to all destinations...</source>
        <translation>Applica profilo a tutte le destinazioni...</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="259"/>
        <source>Apply profile to all origins...</source>
        <translation>Applica profilo a tutte le origini...</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="267"/>
        <source>Profile for all the destinations of origin {id}:</source>
        <translation>Profilo per tutte le destinazioni dell'origine {id}:</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="268"/>
        <source>Profile for all the origins of destination {id}:</source>
        <translation>Profilo per tutte le origini della destinazione {id}:</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="269"/>
        <source>Apply profile</source>
        <translation>Applica profilo</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="279"/>
        <source>Profile {profile} applied to {count} OD pairs.</source>
        <translation>Profilo {profile} applicato a {count} coppie OD.</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="298"/>
        <source>Restore the OD profiles saved before the last change ({count} previous versions kept, {most} at most, during the session)</source>
        <translation>Ripristina i profili OD salvati prima dell'ultima modifica ({count} versioni precedenti conservate, {most} al massimo, durante la sessione)</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="310"/>
        <source>Previous OD profiles restored.</source>
        <translation>Profili OD precedenti ripristinati.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="63"/>
        <source>Profiles used in the OD profiles but not defined: {ids}</source>
        <translation>Profili usati nei profili OD ma non definiti: {ids}</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="66"/>
        <source>Profiles defined but used by no OD pair: {ids}</source>
        <translation>Profili definiti ma non usati da nessuna coppia OD: {ids}</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="120"/>
        <source>Profiles</source>
        <translation>Profili</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="138"/>
        <source>No scenario selected.</source>
        <translation>Nessuno scenario selezionato.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="149"/>
        <source>Profile 0 is the ASAP profile: one was inserted, the other profiles moved to 1, 2... (OD profiles updated).</source>
        <translation>Il profilo 0 è il profilo al più presto: ne è stato inserito uno, gli altri profili sono passati a 1, 2... (profili OD aggiornati).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="268"/>
        <source>Arrivals over</source>
        <translation>Arrivi su</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="268"/>
        <source>Departures over</source>
        <translation>Partenze su</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="212"/>
        <source>Sum</source>
        <translation>Somma</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="204"/>
        <source>Sum of the profile: 100 % expected</source>
        <translation>Somma del profilo: atteso 100 %</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="205"/>
        <source>Profile 0: ASAP (the whole demand at the start), not editable</source>
        <translation>Profilo 0: al più presto (tutta la domanda all'inizio), non modificabile</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="218"/>
        <source>Profile / {unit} (start of each interval). Values in % (20 = 20 %), 100 % per profile.</source>
        <translation>Profilo / {unit} (inizio di ogni intervallo). Valori in % (20 = 20 %), 100 % per profilo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="247"/>
        <source>Time ({unit})</source>
        <translation>Tempo ({unit})</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Profile</source>
        <translation>Profilo</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="254"/>
        <source>Add a profile to see it here (profile 0: ASAP).</source>
        <translation>Aggiungere un profilo per vederlo qui (profilo 0: al più presto).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="293"/>
        <source>The time step of the profiles is shorter than the time step of the simulation ({step:g} s).</source>
        <translation>Il passo temporale dei profili è più corto del passo temporale della simulazione ({step:g} s).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="293"/>
        <source>{count} intervals: profiles resampled.</source>
        <translation>{count} intervalli: profili ricampionati.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="309"/>
        <source>&quot;{text}&quot; is not a positive share or percentage.</source>
        <translation>&quot;{text}&quot; non è una quota o una percentuale positiva.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="331"/>
        <source>Profile {id} ({type}) added.</source>
        <translation>Profilo {id} ({type}) aggiunto.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="342"/>
        <source>Set to 100 %</source>
        <translation>Porta a 100 %</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="112"/>
        <source>Move up</source>
        <translation>Sposta su</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="113"/>
        <source>Move down</source>
        <translation>Sposta giù</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="348"/>
        <source>Delete profile</source>
        <translation>Elimina profilo</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="356"/>
        <source>Profile {id} is empty: nothing to scale.</source>
        <translation>Il profilo {id} è vuoto: niente da scalare.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="360"/>
        <source>Profile {id} set to 100 % (from {total}).</source>
        <translation>Profilo {id} portato a 100 % (da {total}).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="407"/>
        <source>Not pasted: &quot;{text}&quot; is not a positive percentage.</source>
        <translation>Non incollato: &quot;{text}&quot; non è una percentuale positiva.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="434"/>
        <source>Profile {old} is now profile {new} (OD profiles updated).</source>
        <translation>Il profilo {old} è ora il profilo {new} (profili OD aggiornati).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="442"/>
        <source>Delete profile {id}?</source>
        <translation>Eliminare il profilo {id}?</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="444"/>
        <source>{count} OD pairs follow it: they will follow profile 0 (ASAP).</source>
        <translation>{count} coppie OD lo seguono: seguiranno il profilo 0 (al più presto).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="446"/>
        <source>The next profiles move up by one (OD profiles updated).</source>
        <translation>I profili successivi salgono di una posizione (profili OD aggiornati).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="451"/>
        <source>Profile {id} deleted.</source>
        <translation>Profilo {id} eliminato.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="313"/>
        <source>The OD-node layer of the scenario is not found.</source>
        <translation>Il layer dei nodi OD dello scenario non è stato trovato.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="138"/>
        <source>Field {field} (OD ids) not found in {layer}.</source>
        <translation>Campo {field} (id OD) non trovato in {layer}.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="145"/>
        <source>The matrix has no volume: no OD node shown.</source>
        <translation>La matrice non ha volumi: nessun nodo OD mostrato.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="146"/>
        <source>No OD id of {layer} is in the matrix: no OD node shown.</source>
        <translation>Nessun id OD di {layer} è nella matrice: nessun nodo OD mostrato.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="148"/>
        <source>The OD nodes of the matrix have no volume: none shown.</source>
        <translation>I nodi OD della matrice non hanno volumi: nessuno mostrato.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="186"/>
        <source>The profiles of the forced routes follow the OD profiles.</source>
        <translation>I profili dei percorsi forzati seguono i profili OD.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="205"/>
        <source>The OD-node layer of the scenario is not defined or cannot be read (Scenario tab).</source>
        <translation>Il layer dei nodi OD dello scenario non è definito o non può essere letto (scheda Scenario).</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="216"/>
        <source>The OD-node layer has no OD node.</source>
        <translation>Il layer dei nodi OD non ha nessun nodo OD.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="223"/>
        <source>Matrix of {count} OD nodes created.</source>
        <translation>Matrice di {count} nodi OD creata.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="246"/>
        <source>Layer {layer} not read for the demand checks: {error}</source>
        <translation>Layer {layer} non letto per i controlli della domanda: {error}</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="259"/>
        <source>The OD-node layer of the scenario is not defined or cannot be read: origins and destinations not checked.</source>
        <translation>Il layer dei nodi OD dello scenario non è definito o non può essere letto: origini e destinazioni non controllate.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="279"/>
        <source>OD node {id} not found in {layer}.</source>
        <translation>Nodo OD {id} non trovato in {layer}.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="307"/>
        <source>{layer} cannot be edited.</source>
        <translation>{layer} non può essere modificato.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="322"/>
        <source>Give up the {count} change(s) not saved?</source>
        <translation>Abbandonare le {count} modifiche non salvate?</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="360"/>
        <source>Left click on the map to add a node.</source>
        <translation>Clic sinistro sulla mappa per aggiungere un nodo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="374"/>
        <source>The node could not be added.</source>
        <translation>Impossibile aggiungere il nodo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="383"/>
        <source>Node added ({count} not saved yet).</source>
        <translation>Nodo aggiunto ({count} non ancora salvati).</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="382"/>
        <source>No edition in progress.</source>
        <translation>Nessuna modifica in corso.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="402"/>
        <source>Saving the OD nodes...</source>
        <translation>Salvataggio dei nodi OD...</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="414"/>
        <source>{count} nodes added.</source>
        <translation>{count} nodi aggiunti.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="405"/>
        <source>Editing {layer}: {changes}</source>
        <translation>Modifica di {layer}: {changes}</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="444"/>
        <source>⚠ {count} OD node(s) not connected to a connector section of the network: {ids}</source>
        <translation>⚠ {count} nodo/i OD non collegati a una tratta connettore della rete: {ids}</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="681"/>
        <source>Edition of {layer} stopped: {count} change(s) not saved.</source>
        <translation>Modifica di {layer} interrotta: {count} modifiche non salvate.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="153"/>
        <source>Scenario {name}: layer {layer} not found.</source>
        <translation>Scenario {name}: layer {layer} non trovato.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="640"/>
        <source>The network layer of the scenario is not found.</source>
        <translation>Il layer della rete dello scenario non è stato trovato.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="226"/>
        <source>Load the network of the scenario (&quot;Zoom to current network&quot;) and select links on the map.</source>
        <translation>Caricare la rete dello scenario (&quot;Zoom sulla rete attuale&quot;) e selezionare archi sulla mappa.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="236"/>
        <source>The selection is on another layer ({layer}): select links of the network of the scenario ({network}).</source>
        <translation>La selezione è su un altro layer ({layer}): selezionare archi della rete dello scenario ({network}).</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="114"/>
        <source>No link selected in the network of the scenario ({network}).</source>
        <translation>Nessun arco selezionato nella rete dello scenario ({network}).</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="263"/>
        <source>No value to write: fill at least one cell.</source>
        <translation>Nessun valore da scrivere: compilare almeno una cella.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="267"/>
        <source>Update {count} selected links of {network} with these values?</source>
        <translation>Aggiornare {count} archi selezionati di {network} con questi valori?</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="273"/>
        <source>Writing the properties...</source>
        <translation>Scrittura delle proprietà...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="278"/>
        <source>{count} links updated.</source>
        <translation>{count} archi aggiornati.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="340"/>
        <source>Left click on the map for each vertex of the link, right click for the last one.</source>
        <translation>Clic sinistro sulla mappa per ogni vertice dell'arco, clic destro per l'ultimo.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="373"/>
        <source>The link could not be added.</source>
        <translation>Impossibile aggiungere l'arco.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="377"/>
        <source>Link added ({count} not saved yet).</source>
        <translation>Arco aggiunto ({count} non ancora salvati).</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="385"/>
        <source>Saving the network...</source>
        <translation>Salvataggio della rete...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="392"/>
        <source>{count} links added.</source>
        <translation>{count} archi aggiunti.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="414"/>
        <source>Add a link in the opposite direction (same attributes, vertices reversed) for each of the {count} selected links of {network}?</source>
        <translation>Aggiungere un arco nel senso opposto (stessi attributi, vertici invertiti) per ciascuno dei {count} archi selezionati di {network}?</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="419"/>
        <source>Adding the opposite links...</source>
        <translation>Aggiunta degli archi opposti...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="424"/>
        <source>{count} opposite links added.</source>
        <translation>{count} archi opposti aggiunti.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="426"/>
        <source>{count} selected links already had their opposite.</source>
        <translation>{count} archi selezionati avevano già il loro opposto.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="441"/>
        <source>Link type {code}</source>
        <translation>Tipo di arco {code}</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="491"/>
        <source>Set default for missing values</source>
        <translation>Imposta i valori predefiniti per i valori mancanti</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="496"/>
        <source>Set default for missing values ({count} links with missing values on mandatory fields)</source>
        <translation>Imposta i valori predefiniti per i valori mancanti ({count} archi con valori mancanti nei campi obbligatori)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="498"/>
        <source>Mandatory fields: {fields} (links ignored by their status left out)</source>
        <translation>Campi obbligatori: {fields} (esclusi gli archi ignorati per il loro stato)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="501"/>
        <source>Setting the missing values...</source>
        <translation>Impostazione dei valori mancanti...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="505"/>
        <source>Load the network of the scenario (&quot;Zoom to current network&quot;).</source>
        <translation>Caricare la rete dello scenario (&quot;Zoom sulla rete attuale&quot;).</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="515"/>
        <source>{count} missing values set.</source>
        <translation>{count} valori mancanti impostati.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="517"/>
        <source>{count} links without a known type: not changed.</source>
        <translation>{count} archi senza un tipo noto: non modificati.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="534"/>
        <source>Raw style</source>
        <translation>Stile grezzo</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="535"/>
        <source>Base style of the network</source>
        <translation>Stile di base della rete</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="537"/>
        <source>Links to check</source>
        <translation>Archi da controllare</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="538"/>
        <source>Links with errors in red, with warnings in orange (last network check)</source>
        <translation>Archi con errori in rosso, con avvisi in arancione (ultimo controllo della rete)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="561"/>
        <source>Errors</source>
        <translation>Errori</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="561"/>
        <source>Warnings</source>
        <translation>Avvisi</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="561"/>
        <source>Other links</source>
        <translation>Altri archi</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="573"/>
        <source>No value of {field} in the network.</source>
        <translation>Nessun valore di {field} nella rete.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="643"/>
        <source>The changes not saved are not checked: save the links first.</source>
        <translation>Le modifiche non salvate non sono controllate: salvare prima gli archi.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="645"/>
        <source>Checking the network...</source>
        <translation>Controllo della rete...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="648"/>
        <source>The network could not be checked: {error}</source>
        <translation>Impossibile controllare la rete: {error}</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="659"/>
        <source>Network checked: {errors} error(s), {warnings} warning(s).</source>
        <translation>Rete controllata: {errors} errore/i, {warnings} avviso/i.</translation>
    </message>
    <message>
        <location filename="../modules/project/tab.py" line="63"/>
        <source>Folder of the new project (empty folder)</source>
        <translation>Cartella del nuovo progetto (cartella vuota)</translation>
    </message>
    <message>
        <location filename="../modules/project/tab.py" line="70"/>
        <source>Select the CRS and the folder of the project.</source>
        <translation>Selezionare il SR e la cartella del progetto.</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="152"/>
        <source>No project open: create or open one (Project tab).</source>
        <translation>Nessun progetto aperto: crearne o aprirne uno (scheda Progetto).</translation>
    </message>
    <message>
        <location filename="../modules/project/tab.py" line="109"/>
        <source>{count} scenario(s). Select a scenario in the list to edit it.</source>
        <translation>{count} scenario/i. Selezionare uno scenario nell'elenco per modificarlo.</translation>
    </message>
    <message>
        <location filename="../modules/results/results_widgets.py" line="168"/>
        <source>Select cells on the map.</source>
        <translation>Selezionare celle sulla mappa.</translation>
    </message>
    <message>
        <location filename="../modules/results/results_widgets.py" line="202"/>
        <source>Time</source>
        <translation>Tempo</translation>
    </message>
    <message>
        <location filename="../modules/results/results_widgets.py" line="215"/>
        <source>{count} cells selected: the first {shown} plotted</source>
        <translation>{count} celle selezionate: rappresentate le prime {shown}</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Density</source>
        <translation>Densità</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Queue</source>
        <translation>Coda</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Population</source>
        <translation>Popolazione</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Population, direction 1</source>
        <translation>Popolazione, senso 1</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Population, direction 2</source>
        <translation>Popolazione, senso 2</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Flow rate</source>
        <translation>Flusso</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Flow rate, direction 1</source>
        <translation>Flusso, senso 1</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Flow rate, direction 2</source>
        <translation>Flusso, senso 2</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Speed</source>
        <translation>Velocità</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Speed, direction 1</source>
        <translation>Velocità, senso 1</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Speed, direction 2</source>
        <translation>Velocità, senso 2</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="63"/>
        <source>Throughput, direction 1</source>
        <translation>Capacità, senso 1</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="64"/>
        <source>Throughput, direction 2</source>
        <translation>Capacità, senso 2</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="127"/>
        <source>Static outputs</source>
        <translation>Risultati statici</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="127"/>
        <source>Help on the static outputs</source>
        <translation>Guida sui risultati statici</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="129"/>
        <source>Dynamic outputs</source>
        <translation>Risultati dinamici</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="129"/>
        <source>Help on the dynamic outputs</source>
        <translation>Guida sui risultati dinamici</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="205"/>
        <source>{name} - {kind}</source>
        <translation>{name} - {kind}</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="222"/>
        <source>static</source>
        <translation>statico</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="222"/>
        <source>OD pair routes</source>
        <translation>percorsi della coppia OD</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="222"/>
        <source>dynamic</source>
        <translation>dinamico</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="243"/>
        <source>No results to zoom to: run the scenario first.</source>
        <translation>Nessun risultato su cui fare zoom: eseguire prima lo scenario.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="261"/>
        <source>Dynamic results not read: {error}</source>
        <translation>Risultati dinamici non letti: {error}</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="286"/>
        <source>{name} - video</source>
        <translation>{name} - video</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="419"/>
        <source>No dynamic results to play: run the dynamic assignment first.</source>
        <translation>Nessun risultato dinamico da riprodurre: eseguire prima l'assegnazione dinamica.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="520"/>
        <source>no unit</source>
        <translation>nessuna unità</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="527"/>
        <source>Run the dynamic assignment to plot its outputs.</source>
        <translation>Eseguire l'assegnazione dinamica per rappresentarne i risultati.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="531"/>
        <source>Tick an output.</source>
        <translation>Spuntare un risultato.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="533"/>
        <source>Select cells on the map (show an output of the Aggregated tab or the video).</source>
        <translation>Selezionare celle sulla mappa (mostrare un risultato della scheda Aggregato o il video).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="551"/>
        <source>The result layer of the scenario is not found: run the scenario.</source>
        <translation>Il layer dei risultati dello scenario non è stato trovato: eseguire lo scenario.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="563"/>
        <source>Layer {layer} shown.</source>
        <translation>Layer {layer} mostrato.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="608"/>
        <source>Static assignment</source>
        <translation>Assegnazione statica</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="608"/>
        <source>Static per direction</source>
        <translation>Statica per senso</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="60"/>
        <source>Routes</source>
        <translation>Percorsi</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="167"/>
        <source>Max queue</source>
        <translation>Coda max</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="612"/>
        <source>Peak time density</source>
        <translation>Densità all'ora di punta</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="613"/>
        <source>Max throughput</source>
        <translation>Capacità max</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="166"/>
        <source>Max flow rate</source>
        <translation>Flusso max</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="178"/>
        <source>Clearance time</source>
        <translation>Tempo di sgombero</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="650"/>
        <source>Routes not read: {error}</source>
        <translation>Percorsi non letti: {error}</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="670"/>
        <source>No route from {origin} to {destination}.</source>
        <translation>Nessun percorso da {origin} a {destination}.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="675"/>
        <source>The routes layer of the scenario is not found: run the scenario.</source>
        <translation>Il layer dei percorsi dello scenario non è stato trovato: eseguire lo scenario.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="181"/>
        <source>OD pair {index} of {count}: {people:,.0f} {unit}, {paths} path(s)</source>
        <translation>Coppia OD {index} di {count}: {people:,.0f} {unit}, {paths} percorso/i</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="716"/>
        <source>The inputs changed after this run: the results may be out of date, run the scenario again.</source>
        <translation>Gli input sono cambiati dopo questo calcolo: i risultati potrebbero non essere aggiornati, eseguire di nuovo lo scenario.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="723"/>
        <source>The static layers were not written by the last run: run the scenario again.</source>
        <translation>I layer statici non sono stati scritti dall'ultimo calcolo: eseguire di nuovo lo scenario.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="736"/>
        <source>No static results: run the static or the dynamic assignment (Run tab).</source>
        <translation>Nessun risultato statico: eseguire l'assegnazione statica o dinamica (scheda Calcolo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="737"/>
        <source>No dynamic results: run the dynamic assignment (Run tab).</source>
        <translation>Nessun risultato dinamico: eseguire l'assegnazione dinamica (scheda Calcolo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="739"/>
        <source>No static layers: run the static or the dynamic assignment (Run tab).</source>
        <translation>Nessun layer statico: eseguire l'assegnazione statica o dinamica (scheda Calcolo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="742"/>
        <source>More than {count:,} routes: the routes file is a table without geometry, the routes cannot be shown on the map.</source>
        <translation>Più di {count:,} percorsi: il file dei percorsi è una tabella senza geometria, i percorsi non possono essere mostrati sulla mappa.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="742"/>
        <source>No routes: tick &quot;Save route file&quot; and run the static or the dynamic assignment (Run tab).</source>
        <translation>Nessun percorso: spuntare &quot;Salva il file dei percorsi&quot; ed eseguire l'assegnazione statica o dinamica (scheda Calcolo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="753"/>
        <source>Scenario {name}: no results, run it first (Run tab).</source>
        <translation>Scenario {name}: nessun risultato, eseguirlo prima (scheda Calcolo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="755"/>
        <source>Results of scenario {name}:</source>
        <translation>Risultati dello scenario {name}:</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>#</source>
        <translation>#</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Origin</source>
        <translation>Origine</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Destination</source>
        <translation>Destinazione</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Demand</source>
        <translation>Domanda</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Share (%)</source>
        <translation>Quota (%)</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Via points (lat, lng)</source>
        <translation>Punti intermedi (lat, lng)</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="334"/>
        <source>Full OD demand (ie 100%) from the OD matrix</source>
        <translation>Domanda OD completa (cioè 100 %) dalla matrice OD</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="159"/>
        <source>Paths forced through points: they replace the paths of the algorithm for their OD pair. Click a number to show the path on the map; right-click a cell to pick it on the map</source>
        <translation>Percorsi forzati attraverso punti: sostituiscono i percorsi dell'algoritmo per la loro coppia OD. Fare clic su un numero per mostrare il percorso sulla mappa; clic destro su una cella per sceglierla sulla mappa</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="200"/>
        <source>Click to show the path on the map</source>
        <translation>Fare clic per mostrare il percorso sulla mappa</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="227"/>
        <source>This OD pair is not in the OD matrix</source>
        <translation>Questa coppia OD non è nella matrice OD</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="258"/>
        <source>&quot;{text}&quot; is not a number.</source>
        <translation>&quot;{text}&quot; non è un numero.</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="333"/>
        <source>Update demand</source>
        <translation>Aggiorna la domanda</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="338"/>
        <source>Pick on map</source>
        <translation>Scegli sulla mappa</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="340"/>
        <source>Delete via points</source>
        <translation>Elimina i punti intermedi</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="341"/>
        <source>Re-order via points</source>
        <translation>Riordina i punti intermedi</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="404"/>
        <source>{name} - forced path</source>
        <translation>{name} - percorso forzato</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="404"/>
        <source>{name} - forced route</source>
        <translation>{name} - itinerario forzato</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="121"/>
        <source>Route choice algorithm: {algorithm} (parameters in the Run tab).</source>
        <translation>Algoritmo di scelta del percorso: {algorithm} (parametri nella scheda Calcolo).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="135"/>
        <source>Computing the routes...</source>
        <translation>Calcolo dei percorsi...</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="139"/>
        <source>Route choice failed: {error}</source>
        <translation>Scelta del percorso non riuscita: {error}</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="348"/>
        <source>Scenario {name}: the input files changed, read again.</source>
        <translation>Scenario {name}: i file di input sono cambiati, vengono riletti.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="150"/>
        <source>{people:,.0f} people are not assigned: {no_route} OD pairs without route, {same_od} with the same origin and destination (OD pairs listed in the log).</source>
        <translation>{people:,.0f} persone non sono assegnate: {no_route} coppie OD senza percorso, {same_od} con la stessa origine e destinazione (coppie OD elencate nel log).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="163"/>
        <source>{name} - routes</source>
        <translation>{name} - percorsi</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="169"/>
        <source>Compute the routes first (Compute routes).</source>
        <translation>Calcolare prima i percorsi (Calcola percorsi).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="211"/>
        <source>The demand of the OD pair {origin} -&gt; {destination} was not updated (not in the OD matrix, or negative).</source>
        <translation>La domanda della coppia OD {origin} -&gt; {destination} non è stata aggiornata (non è nella matrice OD, o è negativa).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="220"/>
        <source>Demand of the OD pair {origin} -&gt; {destination} set to {value:g} in the OD matrix.</source>
        <translation>Domanda della coppia OD {origin} -&gt; {destination} impostata a {value:g} nella matrice OD.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="238"/>
        <source>Invalid value: {error}</source>
        <translation>Valore non valido: {error}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="285"/>
        <source>Path {index} of {count}</source>
        <translation>Percorso {index} di {count}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="285"/>
        <source>{count} forced paths</source>
        <translation>{count} percorsi forzati</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="288"/>
        <source>No forced path: add one.</source>
        <translation>Nessun percorso forzato: aggiungerne uno.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="325"/>
        <source>Complete share on shortest path</source>
        <translation>Completa la quota sul percorso minimo</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="326"/>
        <source>The share missing to 100 % takes the route(s) returned by the route choice algorithm</source>
        <translation>La quota mancante al 100 % prende il/i percorso/i restituito/i dall'algoritmo di scelta del percorso</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="330"/>
        <source>OD {origin} -&gt; {destination}: the shares of the forced paths sum to {total:g} %, not 100 %.</source>
        <translation>OD {origin} -&gt; {destination}: le quote dei percorsi forzati sommano {total:g} %, non 100 %.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="333"/>
        <source>OD {origin} -&gt; {destination}: the shares of the forced paths sum to {total:g} %, more than 100 %.</source>
        <translation>OD {origin} -&gt; {destination}: le quote dei percorsi forzati sommano {total:g} %, più del 100 %.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="339"/>
        <source>Path {index} (OD {origin} -&gt; {destination}): no route with its via points.</source>
        <translation>Percorso {index} (OD {origin} -&gt; {destination}): nessun percorso con i suoi punti intermedi.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="348"/>
        <source>Path {index}: with its via points it goes back through section(s) {sections} (fid) (a U-turn): the simulation does not allow it, move or delete a via point.</source>
        <translation>Percorso {index}: con i suoi punti intermedi ripassa per la/le tratta/e {sections} (fid) (un'inversione a U): la simulazione non lo consente, spostare o eliminare un punto intermedio.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="371"/>
        <source>Looking for the forced routes...</source>
        <translation>Ricerca dei percorsi forzati...</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="376"/>
        <source>Forced routes not checked: {error}</source>
        <translation>Percorsi forzati non controllati: {error}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="443"/>
        <source>Origin {id}</source>
        <translation>Origine {id}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="443"/>
        <source>Destination {id}</source>
        <translation>Destinazione {id}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="496"/>
        <source>Click on the map to add via points to path {n} (right-click: done, Esc: stop).</source>
        <translation>Fare clic sulla mappa per aggiungere punti intermedi al percorso {n} (clic destro: fine, Esc: interrompi).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="499"/>
        <source>Click on the map near the OD node to use as the {kind} of path {n} (Esc: cancel).</source>
        <translation>Fare clic sulla mappa vicino al nodo OD da usare come {kind} del percorso {n} (Esc: annulla).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="499"/>
        <source>origin</source>
        <translation>origine</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="499"/>
        <source>destination</source>
        <translation>destinazione</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="510"/>
        <source>The scenario has no OD node.</source>
        <translation>Lo scenario non ha nessun nodo OD.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="548"/>
        <source>Click the via points of path {n} on the map in their new order (right-click: apply, Esc: cancel).</source>
        <translation>Fare clic sui punti intermedi del percorso {n} sulla mappa nel nuovo ordine (clic destro: applica, Esc: annulla).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="626"/>
        <source>{paths} paths, {people:,.0f} people</source>
        <translation>{paths} percorsi, {people:,.0f} persone</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="626"/>
        <source>(the first {count:,} are listed)</source>
        <translation>(sono elencati i primi {count:,})</translation>
    </message>
    <message>
        <location filename="../simulation_settings.py" line="37"/>
        <source>Scenario: {name}</source>
        <translation>Scenario: {name}</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="70"/>
        <source>Levels of service A to F ({unit}):</source>
        <translation>Livelli di servizio da A a F ({unit}):</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="74"/>
        <source>The scenario has no flow / density curves.</source>
        <translation>Lo scenario non ha curve flusso / densità.</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="102"/>
        <source>Advanced settings of the dynamic assignment</source>
        <translation>Impostazioni avanzate dell'assegnazione dinamica</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="114"/>
        <source>Computing from the routes...</source>
        <translation>Calcolo a partire dai percorsi...</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="124"/>
        <source>The default cannot be computed: {error}</source>
        <translation>Impossibile calcolare il valore predefinito: {error}</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="152"/>
        <source>Levels of service: the 6 upper densities of A to F, separated by commas.</source>
        <translation>Livelli di servizio: le 6 densità superiori da A a F, separate da virgole.</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="157"/>
        <source>The time step and the max simulation time are hours:minutes:seconds (H:mm:ss).</source>
        <translation>Il passo temporale e il tempo massimo di simulazione sono in ore:minuti:secondi (H:mm:ss).</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="69"/>
        <source>Not implemented yet</source>
        <translation>Non ancora implementato</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="90"/>
        <source>Write the routes of the OD pairs in the results (needed to show them in the Results tab). Above {count:,} routes the file is a table without geometry: much lighter, but the routes cannot be shown on the map. Unticked: no routes file</source>
        <translation>Scrivere i percorsi delle coppie OD nei risultati (necessario per mostrarli nella scheda Risultati). Oltre {count:,} percorsi il file è una tabella senza geometria: molto più leggero, ma i percorsi non possono essere mostrati sulla mappa. Non spuntato: nessun file dei percorsi</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="96"/>
        <source>Run</source>
        <translation>Calcolo</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="97"/>
        <source>Route choice</source>
        <translation>Scelta del percorso</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="99"/>
        <source>Split of the demand between the paths</source>
        <translation>Ripartizione della domanda tra i percorsi</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="101"/>
        <source>Simulation time step and max time</source>
        <translation>Passo temporale e tempo massimo della simulazione</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="157"/>
        <source>&quot;{text}&quot; is not a positive percentage.</source>
        <translation>&quot;{text}&quot; non è una percentuale positiva.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="168"/>
        <source>The shares are all 0: nothing to scale.</source>
        <translation>Le quote sono tutte 0: niente da scalare.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="174"/>
        <source>The shares of the demand on the paths set to 100 % (from {total} %).</source>
        <translation>Quote della domanda sui percorsi portate a 100 % (da {total} %).</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="182"/>
        <source>Scenario {name}: the shares of the demand on the paths must sum to 100 % (now {total} %).</source>
        <translation>Scenario {name}: le quote della domanda sui percorsi devono sommare 100 % (ora {total} %).</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="212"/>
        <source>Path {number}</source>
        <translation>Percorso {number}</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="218"/>
        <source>Sum of the shares: 100 % expected</source>
        <translation>Somma delle quote: atteso 100 %</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="262"/>
        <source>Network not valid: {error}</source>
        <translation>Rete non valida: {error}</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="281"/>
        <source>The dynamic assignment is not available for more than {limit} OD pairs yet: {scenarios}.</source>
        <translation>L'assegnazione dinamica non è ancora disponibile per più di {limit} coppie OD: {scenarios}.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="281"/>
        <source>{name} ({count} OD pairs)</source>
        <translation>{name} ({count} coppie OD)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="384"/>
        <source>Scenarios are running: wait for the end or cancel.</source>
        <translation>Ci sono scenari in esecuzione: attendere la fine o annullare.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="308"/>
        <source>Tick the scenarios to run in the scenario list.</source>
        <translation>Spuntare gli scenari da eseguire nell'elenco degli scenari.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="322"/>
        <source>Inputs and layers read: {seconds:.2f} s</source>
        <translation>Input e layer letti: {seconds:.2f} s</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="331"/>
        <source>Running {names}...</source>
        <translation>Esecuzione di {names}...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="342"/>
        <source>Reading the inputs...</source>
        <translation>Lettura degli input...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="351"/>
        <source>Scenario {name}: the layers changed, network built again.</source>
        <translation>Scenario {name}: i layer sono cambiati, rete ricostruita.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="351"/>
        <source>Scenario {name}: network built from the layers.</source>
        <translation>Scenario {name}: rete costruita dai layer.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="364"/>
        <source>Running {name} ({index}/{count})...</source>
        <translation>Esecuzione di {name} ({index}/{count})...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="371"/>
        <source>Stopping after the scenario running...</source>
        <translation>Arresto dopo lo scenario in corso...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="379"/>
        <source>No scenario is running.</source>
        <translation>Nessuno scenario in esecuzione.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="399"/>
        <source>{name}: failed ({error})</source>
        <translation>{name}: non riuscito ({error})</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="403"/>
        <source>The last run failed, the results are those of a previous run: {error}</source>
        <translation>L'ultimo calcolo non è riuscito, i risultati sono quelli di un calcolo precedente: {error}</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="409"/>
        <source>{name}: static assignment, max {people:,.0f} people on a section</source>
        <translation>{name}: assegnazione statica, max {people:,.0f} persone su una tratta</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="412"/>
        <source>{name}: execution times (total {total:.1f} s)</source>
        <translation>{name}: tempi di esecuzione (totale {total:.1f} s)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="420"/>
        <source>Cancelled.</source>
        <translation>Annullato.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="429"/>
        <source>Done, with warnings:</source>
        <translation>Terminato, con avvisi:</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="431"/>
        <source>All good, go to the Results tab.</source>
        <translation>Tutto a posto, andare alla scheda Risultati.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="440"/>
        <source>Writing the results of {name} ({index}/{count})...</source>
        <translation>Scrittura dei risultati di {name} ({index}/{count})...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="466"/>
        <source>automatic</source>
        <translation>automatico</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="467"/>
        <source>{name}: route choice {algorithm}, time step {step}, max simulation time {time}</source>
        <translation>{name}: scelta del percorso {algorithm}, passo temporale {step}, tempo massimo di simulazione {time}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="60"/>
        <source>Import the network layer (lines)</source>
        <translation>Importa il layer della rete (linee)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="60"/>
        <source>Import the OD-node layer (points)</source>
        <translation>Importa il layer dei nodi OD (punti)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="63"/>
        <source>Standard field</source>
        <translation>Campo standard</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="63"/>
        <source>Field of the file</source>
        <translation>Campo del file</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="63"/>
        <source>Default value</source>
        <translation>Valore predefinito</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="63"/>
        <source>Keep field</source>
        <translation>Mantieni il campo</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="80"/>
        <source>Value of the field when not given by a field of the file</source>
        <translation>Valore del campo quando non è dato da un campo del file</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="89"/>
        <source>Required field: always kept</source>
        <translation>Campo obbligatorio: sempre mantenuto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="89"/>
        <source>Untick to leave the field out of the imported layer</source>
        <translation>Togliere la spunta per escludere il campo dal layer importato</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="114"/>
        <source>GIS file to import</source>
        <translation>File GIS da importare</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="125"/>
        <source>File not read: {error}</source>
        <translation>File non letto: {error}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="260"/>
        <source>Layer not read: {error}</source>
        <translation>Layer non letto: {error}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="147"/>
        <source>This layer has no lines ({geometry}).</source>
        <translation>Questo layer non ha linee ({geometry}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="147"/>
        <source>This layer has no points ({geometry}).</source>
        <translation>Questo layer non ha punti ({geometry}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="148"/>
        <source>no geometry</source>
        <translation>nessuna geometria</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="151"/>
        <source>{count} features, no CRS: the project CRS ({crs}) is assumed.</source>
        <translation>{count} elementi, nessun SR: si assume il SR del progetto ({crs}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="154"/>
        <source>{count} features in {crs}: reprojected in the project CRS ({project}).</source>
        <translation>{count} elementi in {crs}: riproiettati nel SR del progetto ({project}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="158"/>
        <source>{count} features in the project CRS ({crs}).</source>
        <translation>{count} elementi nel SR del progetto ({crs}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="199"/>
        <source>Required fields without field of the file nor default value: {fields}.</source>
        <translation>Campi obbligatori senza campo del file né valore predefinito: {fields}.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="202"/>
        <source>Every required field has a field of the file or a default value.</source>
        <translation>Ogni campo obbligatorio ha un campo del file o un valore predefinito.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.py" line="84"/>
        <source>The project has no layer of this kind.</source>
        <translation>Il progetto non ha nessun layer di questo tipo.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.py" line="121"/>
        <source>File: {file}</source>
        <translation>File: {file}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.py" line="129"/>
        <source>The project has no layer of this kind: import or create one.</source>
        <translation>Il progetto non ha nessun layer di questo tipo: importarne o crearne uno.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.py" line="133"/>
        <source>Select the file to import (&quot;Browse...&quot;).</source>
        <translation>Selezionare il file da importare (&quot;Sfoglia...&quot;).</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="289"/>
        <source>Pedestrians</source>
        <translation>Pedoni</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="289"/>
        <source>Cars</source>
        <translation>Auto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="32"/>
        <source>Abstracts</source>
        <translation>Astratti</translation>
    </message>
    <message>
        <location filename="../ui_utils.py" line="126"/>
        <source>Cancel</source>
        <translation>Annulla</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="77"/>
        <source>Apply</source>
        <translation>Applica</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="89"/>
        <source>Drop duplicates</source>
        <translation>Elimina duplicati</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="120"/>
        <source>scenario</source>
        <translation>scenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="130"/>
        <source>The project has no scenario to copy.</source>
        <translation>Il progetto non ha nessuno scenario da copiare.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="132"/>
        <source>{name} - copy</source>
        <translation>{name} - copia</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="151"/>
        <source>A copy has the type of the scenario it is copied from.</source>
        <translation>Una copia ha il tipo dello scenario da cui è copiata.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="169"/>
        <source>Creating the scenario...</source>
        <translation>Creazione dello scenario...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="178"/>
        <source>The network and OD-node layers must have different names.</source>
        <translation>I layer della rete e dei nodi OD devono avere nomi diversi.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="221"/>
        <source>Updating the scenario...</source>
        <translation>Aggiornamento dello scenario...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="247"/>
        <source>No layer.</source>
        <translation>Nessun layer.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="250"/>
        <source>File {file} not found in the layers folder of the project.</source>
        <translation>File {file} non trovato nella cartella dei layer del progetto.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="280"/>
        <source>Drop {count} duplicated OD nodes from {file}? The first node of each ID is kept; the layer is modified for every scenario using it.</source>
        <translation>Eliminare {count} nodi OD duplicati da {file}? Viene mantenuto il primo nodo di ogni ID; il layer viene modificato per tutti gli scenari che lo usano.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="286"/>
        <source>Nodes {nodes} have duplicates in their ID but have different locations. If you press &quot;Yes&quot;, you will lose the duplicated nodes.
If you press &quot;No&quot;, please rename the IDs before going further.</source>
        <translation>I nodi {nodes} hanno duplicati nel loro ID ma posizioni diverse. Se si preme &quot;Sì&quot;, i nodi duplicati andranno persi.
Se si preme &quot;No&quot;, rinominare gli ID prima di proseguire.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="291"/>
        <source>Dropping the duplicates...</source>
        <translation>Eliminazione dei duplicati...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="296"/>
        <source>Duplicates not dropped: {error}</source>
        <translation>Duplicati non eliminati: {error}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="298"/>
        <source>{count} duplicated OD nodes dropped from {file}.</source>
        <translation>{count} nodi OD duplicati eliminati da {file}.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="317"/>
        <source>No project: create or open one (menu Project).</source>
        <translation>Nessun progetto: crearne o aprirne uno (menu Progetto).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="317"/>
        <source>No scenario: click + in the scenario list to create one.</source>
        <translation>Nessuno scenario: fare clic su + nell'elenco degli scenari per crearne uno.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/animation.py" line="91"/>
        <source>Stop</source>
        <translation>Stop</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/model.py" line="171"/>
        <source>The links of the stop and go id &quot;{id}&quot; are in several cycles running at the same time: {cycles}.</source>
        <translation>Gli archi dell'id stop and go &quot;{id}&quot; sono in più cicli attivi contemporaneamente: {cycles}.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/model.py" line="174"/>
        <source>No link of the network has the stop and go id &quot;{id}&quot;.</source>
        <translation>Nessun arco della rete ha l'id stop and go &quot;{id}&quot;.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="73"/>
        <source>Select a cycle.</source>
        <translation>Selezionare un ciclo.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="99"/>
        <source>go</source>
        <translation>go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="99"/>
        <source>stop</source>
        <translation>stop</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="153"/>
        <source>stop from {start:g} to {end:g} {unit}</source>
        <translation>stop da {start:g} a {end:g} {unit}</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="153"/>
        <source>go from {start:g} to {end:g} {unit}</source>
        <translation>go da {start:g} a {end:g} {unit}</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="170"/>
        <source>Pattern: stop / go / stop</source>
        <translation>Schema: stop / go / stop</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="170"/>
        <source>Pattern: go / stop / go</source>
        <translation>Schema: go / stop / go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="171"/>
        <source>Remove from the cycle</source>
        <translation>Rimuovi dal ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="255"/>
        <source>until the end</source>
        <translation>fino alla fine</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="61"/>
        <source>Stop and go</source>
        <translation>Stop and go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="105"/>
        <source>Type a stop and go id.</source>
        <translation>Digitare un id stop and go.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="109"/>
        <source>Load the network of the scenario (Network tab: &quot;Zoom to current network&quot;) and select links on the map.</source>
        <translation>Caricare la rete dello scenario (scheda Rete: &quot;Zoom sulla rete attuale&quot;) e selezionare archi sulla mappa.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="118"/>
        <source>Writing the stop and go id...</source>
        <translation>Scrittura dell'id stop and go...</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="126"/>
        <source>Stop and go id &quot;{id}&quot; set on {count} links.</source>
        <translation>Id stop and go &quot;{id}&quot; impostato su {count} archi.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="161"/>
        <source>No stop and go id in the network yet: set it on selected links first.</source>
        <translation>Ancora nessun id stop and go nella rete: impostarlo prima su archi selezionati.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="192"/>
        <source>Remove the cycle &quot;{name}&quot; and its phasing?</source>
        <translation>Rimuovere il ciclo &quot;{name}&quot; e la sua fasatura?</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="203"/>
        <source>Remove cycle</source>
        <translation>Rimuovi ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="240"/>
        <source>&quot;{text}&quot; is not a valid value.</source>
        <translation>&quot;{text}&quot; non è un valore valido.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="288"/>
        <source>The stop and go id &quot;{id}&quot; is already in the cycle &quot;{cycle}&quot;.</source>
        <translation>L'id stop and go &quot;{id}&quot; è già nel ciclo &quot;{cycle}&quot;.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="352"/>
        <source>⚠ The scenario also has {count} stop and go rule(s) by section name (older versions): they are still applied.</source>
        <translation>⚠ Lo scenario ha anche {count} regola/e stop and go per nome di tratta (versioni precedenti): sono ancora applicate.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="356"/>
        <source>Remove the stop and go rules by section name of the scenario?</source>
        <translation>Rimuovere le regole stop and go per nome di tratta dello scenario?</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="364"/>
        <source>Define a cycle first.</source>
        <translation>Definire prima un ciclo.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="364"/>
        <source>No stop and go id in the network: set it on selected links (top of the tab).</source>
        <translation>Nessun id stop and go nella rete: impostarlo su archi selezionati (in alto nella scheda).</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="105"/>
        <source>Default values</source>
        <translation>Valori predefiniti</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="105"/>
        <source>Description</source>
        <translation>Descrizione</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="105"/>
        <source>Delete</source>
        <translation>Elimina</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="115"/>
        <source>Add a link type: a new row where the type and the description are to be set</source>
        <translation>Aggiungi un tipo di arco: una nuova riga in cui impostare il tipo e la descrizione</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="116"/>
        <source>Raw new type</source>
        <translation>Nuovo tipo vuoto</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="117"/>
        <source>The new type gets the default values of the plugin and curves with a ratio of 1 (no effect of the density)</source>
        <translation>Il nuovo tipo riceve i valori predefiniti del plugin e curve con un fattore 1 (nessun effetto della densità)</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="119"/>
        <source>Copy from type</source>
        <translation>Copia dal tipo</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="120"/>
        <source>The new type gets the default values and the curves of the type chosen</source>
        <translation>Il nuovo tipo riceve i valori predefiniti e le curve del tipo scelto</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="155"/>
        <source>Default values of the link type (speed...)</source>
        <translation>Valori predefiniti del tipo di arco (velocità...)</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="192"/>
        <source>Delete the link type and its curves</source>
        <translation>Elimina il tipo di arco e le sue curve</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="192"/>
        <source>The connector cannot be deleted</source>
        <translation>Il connettore non può essere eliminato</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="205"/>
        <source>Delete the link type {code} - {name} and its curves (static and dynamic)? The links of this type keep their type value. Applied with the Apply button.</source>
        <translation>Eliminare il tipo di arco {code} - {name} e le sue curve (statiche e dinamiche)? Gli archi di questo tipo mantengono il loro valore di tipo. Applicato con il pulsante Applica.</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="224"/>
        <source>Type to add (a whole number from 1: 0 is the connector)</source>
        <translation>Tipo da aggiungere (un numero intero da 1: 0 è il connettore)</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="247"/>
        <source>Row {row}: the type must be a whole number.</source>
        <translation>Riga {row}: il tipo deve essere un numero intero.</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="249"/>
        <source>Row {row}: the type must be above {connector} (the connector).</source>
        <translation>Riga {row}: il tipo deve essere maggiore di {connector} (il connettore).</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="252"/>
        <source>Row {row}: the type {code} is already used.</source>
        <translation>Riga {row}: il tipo {code} è già usato.</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="264"/>
        <source>Row {row}: the description must be set.</source>
        <translation>Riga {row}: la descrizione deve essere impostata.</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="266"/>
        <source>Row {row}: the description &quot;{text}&quot; is already used (row {other}).</source>
        <translation>Riga {row}: la descrizione &quot;{text}&quot; è già usata (riga {other}).</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="138"/>
        <source>Saved in:</source>
        <translation>Salvato in:</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="322"/>
        <source>Saving the link types...</source>
        <translation>Salvataggio dei tipi di arco...</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="45"/>
        <source>Show route(s) for:</source>
        <translation>Mostra percorso/i per:</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="47"/>
        <source>Origin:</source>
        <translation>Origine:</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="47"/>
        <source>Origin of the OD pair (type to search)</source>
        <translation>Origine della coppia OD (digitare per cercare)</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="47"/>
        <source>Destination:</source>
        <translation>Destinazione:</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="47"/>
        <source>Destination of the OD pair (type to search)</source>
        <translation>Destinazione della coppia OD (digitare per cercare)</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="57"/>
        <source>Search...</source>
        <translation>Cerca...</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="61"/>
        <source>Previous OD pair</source>
        <translation>Coppia OD precedente</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="61"/>
        <source>Next OD pair</source>
        <translation>Coppia OD successiva</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="120"/>
        <source>No OD pair with a route.</source>
        <translation>Nessuna coppia OD con un percorso.</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="57"/>
        <source>Settings file {path} not read ({error}): default settings.</source>
        <translation>File delle impostazioni {path} non letto ({error}): impostazioni predefinite.</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="72"/>
        <source>Settings not saved in {path}: {error}</source>
        <translation>Impostazioni non salvate in {path}: {error}</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="132"/>
        <source>Same as QGIS</source>
        <translation>Come QGIS</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="130"/>
        <source>Light</source>
        <translation>Chiaro</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="130"/>
        <source>Dark</source>
        <translation>Scuro</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow.py" line="147"/>
        <source>QDynaFlow</source>
        <translation>QDynaFlow</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="150"/>
        <source>The language will change at the next start of the plugin (Plugin Reloader or QGIS restart).</source>
        <translation>La lingua cambierà al prossimo avvio del plugin (Plugin Reloader o riavvio di QGIS).</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow.py" line="184"/>
        <source>&amp;QDynaFlow</source>
        <translation>&amp;QDynaFlow</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="115"/>
        <source>Project</source>
        <translation>Progetto</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="115"/>
        <source>New project...</source>
        <translation>Nuovo progetto...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="116"/>
        <source>Open project...</source>
        <translation>Apri progetto...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog.py" line="71"/>
        <source>Close</source>
        <translation>Chiudi</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="137"/>
        <source>View</source>
        <translation>Visualizza</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="119"/>
        <source>Settings</source>
        <translation>Impostazioni</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="119"/>
        <source>Plugin settings...</source>
        <translation>Impostazioni del plugin...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="121"/>
        <source>Simulation settings...</source>
        <translation>Impostazioni della simulazione...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="123"/>
        <source>Network settings...</source>
        <translation>Impostazioni della rete...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="124"/>
        <source>Matrix settings...</source>
        <translation>Impostazioni delle matrici...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="126"/>
        <source>Symbology settings...</source>
        <translation>Impostazioni della simbologia...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="139"/>
        <source>Advanced modules</source>
        <translation>Moduli avanzati</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="129"/>
        <source>User guide</source>
        <translation>Guida utente</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="138"/>
        <source>Scenario list</source>
        <translation>Elenco degli scenari</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="207"/>
        <source>Loading the project...</source>
        <translation>Caricamento del progetto...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="211"/>
        <source>Project not loaded: {error}</source>
        <translation>Progetto non caricato: {error}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="214"/>
        <source>Project {folder}: {count} scenario(s)</source>
        <translation>Progetto {folder}: {count} scenario/i</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="231"/>
        <source>This folder already holds a project: replace its project file?</source>
        <translation>Questa cartella contiene già un progetto: sostituire il suo file di progetto?</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="234"/>
        <source>Creating the project...</source>
        <translation>Creazione del progetto...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="238"/>
        <source>Folder of the project</source>
        <translation>Cartella del progetto</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="252"/>
        <source>Project not saved: {error}</source>
        <translation>Progetto non salvato: {error}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="266"/>
        <source>Renaming the scenario...</source>
        <translation>Ridenominazione dello scenario...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="275"/>
        <source>Loading the scenario...</source>
        <translation>Caricamento dello scenario...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="291"/>
        <source>No project: create or open one.</source>
        <translation>Nessun progetto: crearne o aprirne uno.</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="306"/>
        <source>Scenario type: {type}</source>
        <translation>Tipo di scenario: {type}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="351"/>
        <source>Select a scenario first.</source>
        <translation>Selezionare prima uno scenario.</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog.py" line="71"/>
        <source>Float or dock the panel</source>
        <translation>Sgancia o aggancia il pannello</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="372"/>
        <source>The opposite links could not be added.</source>
        <translation>Impossibile aggiungere gli archi opposti.</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="549"/>
        <source>Nobody</source>
        <translation>Nessuno</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="743"/>
        <source>No value</source>
        <translation>Nessun valore</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="64"/>
        <source>Scenario name:</source>
        <translation>Nome dello scenario:</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="83"/>
        <source>Rename scenario</source>
        <translation>Rinomina scenario</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="88"/>
        <source>Scenario not renamed: {error}</source>
        <translation>Scenario non rinominato: {error}</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="92"/>
        <source>Delete the scenario &quot;{name}&quot; and its results?</source>
        <translation>Eliminare lo scenario &quot;{name}&quot; e i suoi risultati?</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="125"/>
        <source>Order not saved: {error}</source>
        <translation>Ordine non salvato: {error}</translation>
    </message>
    <message>
        <location filename="../tab_base.py" line="62"/>
        <source>No scenario selected: create or select one in the list.</source>
        <translation>Nessuno scenario selezionato: crearne o selezionarne uno nell'elenco.</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="122"/>
        <source>Version {version}</source>
        <translation>Versione {version}</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="123"/>
        <source>&lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;All&lt;/a&gt; icons by &lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Icons8&lt;/a&gt;</source>
        <translation>&lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Tutte&lt;/a&gt; le icone di &lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Icons8&lt;/a&gt;</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="124"/>
        <source>Author: &lt;a target=&quot;_blank&quot; href=&quot;https://www.open-dc.com&quot;&gt; OpenDC &lt;/a&gt;(info@open-dc.com)</source>
        <translation>Autore: &lt;a target=&quot;_blank&quot; href=&quot;https://www.open-dc.com&quot;&gt; OpenDC &lt;/a&gt;(info@open-dc.com)</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="130"/>
        <source>CSV files (*.csv)</source>
        <translation>File CSV (*.csv)</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="131"/>
        <source>GIS layers (*.gpkg *.shp *.dbf *.geojson *.json *.parquet *.fgb *.gml *.kml *.sqlite);;All files (*)</source>
        <translation>Layer GIS (*.gpkg *.shp *.dbf *.geojson *.json *.parquet *.fgb *.gml *.kml *.sqlite);;Tutti i file (*)</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="164"/>
        <source>Density at peak time</source>
        <translation>Densità all'ora di punta</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="165"/>
        <source>Max population</source>
        <translation>Popolazione max</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="172"/>
        <source>Paths</source>
        <translation>Percorsi</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="173"/>
        <source>People assigned</source>
        <translation>Persone assegnate</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="174"/>
        <source>OD pairs without route</source>
        <translation>Coppie OD senza percorso</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="175"/>
        <source>OD pairs with the same origin and destination</source>
        <translation>Coppie OD con la stessa origine e destinazione</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="176"/>
        <source>People not assigned</source>
        <translation>Persone non assegnate</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="177"/>
        <source>Max static assignment on a section (ppl)</source>
        <translation>Assegnazione statica max su una tratta (pers.)</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="179"/>
        <source>Opposite flows blocked</source>
        <translation>Flussi opposti bloccati</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="180"/>
        <source>Peak time</source>
        <translation>Ora di punta</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="181"/>
        <source>People in the network at peak time</source>
        <translation>Persone nella rete all'ora di punta</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="182"/>
        <source>Max people queuing</source>
        <translation>Max persone in coda</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="183"/>
        <source>Time with queues</source>
        <translation>Tempo con code</translation>
    </message>
    <message>
        <location filename="../ui_utils.py" line="132"/>
        <source>OK</source>
        <translation>OK</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="33"/>
        <source>minutes</source>
        <translation>minuti</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="33"/>
        <source>seconds</source>
        <translation>secondi</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>Unit</source>
        <translation>Unità</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>Start time</source>
        <translation>Ora di inizio</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>Duration</source>
        <translation>Durata</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>End time</source>
        <translation>Ora di fine</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="173"/>
        <source>Duration ({unit}):</source>
        <translation>Durata ({unit}):</translation>
    </message>
    <message>
        <location filename="../dependencies.py" line="76"/>
        <source>QDynaFlow needs Python libraries that are not installed in this QGIS: {names}.

The QGIS installers for Windows include them. On Linux, install them with the packages of your distribution (for example python3-geopandas, python3-scipy). On macOS, or if no package exists, install them with pip in the Python of QGIS (Plugins &gt; Python Console: import subprocess, sys; subprocess.run([sys.executable, &quot;-m&quot;, &quot;pip&quot;, &quot;install&quot;, &quot;{names_pip}&quot;])).

Then restart QGIS.</source>
        <translation>QDynaFlow ha bisogno di librerie Python non installate in questo QGIS: {names}.

Gli installer di QGIS per Windows le includono. Su Linux, installatele con i pacchetti della vostra distribuzione (per esempio python3-geopandas, python3-scipy). Su macOS, o se non esiste un pacchetto, installatele con pip nel Python di QGIS (Plugin &gt; Console Python: import subprocess, sys; subprocess.run([sys.executable, &quot;-m&quot;, &quot;pip&quot;, &quot;install&quot;, &quot;{names_pip}&quot;])).

Poi riavviate QGIS.</translation>
    </message>
    <message>
        <location filename="../dependencies.py" line="99"/>
        <source>Missing Python libraries: {names}. Click the QDynaFlow button for help.</source>
        <translation>Librerie Python mancanti: {names}. Premete il pulsante QDynaFlow per maggiori informazioni.</translation>
    </message>
    <message>
        <location filename="../dependencies.py" line="84"/>
        <source>These Python libraries are installed in this QGIS but fail to load, so their installation is damaged: {names}.

This happens when a new QGIS version is installed over an older one without uninstalling it first, leaving files of the old libraries. Uninstall QGIS, delete what is left of its folder, then install QGIS again in a new folder.

Errors:
{errors}</source>
        <translation>Queste librerie Python sono installate in questo QGIS ma non si riesce a caricarle, quindi la loro installazione è danneggiata: {names}.

Succede quando una nuova versione di QGIS viene installata sopra una precedente senza prima disinstallarla, lasciando file delle vecchie librerie. Disinstallate QGIS, eliminate ciò che resta della sua cartella, poi reinstallate QGIS in una nuova cartella.

Errori:
{errors}</translation>
    </message>
    <message>
        <location filename="../dependencies.py" line="103"/>
        <source>Damaged Python libraries: {names}. Click the QDynaFlow button for help.</source>
        <translation>Librerie Python danneggiate: {names}. Premete il pulsante QDynaFlow per maggiori informazioni.</translation>
    </message>
</context>
<context>
    <name>ImportLayer</name>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="14"/>
        <source>Import a layer</source>
        <translation>Importa un layer</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="22"/>
        <source>File:</source>
        <translation>File:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="38"/>
        <source>Browse...</source>
        <translation>Sfoglia...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="47"/>
        <source>Layer:</source>
        <translation>Layer:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="54"/>
        <source>Layer of the file to import (files holding several layers)</source>
        <translation>Layer del file da importare (file con più layer)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="73"/>
        <source>Field of the file giving each standard field, else its default value (required fields in bold); the other fields of the file are kept.</source>
        <translation>Campo del file che dà ogni campo standard, altrimenti il suo valore predefinito (campi obbligatori in grassetto); gli altri campi del file sono mantenuti.</translation>
    </message>
</context>
<context>
    <name>LayerChoice</name>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="29"/>
        <source>Layer of the project</source>
        <translation>Layer del progetto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="32"/>
        <source>Use a layer of the layers folder of the project (shared with the scenarios using it)</source>
        <translation>Usa un layer della cartella dei layer del progetto (condiviso con gli scenari che lo usano)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="42"/>
        <source>Copy of a project layer</source>
        <translation>Copia di un layer del progetto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="45"/>
        <source>Copy a layer of the project as a new layer of this scenario</source>
        <translation>Copia un layer del progetto come nuovo layer di questo scenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="55"/>
        <source>as</source>
        <translation>come</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="65"/>
        <source>Import from a file</source>
        <translation>Importa da un file</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="68"/>
        <source>Copy a GIS file in the layers folder, with its fields matched to the standard fields</source>
        <translation>Copia un file GIS nella cartella dei layer, con i campi associati ai campi standard</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="75"/>
        <source>Browse...</source>
        <translation>Sfoglia...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="85"/>
        <source>New empty layer</source>
        <translation>Nuovo layer vuoto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="88"/>
        <source>New layer with the standard fields of the scenario type, in the project CRS</source>
        <translation>Nuovo layer con i campi standard del tipo di scenario, nel SR del progetto</translation>
    </message>
</context>
<context>
    <name>MatrixEditor</name>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="31"/>
        <source>Tables from OD nodes</source>
        <translation>Tabelle dai nodi OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="34"/>
        <source>Create a square matrix of zeros with one row and one column per node of the OD-node layer (shown while the matrix is empty or has no volume)</source>
        <translation>Crea una matrice quadrata di zeri con una riga e una colonna per nodo del layer dei nodi OD (mostrata finché la matrice è vuota o senza volumi)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="57"/>
        <source>Restore previous matrix</source>
        <translation>Ripristina la matrice precedente</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="60"/>
        <source>Restore the matrix saved before the last change (the last 10 changes of the session can be undone)</source>
        <translation>Ripristina la matrice salvata prima dell'ultima modifica (si possono annullare le ultime 10 modifiche della sessione)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="67"/>
        <source>Import matrix file</source>
        <translation>Importa file di matrice</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="70"/>
        <source>Replace the matrix with the one of a file (csv, xls, xlsx, dbf): fields of the origins, destinations and volumes, or square matrix</source>
        <translation>Sostituisci la matrice con quella di un file (csv, xls, xlsx, dbf): campi delle origini, destinazioni e volumi, o matrice quadrata</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="77"/>
        <source>Help on the OD matrix</source>
        <translation>Guida sulla matrice OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="168"/>
        <source>Origins:</source>
        <translation>Origini:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="175"/>
        <source>An OD id (rows shown from it), or OD ids and ranges: 12, 20-35</source>
        <translation>Un id OD (righe mostrate a partire da esso), o id OD e intervalli: 12, 20-35</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="185"/>
        <source>Destinations:</source>
        <translation>Destinazioni:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="192"/>
        <source>An OD id (columns shown from it), or OD ids and ranges: 12, 20-35</source>
        <translation>Un id OD (colonne mostrate a partire da esso), o id OD e intervalli: 12, 20-35</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="202"/>
        <source>Show</source>
        <translation>Mostra</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="205"/>
        <source>Show the origins and destinations searched (empty: from the first ones)</source>
        <translation>Mostra le origini e le destinazioni cercate (vuoto: dalle prime)</translation>
    </message>
</context>
<context>
    <name>MatrixImportDialog</name>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="14"/>
        <source>Import matrix file</source>
        <translation>Importa file di matrice</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="30"/>
        <source>Columns: one row per OD pair (origin, destination, volume)</source>
        <translation>Colonne: una riga per coppia OD (origine, destinazione, volume)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="42"/>
        <source>Field origin:</source>
        <translation>Campo origine:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="52"/>
        <source>Field destination:</source>
        <translation>Campo destinazione:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="62"/>
        <source>Field volume:</source>
        <translation>Campo volume:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="74"/>
        <source>Square matrix: first column = origins, first row = destinations, cells = volumes</source>
        <translation>Matrice quadrata: prima colonna = origini, prima riga = destinazioni, celle = volumi</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="81"/>
        <source>First rows of the file:</source>
        <translation>Prime righe del file:</translation>
    </message>
</context>
<context>
    <name>MatrixSettings</name>
    <message>
        <location filename="../ui/matrix_settings.ui" line="14"/>
        <source>Matrix settings</source>
        <translation>Impostazioni delle matrici</translation>
    </message>
    <message>
        <location filename="../ui/matrix_settings.ui" line="22"/>
        <source>Use CSV format under</source>
        <translation>Usa il formato CSV sotto</translation>
    </message>
    <message>
        <location filename="../ui/matrix_settings.ui" line="29"/>
        <source>Number of OD pairs (records of the OD matrix) under which the OD matrix and OD profiles are CSV files, instead of Parquet files</source>
        <translation>Numero di coppie OD (record della matrice OD) sotto il quale la matrice OD e i profili OD sono file CSV, invece di file Parquet</translation>
    </message>
    <message>
        <location filename="../ui/matrix_settings.ui" line="48"/>
        <source>OD</source>
        <translation>OD</translation>
    </message>
    <message>
        <location filename="../ui/matrix_settings.ui" line="67"/>
        <source>The OD matrix and the OD profiles of a scenario are converted to the format that suits their number of OD pairs the next time the scenario is opened.</source>
        <translation>La matrice OD e i profili OD di uno scenario vengono convertiti nel formato adatto al loro numero di coppie OD alla successiva apertura dello scenario.</translation>
    </message>
</context>
<context>
    <name>NetworkSettings</name>
    <message>
        <location filename="../ui/network_settings.ui" line="14"/>
        <source>Network settings</source>
        <translation>Impostazioni della rete</translation>
    </message>
    <message>
        <location filename="../ui/network_settings.ui" line="20"/>
        <source>Link types of each scenario type. The new types are saved in the plugin settings (new projects) and in the project.</source>
        <translation>Tipi di arco di ogni tipo di scenario. I nuovi tipi sono salvati nelle impostazioni del plugin (nuovi progetti) e nel progetto.</translation>
    </message>
    <message>
        <location filename="../ui/network_settings.ui" line="51"/>
        <source>Apply</source>
        <translation>Applica</translation>
    </message>
    <message>
        <location filename="../ui/network_settings.ui" line="74"/>
        <source>Cancel</source>
        <translation>Annulla</translation>
    </message>
</context>
<context>
    <name>OdProfilesEditor</name>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="57"/>
        <source>Restore previous OD profiles</source>
        <translation>Ripristina i profili OD precedenti</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="64"/>
        <source>Help on the OD profiles</source>
        <translation>Guida sui profili OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="98"/>
        <source>Origins:</source>
        <translation>Origini:</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="105"/>
        <source>An OD id (rows shown from it), or OD ids and ranges: 12, 20-35</source>
        <translation>Un id OD (righe mostrate a partire da esso), o id OD e intervalli: 12, 20-35</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="115"/>
        <source>Destinations:</source>
        <translation>Destinazioni:</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="122"/>
        <source>An OD id (columns shown from it), or OD ids and ranges: 12, 20-35</source>
        <translation>Un id OD (colonne mostrate a partire da esso), o id OD e intervalli: 12, 20-35</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="132"/>
        <source>Show</source>
        <translation>Mostra</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="135"/>
        <source>Show the origins and destinations searched (empty: from the first ones)</source>
        <translation>Mostra le origini e le destinazioni cercate (vuoto: dalle prime)</translation>
    </message>
</context>
<context>
    <name>PluginSettings</name>
    <message>
        <location filename="../ui/plugin_settings.ui" line="14"/>
        <source>Plugin settings</source>
        <translation>Impostazioni del plugin</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="22"/>
        <source>Mode:</source>
        <translation>Modalità:</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="29"/>
        <source>Colours of the QDynaFlow panel (QGIS keeps its own theme)</source>
        <translation>Colori del pannello QDynaFlow (QGIS mantiene il proprio tema)</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="36"/>
        <source>Language:</source>
        <translation>Lingua:</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="43"/>
        <source>Language of the QDynaFlow panel, applied at the next start of the plugin</source>
        <translation>Lingua del pannello QDynaFlow, applicata al prossimo avvio del plugin</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="50"/>
        <source>Layers group:</source>
        <translation>Gruppo di layer:</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="57"/>
        <source>Group of the layers panel where the layers are loaded, in the subgroups inputs and results (created if it is not in the project); applies to the layers loaded from now on</source>
        <translation>Gruppo del pannello dei layer in cui sono caricati i layer, nei sottogruppi inputs e results (creato se non è nel progetto); si applica ai layer caricati da ora in poi</translation>
    </message>
</context>
<context>
    <name>ProfilesEditor</name>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="31"/>
        <source>Departures</source>
        <translation>Partenze</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="34"/>
        <source>The profiles give the departures from the origins</source>
        <translation>I profili danno le partenze dalle origini</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="41"/>
        <source>Arrivals</source>
        <translation>Arrivi</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="44"/>
        <source>The profiles give the arrivals at the destinations: each path leaves earlier by its walk time (Run tab option &quot;Profiles given as arrivals&quot;)</source>
        <translation>I profili danno gli arrivi alle destinazioni: ogni percorso parte prima del suo tempo di percorrenza (opzione della scheda Calcolo &quot;Profili dati come arrivi&quot;)</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="67"/>
        <source>Departures over</source>
        <translation>Partenze su</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="74"/>
        <source>Duration of the profiles</source>
        <translation>Durata dei profili</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="112"/>
        <source>Time step:</source>
        <translation>Passo temporale:</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="119"/>
        <source>Duration of the intervals of the profiles (one column each)</source>
        <translation>Durata degli intervalli dei profili (una colonna ciascuno)</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="157"/>
        <source>Help on the profiles</source>
        <translation>Guida sui profili</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="171"/>
        <source>Add profile</source>
        <translation>Aggiungi profilo</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="174"/>
        <source>Add a profile of the type chosen (its values can then be edited)</source>
        <translation>Aggiungi un profilo del tipo scelto (i suoi valori possono poi essere modificati)</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="181"/>
        <source>Profile type:</source>
        <translation>Tipo di profilo:</translation>
    </message>
</context>
<context>
    <name>QDynaFlowDialogBase</name>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="14"/>
        <source>QDynaFlow</source>
        <translation>QDynaFlow</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="39"/>
        <source>No project: create or open one (menu Project)</source>
        <translation>Nessun progetto: crearne o aprirne uno (menu Progetto)</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="98"/>
        <source>Project</source>
        <translation>Progetto</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="104"/>
        <source>Scenario</source>
        <translation>Scenario</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="110"/>
        <source>Network</source>
        <translation>Rete</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="116"/>
        <source>Demand</source>
        <translation>Domanda</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="122"/>
        <source>Static behaviour</source>
        <translation>Comportamento statico</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="128"/>
        <source>Dynamic behaviour</source>
        <translation>Comportamento dinamico</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="134"/>
        <source>Routes</source>
        <translation>Percorsi</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="140"/>
        <source>Stop and go</source>
        <translation>Stop and go</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="146"/>
        <source>Run</source>
        <translation>Calcolo</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="152"/>
        <source>Results</source>
        <translation>Risultati</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="178"/>
        <source>Messages</source>
        <translation>Messaggi</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="185"/>
        <source>Clear the log console</source>
        <translation>Svuota la console dei messaggi</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="201"/>
        <source>footerVersion</source>
        <translation>footerVersion</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="221"/>
        <source>footerAuthor</source>
        <translation>footerAuthor</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="244"/>
        <source>footerDisclaimer</source>
        <translation>footerDisclaimer</translation>
    </message>
</context>
<context>
    <name>RunSettings</name>
    <message>
        <location filename="../modules/run/run_settings.ui" line="14"/>
        <source>Advanced settings of the dynamic assignment</source>
        <translation>Impostazioni avanzate dell'assegnazione dinamica</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="42"/>
        <source>Help on the advanced settings</source>
        <translation>Guida sulle impostazioni avanzate</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="56"/>
        <source>Simulation time step:</source>
        <translation>Passo temporale della simulazione:</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="116"/>
        <source>Automatic</source>
        <translation>Automatico</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="68"/>
        <source>Computed at each dynamic run: the largest round step that divides the profile interval, crosses the short sections in a step at most, and keeps the rounding error of the sections under 5 % (a larger one if there would be too many cells x steps); never shorter than 1 s. The value shown is the one of the last run</source>
        <translation>Calcolato a ogni calcolo dinamico: il passo tondo più grande che divide l'intervallo dei profili, attraversa le tratte corte in al massimo un passo e mantiene l'errore di arrotondamento delle tratte sotto il 5 % (uno più grande se ci fossero troppe celle x passi); mai inferiore a 1 s. Il valore mostrato è quello dell'ultimo calcolo</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="75"/>
        <source>Time resolution (hours:minutes:seconds.milliseconds, no limit: a time step of 30 minutes for trains across a continent): cells are &quot;free speed x time step&quot; long</source>
        <translation>Risoluzione temporale (ore:minuti:secondi.millisecondi, nessun limite: un passo di 30 minuti per treni attraverso un continente): le celle sono lunghe &quot;velocità libera x passo temporale&quot;</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="82"/>
        <source>Default time step: computed from the routes and the demand profiles (automatic)</source>
        <translation>Passo temporale predefinito: calcolato dai percorsi e dai profili di domanda (automatico)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="107"/>
        <source>Max simulation time:</source>
        <translation>Tempo massimo di simulazione:</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="119"/>
        <source>Computed at each dynamic run, after the routes: (max static clearance time + longest travel time + last entry of the profiles) x ratio. The value shown is the one of the last run</source>
        <translation>Calcolato a ogni calcolo dinamico, dopo i percorsi: (tempo di sgombero statico max + tempo di viaggio più lungo + ultimo ingresso dei profili) x fattore. Il valore mostrato è quello dell'ultimo calcolo</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="126"/>
        <source>Maximum simulated time (hours:minutes:seconds, hours beyond 24 allowed)</source>
        <translation>Tempo simulato massimo (ore:minuti:secondi, ammesse più di 24 ore)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="133"/>
        <source>Ratio:</source>
        <translation>Fattore:</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="140"/>
        <source>Automatic max simulation time: the sum of the three times is multiplied by this ratio, to leave room for the congestion</source>
        <translation>Tempo massimo di simulazione automatico: la somma dei tre tempi è moltiplicata per questo fattore, per lasciare margine alla congestione</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="159"/>
        <source>Default max simulation time: computed from the routes and the demand profiles (automatic)</source>
        <translation>Tempo massimo di simulazione predefinito: calcolato dai percorsi e dai profili di domanda (automatico)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="184"/>
        <source>Levels of service A to F:</source>
        <translation>Livelli di servizio da A a F:</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="191"/>
        <source>Upper densities of the levels of service A to F, separated by commas (beyond F: Q)</source>
        <translation>Densità superiori dei livelli di servizio da A a F, separate da virgole (oltre F: Q)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="198"/>
        <source>Blocked after (steps):</source>
        <translation>Bloccata dopo (passi):</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="205"/>
        <source>Number of steps without any movement after which the network is considered blocked</source>
        <translation>Numero di passi senza alcun movimento dopo i quali la rete è considerata bloccata</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="218"/>
        <source>Vehicle length (m):</source>
        <translation>Lunghezza del veicolo (m):</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="225"/>
        <source>Average length of a vehicle in a queue, gap included: one vehicle per lane every this length at the max density</source>
        <translation>Lunghezza media di un veicolo in coda, distanza inclusa: un veicolo per corsia ogni questa lunghezza alla densità massima</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="243"/>
        <source>Speeds and flow rates depending on the density (flow / density curves)</source>
        <translation>Velocità e flussi in funzione della densità (curve flusso / densità)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="250"/>
        <source>Smooth the demand profiles (linear within the intervals)</source>
        <translation>Leviga i profili di domanda (lineari all'interno degli intervalli)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="257"/>
        <source>Profiles given as arrivals (departures offset by the walk time)</source>
        <translation>Profili dati come arrivi (partenze anticipate del tempo di percorrenza)</translation>
    </message>
</context>
<context>
    <name>ScenarioList</name>
    <message>
        <location filename="../ui/scenario_list.ui" line="34"/>
        <source>Scenarios</source>
        <translation>Scenari</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="54"/>
        <source>New scenario</source>
        <translation>Nuovo scenario</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="61"/>
        <source>New scenario copied from the selected one</source>
        <translation>Nuovo scenario copiato da quello selezionato</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="68"/>
        <source>Rename the selected scenario</source>
        <translation>Rinomina lo scenario selezionato</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="75"/>
        <source>Delete the selected scenario</source>
        <translation>Elimina lo scenario selezionato</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="84"/>
        <source>Scenarios of the project: the tabs show the selected one</source>
        <translation>Scenari del progetto: le schede mostrano quello selezionato</translation>
    </message>
</context>
<context>
    <name>SimulationSettings</name>
    <message>
        <location filename="../ui/simulation_settings.ui" line="14"/>
        <source>Simulation settings</source>
        <translation>Impostazioni della simulazione</translation>
    </message>
    <message>
        <location filename="../ui/simulation_settings.ui" line="29"/>
        <source>Node tolerance (m):</source>
        <translation>Tolleranza dei nodi (m):</translation>
    </message>
    <message>
        <location filename="../ui/simulation_settings.ui" line="36"/>
        <source>Section ends closer than this distance are the same node</source>
        <translation>Le estremità delle tratte più vicine di questa distanza sono lo stesso nodo</translation>
    </message>
</context>
<context>
    <name>SymbologySettings</name>
    <message>
        <location filename="../ui/symbology_settings.ui" line="14"/>
        <source>Symbology settings</source>
        <translation>Impostazioni della simbologia</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="22"/>
        <source>Labels shown below the scale 1:</source>
        <translation>Etichette mostrate sotto la scala 1:</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="29"/>
        <source>Labels of the network attributes shown on the map only when zoomed in beyond this scale</source>
        <translation>Etichette degli attributi della rete mostrate sulla mappa solo con uno zoom oltre questa scala</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="47"/>
        <source>Untick the other QDynaFlow layers of the same geometry when a layer is shown</source>
        <translation>Togli la spunta agli altri layer QDynaFlow della stessa geometria quando un layer è mostrato</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="50"/>
        <source>A layer loaded or shown by the plugin unticks the other layers of the QDynaFlow group with the same geometry type (lines, points) in the layers panel: the OD nodes stay when a network attribute is shown (the layers shown by the same action stay ticked)</source>
        <translation>Un layer caricato o mostrato dal plugin toglie la spunta agli altri layer del gruppo QDynaFlow con lo stesso tipo di geometria (linee, punti) nel pannello dei layer: i nodi OD restano quando è mostrato un attributo della rete (i layer mostrati dalla stessa azione restano spuntati)</translation>
    </message>
</context>
<context>
    <name>TabDemand</name>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="23"/>
        <source>Show nodes attributes</source>
        <translation>Mostra attributi dei nodi</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="26"/>
        <source>Style of the OD-node layer of the scenario on the map, from the totals of the matrix</source>
        <translation>Stile del layer dei nodi OD dello scenario sulla mappa, dai totali della matrice</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="32"/>
        <source>Raw style</source>
        <translation>Stile grezzo</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="35"/>
        <source>Base style of the OD nodes</source>
        <translation>Stile di base dei nodi OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="42"/>
        <source>Emissions/Attractions</source>
        <translation>Emissioni/Attrazioni</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="45"/>
        <source>Circles sized by the total emitted + attracted by each node, pie of the emitted and attracted shares</source>
        <translation>Cerchi dimensionati sul totale emesso + attratto da ogni nodo, torta delle quote emessa e attratta</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="52"/>
        <source>Origins</source>
        <translation>Origini</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="55"/>
        <source>Nodes emitting a demand</source>
        <translation>Nodi che emettono domanda</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="62"/>
        <source>Destinations</source>
        <translation>Destinazioni</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="65"/>
        <source>Nodes attracting a demand</source>
        <translation>Nodi che attraggono domanda</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="91"/>
        <source>Add nodes</source>
        <translation>Aggiungi nodi</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="114"/>
        <source>Edit the OD nodes: the layer is put in edit mode, the pointer becomes a + that is highlighted over the first or last vertex of a link and over an OD node (snapping on the network and the OD nodes)</source>
        <translation>Modifica i nodi OD: il layer è messo in modifica, il puntatore diventa un + evidenziato sopra il primo o l'ultimo vertice di un arco e sopra un nodo OD (aggancio sulla rete e sui nodi OD)</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="124"/>
        <source>Add nodes: left click on the map adds a node (its id is the start node, incremented, if the box is ticked; else the attributes table opens)</source>
        <translation>Aggiungi nodi: un clic sinistro sulla mappa aggiunge un nodo (il suo id è il nodo iniziale, incrementato, se la casella è spuntata; altrimenti si apre la tabella degli attributi)</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="134"/>
        <source>Save the changes and leave the edit mode of the layer (red: changes not saved)</source>
        <translation>Salva le modifiche ed esce dalla modalità modifica del layer (rosso: modifiche non salvate)</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="141"/>
        <source>Increment node Ids</source>
        <translation>Incrementa gli id dei nodi</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="144"/>
        <source>Ticked: a node added gets the start node id, which then increases by one. Not ticked: the attributes table opens to fill the node</source>
        <translation>Spuntato: un nodo aggiunto riceve l'id del nodo iniziale, che poi aumenta di uno. Non spuntato: si apre la tabella degli attributi per compilare il nodo</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="161"/>
        <source>Start node:</source>
        <translation>Nodo iniziale:</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="177"/>
        <source>OD id of the next node added</source>
        <translation>Id OD del prossimo nodo aggiunto</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="224"/>
        <source>Demand management</source>
        <translation>Gestione della domanda</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="234"/>
        <source>OD matrix</source>
        <translation>Matrice OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="241"/>
        <source>Profiles</source>
        <translation>Profili</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="247"/>
        <source>OD profiles</source>
        <translation>Profili OD</translation>
    </message>
</context>
<context>
    <name>TabDynamicBehaviour</name>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="17"/>
        <source>Flow / density curves (dynamic assignment)</source>
        <translation>Curve flusso / densità (assegnazione dinamica)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="25"/>
        <source>Default</source>
        <translation>Predefinite</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="28"/>
        <source>Replaces the curves of all the section types with the default curves of the scenario type (templates/curves)</source>
        <translation>Sostituisce le curve di tutti i tipi di tratta con le curve predefinite del tipo di scenario (templates/curves)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="35"/>
        <source>Import...</source>
        <translation>Importa...</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="38"/>
        <source>Replaces the curves with csv files (several at once). Pedestrians: one file per section type (flow_density_type_&lt;type&gt;.csv: densities in rows, shares of the direction in columns); cars: one file, one column per road type</source>
        <translation>Sostituisce le curve con file csv (più file insieme). Pedoni: un file per tipo di tratta (flow_density_type_&lt;type&gt;.csv: densità nelle righe, quote del senso nelle colonne); auto: un file, una colonna per tipo di strada</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="45"/>
        <source>Export...</source>
        <translation>Esporta...</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="48"/>
        <source>Saves the curves as a csv file (pedestrians: the curve of the section type shown, shares of the direction in columns; cars: all the curves)</source>
        <translation>Salva le curve come file csv (pedoni: la curva del tipo di tratta mostrato, quote del senso nelle colonne; auto: tutte le curve)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="68"/>
        <source>Help on the flow / density curves</source>
        <translation>Guida sulle curve flusso / densità</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="92"/>
        <source>Section type:</source>
        <translation>Tipo di tratta:</translation>
    </message>
</context>
<context>
    <name>TabNetwork</name>
    <message>
        <location filename="../modules/network/tab_network.ui" line="19"/>
        <source>Shows only the network of the scenario among the networks of the project, and zooms to it</source>
        <translation>Mostra solo la rete dello scenario tra le reti del progetto e vi fa lo zoom</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="22"/>
        <source>Zoom to current network</source>
        <translation>Zoom sulla rete attuale</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="42"/>
        <source>Checks the network of the scenario: errors (attributes not filled in, links connected to an OD node that are not connectors) and warnings (links split for no reason); the result is shown below</source>
        <translation>Controlla la rete dello scenario: errori (attributi non compilati, archi collegati a un nodo OD che non sono connettori) e avvisi (archi divisi senza motivo); il risultato è mostrato sotto</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="51"/>
        <source>Style of the network of the scenario on the map: one attribute (classes computed from its values) or the raw style</source>
        <translation>Stile della rete dello scenario sulla mappa: un attributo (classi calcolate dai suoi valori) o lo stile grezzo</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="54"/>
        <source>Show network attributes</source>
        <translation>Mostra attributi della rete</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="68"/>
        <source>Add links</source>
        <translation>Aggiungi archi</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="76"/>
        <source>Edit the network: the layer is put in edit mode, the pointer becomes a + that is highlighted over the first or last vertex of a link and over an OD node (snapping on the network and the OD nodes)</source>
        <translation>Modifica la rete: il layer è messo in modifica, il puntatore diventa un + evidenziato sopra il primo o l'ultimo vertice di un arco e sopra un nodo OD (aggancio sulla rete e sui nodi OD)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="86"/>
        <source>Add a link: left click on the map for each vertex, right click for the last one (Escape: cancel, Backspace: remove the last vertex)</source>
        <translation>Aggiungi un arco: clic sinistro sulla mappa per ogni vertice, clic destro per l'ultimo (Esc: annulla, Backspace: rimuove l'ultimo vertice)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="96"/>
        <source>Save the changes and leave the edit mode of the layer (red: changes not saved)</source>
        <translation>Salva le modifiche ed esce dalla modalità modifica del layer (rosso: modifiche non salvate)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="103"/>
        <source>Values of the links added (empty cell: field left empty)</source>
        <translation>Valori degli archi aggiunti (cella vuota: campo lasciato vuoto)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="137"/>
        <source>Set properties for selected links</source>
        <translation>Imposta le proprietà degli archi selezionati</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="143"/>
        <source>Write these values to the links selected on the map (the layer is saved)</source>
        <translation>Scrive questi valori negli archi selezionati sulla mappa (il layer viene salvato)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="150"/>
        <source>Values written to the links selected on the map (empty cell: field not changed)</source>
        <translation>Valori scritti negli archi selezionati sulla mappa (cella vuota: campo non modificato)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="169"/>
        <source>The links of a cars scenario are all one way: a two-way road is two links</source>
        <translation>Gli archi di uno scenario auto sono tutti a senso unico: una strada a doppio senso è composta da due archi</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="172"/>
        <source>Opposite direction</source>
        <translation>Senso opposto</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="178"/>
        <source>Adds, for each link selected on the map, a link with the same attribute values and all its vertices reversed (its id is the next free one); the links that already have their opposite get none</source>
        <translation>Aggiunge, per ogni arco selezionato sulla mappa, un arco con gli stessi valori degli attributi e tutti i vertici invertiti (il suo id è il successivo libero); gli archi che hanno già il loro opposto non ne ricevono</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="181"/>
        <source>Generate opposite direction for selected links</source>
        <translation>Genera il senso opposto degli archi selezionati</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="210"/>
        <source>Set default for missing values</source>
        <translation>Imposta i valori predefiniti per i valori mancanti</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="225"/>
        <source>Default value of each field (rows) for each link type (columns), saved with the scenario</source>
        <translation>Valore predefinito di ogni campo (righe) per ogni tipo di arco (colonne), salvato con lo scenario</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="256"/>
        <source>Set these defaults on every missing value of the network, by link type (the layer is saved)</source>
        <translation>Imposta questi valori predefiniti su ogni valore mancante della rete, per tipo di arco (il layer viene salvato)</translation>
    </message>
</context>
<context>
    <name>TabProject</name>
    <message>
        <location filename="../modules/project/tab_project.ui" line="17"/>
        <source>New project</source>
        <translation>Nuovo progetto</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="135"/>
        <source>CRS:</source>
        <translation>SR:</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="30"/>
        <source>CRS of the project layers. Default: the CRS of the QGIS project if projected, else the official CRS of the country of the regional settings, else EPSG:3857</source>
        <translation>SR dei layer del progetto. Predefinito: il SR del progetto QGIS se proiettato, altrimenti il SR ufficiale del paese delle impostazioni regionali, altrimenti EPSG:3857</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="155"/>
        <source>Name:</source>
        <translation>Nome:</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="44"/>
        <source>Folder name by default</source>
        <translation>Nome della cartella come predefinito</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="112"/>
        <source>Folder:</source>
        <translation>Cartella:</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="63"/>
        <source>Empty folder</source>
        <translation>Cartella vuota</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="70"/>
        <source>Browse...</source>
        <translation>Sfoglia...</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="88"/>
        <source>Create</source>
        <translation>Crea</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="95"/>
        <source>Cancel</source>
        <translation>Annulla</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="142"/>
        <source>...</source>
        <translation>...</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="145"/>
        <source>Chosen at creation: every layer of the project must have this CRS</source>
        <translation>Scelto alla creazione: tutti i layer del progetto devono avere questo SR</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="168"/>
        <source>Client:</source>
        <translation>Cliente:</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="181"/>
        <source>Description:</source>
        <translation>Descrizione:</translation>
    </message>
</context>
<context>
    <name>TabResults</name>
    <message>
        <location filename="../modules/results/tab_results.ui" line="19"/>
        <source>Zoom to results</source>
        <translation>Zoom sui risultati</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="22"/>
        <source>Zooms to the results of the scenario (the output shown, else the whole result layer)</source>
        <translation>Fa lo zoom sui risultati dello scenario (il risultato mostrato, altrimenti l'intero layer dei risultati)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="45"/>
        <source>Static outputs</source>
        <translation>Risultati statici</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="48"/>
        <source>Result layers of the static assignment, shown on the map (written by Run static or Run dynamic)</source>
        <translation>Layer dei risultati dell'assegnazione statica, mostrati sulla mappa (scritti da Calcola statico o Calcola dinamico)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="63"/>
        <source>People assigned to each section by the route choice, both directions</source>
        <translation>Persone assegnate a ogni tratta dalla scelta del percorso, entrambi i sensi</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="70"/>
        <source>People assigned to each section in each direction</source>
        <translation>Persone assegnate a ogni tratta in ogni senso</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="77"/>
        <source>Time needed to clear the people assigned to each section at its flow rate capacity</source>
        <translation>Tempo necessario per sgomberare le persone assegnate a ogni tratta al suo flusso massimo</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="84"/>
        <source>Routes of an OD pair, one at a time</source>
        <translation>Percorsi di una coppia OD, uno alla volta</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="106"/>
        <source>Routes</source>
        <translation>Percorsi</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="109"/>
        <source>Routes of an OD pair on the map: search its origin and destination, or browse the OD pairs one by one</source>
        <translation>Percorsi di una coppia OD sulla mappa: cercarne l'origine e la destinazione, o scorrere le coppie OD una per una</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="120"/>
        <source>Dynamic outputs</source>
        <translation>Risultati dinamici</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="123"/>
        <source>Result layers of the dynamic assignment, shown on the map (written by Run dynamic)</source>
        <translation>Layer dei risultati dell'assegnazione dinamica, mostrati sulla mappa (scritti da Calcola dinamico)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="140"/>
        <source>Aggregated</source>
        <translation>Aggregato</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="143"/>
        <source>Indicators of the whole simulation, by cell</source>
        <translation>Indicatori dell'intera simulazione, per cella</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="178"/>
        <source>Animated</source>
        <translation>Animato</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="184"/>
        <source>Video</source>
        <translation>Video</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="194"/>
        <source>Previous time step</source>
        <translation>Passo temporale precedente</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="201"/>
        <source>Plays the evolution of the density with time on the map (stop: the same button)</source>
        <translation>Riproduce l'evoluzione della densità nel tempo sulla mappa (stop: lo stesso pulsante)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="208"/>
        <source>Next time step</source>
        <translation>Passo temporale successivo</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="215"/>
        <source>Restarts the video from the first time step</source>
        <translation>Riavvia il video dal primo passo temporale</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="239"/>
        <source>Clears the time label on the map</source>
        <translation>Cancella l'etichetta del tempo dalla mappa</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="246"/>
        <source>Video settings</source>
        <translation>Impostazioni del video</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="259"/>
        <source>Time step shown on the map (follows the video)</source>
        <translation>Passo temporale mostrato sulla mappa (segue il video)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="275"/>
        <source>00:00:00</source>
        <translation>00:00:00</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="287"/>
        <source>Time series</source>
        <translation>Serie temporali</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="290"/>
        <source>Outputs of the cells selected on the map, along the simulation</source>
        <translation>Risultati delle celle selezionate sulla mappa, lungo la simulazione</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="302"/>
        <source>Outputs plotted (several: two Y axes by unit)</source>
        <translation>Risultati rappresentati (più di uno: due assi Y per unità)</translation>
    </message>
</context>
<context>
    <name>TabRoutes</name>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="29"/>
        <source>Help on the routes</source>
        <translation>Guida sui percorsi</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="41"/>
        <source>Current routes</source>
        <translation>Percorsi attuali</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="44"/>
        <source>The routes of the route choice: compute them, then browse the OD pairs on the map</source>
        <translation>I percorsi della scelta del percorso: calcolarli, poi scorrere le coppie OD sulla mappa</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="52"/>
        <source>Compute routes</source>
        <translation>Calcola percorsi</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="55"/>
        <source>Run the route choice and show the routes on the map</source>
        <translation>Esegue la scelta del percorso e mostra i percorsi sulla mappa</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="77"/>
        <source>Paths of the route choice: select a row to show the routes of its OD pair on the map</source>
        <translation>Percorsi della scelta del percorso: selezionare una riga per mostrare i percorsi della sua coppia OD sulla mappa</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="96"/>
        <source>Forced routes</source>
        <translation>Percorsi forzati</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="99"/>
        <source>Paths forced through points: they replace the paths of the algorithm for their OD pair</source>
        <translation>Percorsi forzati attraverso punti: sostituiscono i percorsi dell'algoritmo per la loro coppia OD</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="107"/>
        <source>Add a forced path (for the OD pair shown above, else for the first OD pair)</source>
        <translation>Aggiungi un percorso forzato (per la coppia OD mostrata sopra, altrimenti per la prima coppia OD)</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="114"/>
        <source>Remove the selected forced path</source>
        <translation>Rimuovi il percorso forzato selezionato</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="121"/>
        <source>Previous forced path</source>
        <translation>Percorso forzato precedente</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="128"/>
        <source>Next forced path</source>
        <translation>Percorso forzato successivo</translation>
    </message>
</context>
<context>
    <name>TabRun</name>
    <message>
        <location filename="../modules/run/tab_run.ui" line="35"/>
        <source>Help on the static and dynamic parameters</source>
        <translation>Guida sui parametri statici e dinamici</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="47"/>
        <source>Static parameters</source>
        <translation>Parametri statici</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="55"/>
        <source>Route choice algorithm:</source>
        <translation>Algoritmo di scelta del percorso:</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="74"/>
        <source>by travel time</source>
        <translation>per tempo di viaggio</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="77"/>
        <source>Shortest path in travel time (free speeds)</source>
        <translation>Percorso minimo in tempo di viaggio (velocità libere)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="84"/>
        <source>by distance</source>
        <translation>per distanza</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="87"/>
        <source>Shortest path in length</source>
        <translation>Percorso minimo in lunghezza</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="113"/>
        <source>Help on the route choice</source>
        <translation>Guida sulla scelta del percorso</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="125"/>
        <source>Save route file</source>
        <translation>Salva il file dei percorsi</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="141"/>
        <source>Max number of paths per OD:</source>
        <translation>Numero max di percorsi per OD:</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="148"/>
        <source>Maximum number of paths of an OD pair</source>
        <translation>Numero massimo di percorsi di una coppia OD</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="170"/>
        <source>Share (%) of the demand of each OD pair on its 1st, 2nd... path (sum: 100 %)</source>
        <translation>Quota (%) della domanda di ogni coppia OD sul suo 1°, 2°... percorso (somma: 100 %)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="177"/>
        <source>Scale the shares to sum to 100 %, keeping their proportions</source>
        <translation>Scala le quote per sommare 100 %, mantenendone le proporzioni</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="180"/>
        <source>100 %</source>
        <translation>100 %</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="187"/>
        <source>Help on the split of the demand between the paths</source>
        <translation>Guida sulla ripartizione della domanda tra i percorsi</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="219"/>
        <source>Use forced routes</source>
        <translation>Usa i percorsi forzati</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="222"/>
        <source>The paths forced through points (Routes tab) replace the paths of the algorithm for their OD pair. Unticked: the algorithm only</source>
        <translation>I percorsi forzati attraverso punti (scheda Percorsi) sostituiscono i percorsi dell'algoritmo per la loro coppia OD. Non spuntato: solo l'algoritmo</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="232"/>
        <source>Dynamic parameters</source>
        <translation>Parametri dinamici</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="238"/>
        <source>Use Stop &amp;&amp; Go</source>
        <translation>Usa lo Stop &amp;&amp; Go</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="241"/>
        <source>The stop and go cycles defined in the Stop and go tab close and open links during the simulation. Unticked: they are ignored</source>
        <translation>I cicli stop and go definiti nella scheda Stop and go chiudono e aprono archi durante la simulazione. Non spuntato: sono ignorati</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="264"/>
        <source>Advanced simulation settings: max simulation time and time step (automatic or set by hand), levels of service...</source>
        <translation>Impostazioni avanzate della simulazione: tempo massimo di simulazione e passo temporale (automatici o impostati a mano), livelli di servizio...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="274"/>
        <source>Help on the simulation time step and the max simulation time (automatic: advanced settings)</source>
        <translation>Guida sul passo temporale e sul tempo massimo di simulazione (automatici: impostazioni avanzate)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="289"/>
        <source>Run multiple scenarios?</source>
        <translation>Eseguire più scenari?</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="292"/>
        <source>Tick the scenarios to run in the scenario list</source>
        <translation>Spuntare gli scenari da eseguire nell'elenco degli scenari</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="315"/>
        <source>Run static</source>
        <translation>Calcola statico</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="318"/>
        <source>Route choice and static assignment (static assignment layers)</source>
        <translation>Scelta del percorso e assegnazione statica (layer dell'assegnazione statica)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="325"/>
        <source>Run dynamic</source>
        <translation>Calcola dinamico</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="328"/>
        <source>Static assignment (its layers) then dynamic assignment (dynamic layer: animation, time series)</source>
        <translation>Assegnazione statica (i suoi layer) poi assegnazione dinamica (layer dinamico: animazione, serie temporali)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="346"/>
        <source>Cancel</source>
        <translation>Annulla</translation>
    </message>
</context>
<context>
    <name>TabScenario</name>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="17"/>
        <source>New scenario</source>
        <translation>Nuovo scenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="284"/>
        <source>Name:</source>
        <translation>Nome:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="157"/>
        <source>Type:</source>
        <translation>Tipo:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="45"/>
        <source>Start:</source>
        <translation>Inizio:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="54"/>
        <source>Empty</source>
        <translation>Vuoto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="64"/>
        <source>Copy the inputs and settings of a scenario (not its results); its type is kept</source>
        <translation>Copia gli input e le impostazioni di uno scenario (non i risultati); il suo tipo è mantenuto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="67"/>
        <source>Copy of</source>
        <translation>Copia di</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="88"/>
        <source>Network (lines)</source>
        <translation>Rete (linee)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="96"/>
        <source>OD nodes (points)</source>
        <translation>Nodi OD (punti)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="129"/>
        <source>Create</source>
        <translation>Crea</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="189"/>
        <source>Cancel</source>
        <translation>Annulla</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="148"/>
        <source>Scenario</source>
        <translation>Scenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="182"/>
        <source>Apply</source>
        <translation>Applica</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="202"/>
        <source>OD nodes:</source>
        <translation>Nodi OD:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="248"/>
        <source>Change source</source>
        <translation>Cambia sorgente</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="219"/>
        <source>Network:</source>
        <translation>Rete:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="255"/>
        <source>Change scenario name</source>
        <translation>Cambia il nome dello scenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="294"/>
        <source>Chosen at creation: the input layers depend on it</source>
        <translation>Scelto alla creazione: i layer di input dipendono da esso</translation>
    </message>
</context>
<context>
    <name>TabStaticBehaviour</name>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="17"/>
        <source>Speed / density curves (route choice)</source>
        <translation>Curve velocità / densità (scelta del percorso)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="25"/>
        <source>Default</source>
        <translation>Predefinite</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="28"/>
        <source>Replaces the curves with the default curves of the scenario type (templates/curves)</source>
        <translation>Sostituisce le curve con le curve predefinite del tipo di scenario (templates/curves)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="35"/>
        <source>Import...</source>
        <translation>Importa...</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="38"/>
        <source>Replaces the curves with those of a csv file (densities in rows, section types in columns)</source>
        <translation>Sostituisce le curve con quelle di un file csv (densità nelle righe, tipi di tratta nelle colonne)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="45"/>
        <source>Export...</source>
        <translation>Esporta...</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="48"/>
        <source>Saves the curves as a csv file</source>
        <translation>Salva le curve come file csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="68"/>
        <source>Help on the speed / density curves</source>
        <translation>Guida sulle curve velocità / densità</translation>
    </message>
</context>
<context>
    <name>TabStopAndGo</name>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="17"/>
        <source>Stop and go links</source>
        <translation>Archi stop and go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="25"/>
        <source>Stop and go id: </source>
        <translation>Id stop and go: </translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="38"/>
        <source>Value of the field stop_and_go_id (added to the network layer if it is not there): the links with the same id are closed and opened together</source>
        <translation>Valore del campo stop_and_go_id (aggiunto al layer della rete se non presente): gli archi con lo stesso id sono chiusi e aperti insieme</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="45"/>
        <source>Set id to selected links</source>
        <translation>Imposta l'id sugli archi selezionati</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="48"/>
        <source>Sets the stop_and_go_id of the links selected in the network layer of the scenario</source>
        <translation>Imposta lo stop_and_go_id degli archi selezionati nel layer della rete dello scenario</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="55"/>
        <source>Show stop and go sections: the sections that have a stop and go id on the map, a circle at the middle of the section with its id (same colour for the ids of a cycle)</source>
        <translation>Mostra le tratte stop and go: le tratte che hanno un id stop and go sulla mappa, un cerchio al centro della tratta con il suo id (stesso colore per gli id di un ciclo)</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="75"/>
        <source>Help on stop and go</source>
        <translation>Guida sullo stop and go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="103"/>
        <source>Remove them</source>
        <translation>Rimuovile</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="106"/>
        <source>Removes the rules by section name of the scenario (stop_and_go.csv)</source>
        <translation>Rimuove le regole per nome di tratta dello scenario (stop_and_go.csv)</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="116"/>
        <source>Cycles</source>
        <translation>Cicli</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="195"/>
        <source>HH:mm:ss</source>
        <translation>HH:mm:ss</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="158"/>
        <source>Time of the simulation at which the cycle starts</source>
        <translation>Tempo della simulazione in cui il ciclo inizia</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="181"/>
        <source>Duration of the cycle, in its unit: it repeats until its end time</source>
        <translation>Durata del ciclo, nella sua unità: si ripete fino all'ora di fine</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="198"/>
        <source>Time of the simulation at which the cycle stops repeating; not filled (00:00:00): until the end of the simulation</source>
        <translation>Tempo della simulazione in cui il ciclo smette di ripetersi; non compilato (00:00:00): fino alla fine della simulazione</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="205"/>
        <source>Add cycle</source>
        <translation>Aggiungi ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="239"/>
        <source>The cycles of the scenario (double-click a cell to edit it)</source>
        <translation>I cicli dello scenario (doppio clic su una cella per modificarla)</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="249"/>
        <source>Stop and go management</source>
        <translation>Gestione dello stop and go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="257"/>
        <source>Cycle: </source>
        <translation>Ciclo: </translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="264"/>
        <source>Cycle whose phasing is shown</source>
        <translation>Ciclo di cui è mostrata la fasatura</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="271"/>
        <source>Link: </source>
        <translation>Arco: </translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="278"/>
        <source>The stop_and_go_id of the network layer</source>
        <translation>Lo stop_and_go_id del layer della rete</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="285"/>
        <source>Add links to the cycle</source>
        <translation>Aggiungi archi al ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="333"/>
        <source>Green: the links are open (go); red: closed. Move the rectangle in the middle of a row, or drag its edges, to set when it starts and stops. Right-click a row to switch between stop / go / stop and go / stop / go.</source>
        <translation>Verde: gli archi sono aperti (go); rosso: chiusi. Spostare il rettangolo al centro di una riga, o trascinarne i bordi, per impostare quando inizia e finisce. Clic destro su una riga per alternare tra stop / go / stop e go / stop / go.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="124"/>
        <source>Unit:</source>
        <translation>Unità:</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="134"/>
        <source>Name:</source>
        <translation>Nome:</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="148"/>
        <source>Start time:</source>
        <translation>Ora di inizio:</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="165"/>
        <source>Duration (seconds):</source>
        <translation>Durata (secondi):</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="188"/>
        <source>End time:</source>
        <translation>Ora di fine:</translation>
    </message>
</context>
<context>
    <name>TableEditor</name>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="41"/>
        <source>Add a row</source>
        <translation>Aggiungi una riga</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="48"/>
        <source>Remove the selected rows</source>
        <translation>Rimuovi le righe selezionate</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="55"/>
        <source>Add a column</source>
        <translation>Aggiungi una colonna</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="58"/>
        <source>+ col</source>
        <translation>+ col</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="65"/>
        <source>Remove the selected columns</source>
        <translation>Rimuovi le colonne selezionate</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="68"/>
        <source>- col</source>
        <translation>- col</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="88"/>
        <source>Import a csv file</source>
        <translation>Importa un file csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="95"/>
        <source>Export as a csv file</source>
        <translation>Esporta come file csv</translation>
    </message>
</context>
<context>
    <name>VideoSettings</name>
    <message>
        <location filename="../modules/results/video_settings.ui" line="14"/>
        <source>Video settings</source>
        <translation>Impostazioni del video</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="22"/>
        <source>Video speed (time steps per second):</source>
        <translation>Velocità del video (passi temporali al secondo):</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="29"/>
        <source>The map shows a new time step every 1 / video speed seconds</source>
        <translation>La mappa mostra un nuovo passo temporale ogni 1 / velocità del video secondi</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="45"/>
        <source>Start time:</source>
        <translation>Ora di inizio:</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="52"/>
        <source>The time label of the map shows the simulation time from this time (08:00:00: 08:00:00, 08:00:01...)</source>
        <translation>L'etichetta del tempo sulla mappa mostra il tempo di simulazione a partire da quest'ora (08:00:00: 08:00:00, 08:00:01...)</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="55"/>
        <source>HH:mm:ss</source>
        <translation>HH:mm:ss</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="62"/>
        <source>Time label position:</source>
        <translation>Posizione dell'etichetta del tempo:</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="69"/>
        <source>Position of the time label on the map</source>
        <translation>Posizione dell'etichetta del tempo sulla mappa</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="76"/>
        <source>Dots</source>
        <translation>Punti</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="79"/>
        <source>Dots moving along the links, beside the density colours: the flow, faster when it is free, nearly still in a jam (schematic: not the people or the vehicles)</source>
        <translation>Punti che si muovono lungo gli archi, accanto ai colori di densità: il flusso, più veloce quando è libero, quasi fermo in una coda (schematico: non sono le persone né i veicoli)</translation>
    </message>
</context>
</TS>

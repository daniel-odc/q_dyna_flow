<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1">
<context>
    <name>QDynaFlow</name>
    <message>
        <location filename="../edit_tools.py" line="216"/>
        <source>{count} added</source>
        <translation>{count} añadidos</translation>
    </message>
    <message>
        <location filename="../edit_tools.py" line="216"/>
        <source>{count} deleted</source>
        <translation>{count} eliminados</translation>
    </message>
    <message>
        <location filename="../edit_tools.py" line="216"/>
        <source>{count} modified</source>
        <translation>{count} modificados</translation>
    </message>
    <message>
        <location filename="../edit_tools.py" line="218"/>
        <source>no change</source>
        <translation>sin cambios</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="305"/>
        <source>{layer} not saved: {errors}</source>
        <translation>{layer} no guardada: {errors}</translation>
    </message>
    <message>
        <location filename="../engine/cells.py" line="62"/>
        <source>A path goes twice through the same cell (U-turn or loop).</source>
        <translation>Una ruta pasa dos veces por la misma celda (cambio de sentido o bucle).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="34"/>
        <source>The layer is in {layer_crs}, the project CRS is {crs}.</source>
        <translation>La capa está en {layer_crs}, el SRC del proyecto es {crs}.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="96"/>
        <source>no CRS</source>
        <translation>sin SRC</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="48"/>
        <source>The layer has no section.</source>
        <translation>La capa no tiene ningún tramo.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="57"/>
        <source>{count} features are not lines (fid: {ids}).</source>
        <translation>{count} entidades no son líneas (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="62"/>
        <source>{count} sections have several parts (fid: {ids}).</source>
        <translation>{count} tramos tienen varias partes (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="301"/>
        <source>Required field {field} not found.</source>
        <translation>Campo obligatorio {field} no encontrado.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="73"/>
        <source>{field}: {count} sections without a type (integer, {connector} = connector) (fid: {ids}).</source>
        <translation>{field}: {count} tramos sin tipo (entero, {connector} = conector) (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="80"/>
        <source>{field}: {count} sections without a positive value (fid: {ids}).</source>
        <translation>{field}: {count} tramos sin valor positivo (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="87"/>
        <source>Every section has a status ({field} not empty): they are all ignored, the network is empty. Empty the field of the sections to use them.</source>
        <translation>Todos los tramos tienen un estado ({field} no vacío): se ignoran todos, la red está vacía. Vacíe el campo de los tramos para usarlos.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="91"/>
        <source>{count} sections have a status ({field} not empty, e.g. &quot;closed&quot;): they are ignored by the simulation, as if they were not in the network (fid: {ids}). Empty the field to use them.</source>
        <translation>{count} tramos tienen un estado ({field} no vacío, p. ej. &quot;cerrado&quot;): la simulación los ignora, como si no estuvieran en la red (fid: {ids}). Vacíe el campo para usarlos.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="97"/>
        <source>No connector section (type {type}): the OD nodes are not connected.</source>
        <translation>Ningún tramo conector (tipo {type}): los nodos OD no están conectados.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="111"/>
        <source>The layer has no OD node.</source>
        <translation>La capa no tiene ningún nodo OD.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="115"/>
        <source>{count} features are not points.</source>
        <translation>{count} entidades no son puntos.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="118"/>
        <source>Field {field} (OD ids) not found.</source>
        <translation>Campo {field} (ids OD) no encontrado.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="123"/>
        <source>{count} OD nodes without OD id.</source>
        <translation>{count} nodos OD sin id OD.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="126"/>
        <source>{count} duplicated node IDs: {ids}.</source>
        <translation>{count} ids de nodo duplicados: {ids}.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="133"/>
        <source>{count} OD nodes are closer than the node tolerance ({tolerance:g} m) (OD ids: {ids}).</source>
        <translation>{count} nodos OD están más cerca que la tolerancia de nodos ({tolerance:g} m) (ids OD: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="223"/>
        <source>Origins</source>
        <translation>Orígenes</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="223"/>
        <source>Destinations</source>
        <translation>Destinos</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="184"/>
        <source>{what} not in the OD-node layer ({count}): {ids}</source>
        <translation>{what} que no están en la capa de nodos OD ({count}): {ids}</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="191"/>
        <source>{what} not connected to a connector section of the network ({count}): {ids}</source>
        <translation>{what} no conectados a un tramo conector de la red ({count}): {ids}</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="310"/>
        <source>{field}: {count} links without a value (fid: {ids}).</source>
        <translation>{field}: {count} enlaces sin valor (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="327"/>
        <source>{count} links connected to an OD node are not connectors (type {type}) (fid: {ids}).</source>
        <translation>{count} enlaces conectados a un nodo OD no son conectores (tipo {type}) (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="337"/>
        <source>{count} links have a flow rate the dynamic assignment cannot reach: their max density x free speed is less than twice their flow rate (cars: 1 / vehicle length x free speed). The model passes at most max density x free speed / 2 on them, and their densities alternate from a time step to the next (fid: {ids}).</source>
        <translation>{count} enlaces tienen un caudal que la asignación dinámica no puede alcanzar: su densidad máxima x velocidad libre es inferior al doble de su caudal (coches: 1 / longitud del vehículo x velocidad libre). El modelo deja pasar como máximo densidad máxima x velocidad libre / 2 por ellos, y sus densidades alternan de un paso de tiempo al siguiente (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="376"/>
        <source>{count} links are split for no reason: they meet at a vertex that is not a crossroad and their attributes do not change, so they could be one longer link (shorter links make a larger rounding error when they are split into cells) (fid: {ids}).</source>
        <translation>{count} enlaces están divididos sin motivo: se unen en un vértice que no es un cruce y sus atributos no cambian, por lo que podrían ser un solo enlace más largo (los enlaces más cortos producen un mayor error de redondeo al dividirse en celdas) (fid: {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="100"/>
        <source>Id</source>
        <translation>Id</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="101"/>
        <source>Identifier of the section</source>
        <translation>Identificador del tramo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>Name</source>
        <translation>Nombre</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="104"/>
        <source>Name of the section (used by the stop and go rules)</source>
        <translation>Nombre del tramo (usado por las reglas de stop and go)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="106"/>
        <source>Status</source>
        <translation>Estado</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="107"/>
        <source>Status: the section is ignored when it is set</source>
        <translation>Estado: el tramo se ignora cuando está definido</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="109"/>
        <source>Type</source>
        <translation>Tipo</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="110"/>
        <source>Type of link (0: connector between an OD node and the network)</source>
        <translation>Tipo de enlace (0: conector entre un nodo OD y la red)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="112"/>
        <source>Width</source>
        <translation>Anchura</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="113"/>
        <source>Width of the section</source>
        <translation>Anchura del tramo</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="115"/>
        <source>Lanes</source>
        <translation>Carriles</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="116"/>
        <source>Number of lanes</source>
        <translation>Número de carriles</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="163"/>
        <source>Max density</source>
        <translation>Densidad máx.</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="119"/>
        <source>Maximum density</source>
        <translation>Densidad máxima</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="121"/>
        <source>Flow rate 1 way</source>
        <translation>Caudal 1 sentido</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="122"/>
        <source>Maximum flow rate, flows in one direction</source>
        <translation>Caudal máximo, flujos en un solo sentido</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="124"/>
        <source>Flow rate 2 ways</source>
        <translation>Caudal 2 sentidos</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="125"/>
        <source>Maximum flow rate, flows in both directions</source>
        <translation>Caudal máximo, flujos en ambos sentidos</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="63"/>
        <source>Throughput</source>
        <translation>Capacidad</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="128"/>
        <source>Maximum throughput per lane</source>
        <translation>Capacidad máxima por carril</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="130"/>
        <source>Free speed</source>
        <translation>Velocidad libre</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="131"/>
        <source>Free speed (without congestion)</source>
        <translation>Velocidad libre (sin congestión)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="133"/>
        <source>Area</source>
        <translation>Superficie</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="134"/>
        <source>Area of the section (default: length x width)</source>
        <translation>Superficie del tramo (por defecto: longitud x anchura)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="136"/>
        <source>Initial population</source>
        <translation>Población inicial</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="137"/>
        <source>People or vehicles in the section at time 0</source>
        <translation>Personas o vehículos en el tramo en el instante 0</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="139"/>
        <source>One way</source>
        <translation>Sentido único</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="140"/>
        <source>One way: drawing direction only when it is set</source>
        <translation>Sentido único: solo en el sentido de digitalización cuando está definido</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="142"/>
        <source>Z start</source>
        <translation>Z inicio</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="143"/>
        <source>Altitude of the start of the section</source>
        <translation>Altitud del inicio del tramo</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="145"/>
        <source>Z end</source>
        <translation>Z fin</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="146"/>
        <source>Altitude of the end of the section</source>
        <translation>Altitud del final del tramo</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="148"/>
        <source>Static</source>
        <translation>Estática</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="149"/>
        <source>Static assignment, both directions</source>
        <translation>Asignación estática, ambos sentidos</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="151"/>
        <source>Static 1</source>
        <translation>Estática 1</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="152"/>
        <source>Static assignment, drawing direction</source>
        <translation>Asignación estática, sentido de digitalización</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="154"/>
        <source>Static 2</source>
        <translation>Estática 2</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="155"/>
        <source>Static assignment, opposite direction</source>
        <translation>Asignación estática, sentido opuesto</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="609"/>
        <source>Static clearance time</source>
        <translation>Tiempo de evacuación estático</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="158"/>
        <source>Time to clear the static assignment of the section at its flow rate capacity</source>
        <translation>Tiempo para evacuar la asignación estática del tramo a su caudal máximo</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="160"/>
        <source>OD id</source>
        <translation>Id OD</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="161"/>
        <source>Id of the OD node (ids of the OD matrix)</source>
        <translation>Id del nodo OD (ids de la matriz OD)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="229"/>
        <source>CSV files</source>
        <translation>Archivos CSV</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="230"/>
        <source>Excel 97-2003 files</source>
        <translation>Archivos Excel 97-2003</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="231"/>
        <source>Excel files</source>
        <translation>Archivos Excel</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="232"/>
        <source>dBase files</source>
        <translation>Archivos dBase</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="246"/>
        <source>pedestrians</source>
        <translation>peatones</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="246"/>
        <source>cars</source>
        <translation>coches</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="259"/>
        <source>Shortest path</source>
        <translation>Camino más corto</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="260"/>
        <source>Multi-paths</source>
        <translation>Multicamino</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="261"/>
        <source>Equilibrium</source>
        <translation>Equilibrio</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="264"/>
        <source>by travel time</source>
        <translation>por tiempo de viaje</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="264"/>
        <source>by distance</source>
        <translation>por distancia</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="270"/>
        <source>ASAP</source>
        <translation>Lo antes posible</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="271"/>
        <source>Uniform</source>
        <translation>Uniforme</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="272"/>
        <source>Exponential</source>
        <translation>Exponencial</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="273"/>
        <source>Gaussian</source>
        <translation>Gaussiano</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="278"/>
        <source>Hours</source>
        <translation>Horas</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="278"/>
        <source>Minutes</source>
        <translation>Minutos</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="279"/>
        <source>Seconds</source>
        <translation>Segundos</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>ppl</source>
        <translation>pers.</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>veh</source>
        <translation>veh.</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>lane</source>
        <translation>carril</translation>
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
        <translation>veh./km/carril</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="387"/>
        <source>veh/h/lane</source>
        <translation>veh./h/carril</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="401"/>
        <source>Connector</source>
        <translation>Conector</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="394"/>
        <source>Flat ground</source>
        <translation>Terreno llano</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="395"/>
        <source>Ramp</source>
        <translation>Rampa</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="396"/>
        <source>Stairs</source>
        <translation>Escaleras</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="397"/>
        <source>Escalator</source>
        <translation>Escalera mecánica</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="398"/>
        <source>Lift</source>
        <translation>Ascensor</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="402"/>
        <source>Local road</source>
        <translation>Vía local</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="403"/>
        <source>Urban road</source>
        <translation>Vía urbana</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="404"/>
        <source>Main road</source>
        <translation>Vía principal</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="405"/>
        <source>Highway</source>
        <translation>Autopista</translation>
    </message>
    <message>
        <location filename="../engine/demand.py" line="177"/>
        <source>Field {field} not found in the OD-node layer.</source>
        <translation>Campo {field} no encontrado en la capa de nodos OD.</translation>
    </message>
    <message>
        <location filename="../engine/demand.py" line="220"/>
        <source>The profile interval ({interval:.0f} s) is shorter than the time step.</source>
        <translation>El intervalo de los perfiles ({interval:.0f} s) es más corto que el paso de tiempo.</translation>
    </message>
    <message>
        <location filename="../engine/errors.py" line="18"/>
        <source>No route for OD pair(s): {pairs}</source>
        <translation>Sin ruta para los pares OD: {pairs}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="41"/>
        <source>Excel files cannot be read: {error}</source>
        <translation>No se pueden leer los archivos Excel: {error}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="64"/>
        <source>Unknown matrix file format: {extension} (formats: {formats}).</source>
        <translation>Formato de archivo de matriz desconocido: {extension} (formatos: {formats}).</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="67"/>
        <source>File not found: {path}</source>
        <translation>Archivo no encontrado: {path}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="103"/>
        <source>Column {number}</source>
        <translation>Columna {number}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="136"/>
        <source>The matrix file is empty.</source>
        <translation>El archivo de matriz está vacío.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="144"/>
        <source>Choose 3 different columns for the origins, destinations and volumes.</source>
        <translation>Elija 3 columnas diferentes para los orígenes, los destinos y los volúmenes.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="146"/>
        <source>The matrix file has only {count} columns.</source>
        <translation>El archivo de matriz solo tiene {count} columnas.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="187"/>
        <source>{what}: {count} values are not OD ids (integers): {values}</source>
        <translation>{what}: {count} valores no son ids OD (enteros): {values}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="197"/>
        <source>{count} volumes are not numbers: {values}</source>
        <translation>{count} volúmenes no son números: {values}</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="201"/>
        <source>{count} volumes are negative.</source>
        <translation>{count} volúmenes son negativos.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="220"/>
        <source>The matrix file has no OD pair.</source>
        <translation>El archivo de matriz no tiene ningún par OD.</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="221"/>
        <source>Destinations (first row)</source>
        <translation>Destinos (primera fila)</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="222"/>
        <source>Origins (first column)</source>
        <translation>Orígenes (primera columna)</translation>
    </message>
    <message>
        <location filename="../engine/matrix_files_import.py" line="226"/>
        <source>{what} given twice: {ids}</source>
        <translation>{what} indicados dos veces: {ids}</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="92"/>
        <source>The layers have different CRSs: {layers}.</source>
        <translation>Las capas tienen SRC diferentes: {layers}.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="96"/>
        <source>The layers are in {layers_crs}, the project CRS is {crs}.</source>
        <translation>Las capas están en {layers_crs}, el SRC del proyecto es {crs}.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="139"/>
        <source>Field {field} not found in the network layer.</source>
        <translation>Campo {field} no encontrado en la capa de red.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="142"/>
        <source>The network must contain single lines (a multi-part section was found).</source>
        <translation>La red debe contener líneas simples (se encontró un tramo multiparte).</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="157"/>
        <source>{field} must be an integer, {connector} or more, on every section (fid {section}).</source>
        <translation>{field} debe ser un entero, {connector} o más, en cada tramo (fid {section}).</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="164"/>
        <source>{field} must be positive on every section (fid {section}).</source>
        <translation>{field} debe ser positivo en cada tramo (fid {section}).</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="187"/>
        <source>{count} OD nodes are closer than the node tolerance ({tolerance:g} m), OD ids: {ids}.</source>
        <translation>{count} nodos OD están más cerca que la tolerancia de nodos ({tolerance:g} m), ids OD: {ids}.</translation>
    </message>
    <message>
        <location filename="../engine/profiles.py" line="58"/>
        <source>Unknown profile type: {kind} (types: {kinds}).</source>
        <translation>Tipo de perfil desconocido: {kind} (tipos: {kinds}).</translation>
    </message>
    <message>
        <location filename="../engine/profiles.py" line="76"/>
        <source>The duration and the time step of the profiles must be positive.</source>
        <translation>La duración y el paso de tiempo de los perfiles deben ser positivos.</translation>
    </message>
    <message>
        <location filename="../engine/profiles.py" line="78"/>
        <source>The time step of the profiles is longer than their duration.</source>
        <translation>El paso de tiempo de los perfiles es más largo que su duración.</translation>
    </message>
    <message>
        <location filename="../engine/profiles.py" line="81"/>
        <source>{count} intervals: {most} at most (longer time step or shorter duration).</source>
        <translation>{count} intervalos: {most} como máximo (paso de tiempo más largo o duración más corta).</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="116"/>
        <source>{folder} is not a QDynaFlow project ({file} not found).</source>
        <translation>{folder} no es un proyecto QDynaFlow ({file} no encontrado).</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="123"/>
        <source>Project {name}: CRS {crs}, from its layers.</source>
        <translation>Proyecto {name}: SRC {crs}, tomado de sus capas.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="354"/>
        <source>Scenario {name}: {error}</source>
        <translation>Escenario {name}: {error}</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="165"/>
        <source>&quot;{name}&quot; is not a valid layer name.</source>
        <translation>&quot;{name}&quot; no es un nombre de capa válido.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="167"/>
        <source>The layer {name} already exists in the project.</source>
        <translation>La capa {name} ya existe en el proyecto.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="307"/>
        <source>A scenario named &quot;{name}&quot; already exists.</source>
        <translation>Ya existe un escenario llamado &quot;{name}&quot;.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="310"/>
        <source>&quot;{name}&quot; is not a valid scenario name: it cannot be &quot;{reserved}&quot;, contain {characters} or end with a space or a dot.</source>
        <translation>&quot;{name}&quot; no es un nombre de escenario válido: no puede ser &quot;{reserved}&quot;, contener {characters} ni terminar en espacio o punto.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="381"/>
        <source>read the input files</source>
        <translation>leer los archivos de entrada</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="400"/>
        <source>write the results</source>
        <translation>escribir los resultados</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="401"/>
        <source>empty the results folder</source>
        <translation>vaciar la carpeta de resultados</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="403"/>
        <source>result tables</source>
        <translation>tablas de resultados</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="406"/>
        <source>write {kind}</source>
        <translation>escribir {kind}</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="434"/>
        <source>This version of GDAL cannot write Parquet files ({error}): the results are written as GeoPackage files.</source>
        <translation>Esta versión de GDAL no puede escribir archivos Parquet ({error}): los resultados se escriben como archivos GeoPackage.</translation>
    </message>
    <message>
        <location filename="../engine/route_algorithms.py" line="107"/>
        <source>The equilibrium route choice is not implemented yet: choose the shortest path or the multi-paths.</source>
        <translation>La elección de ruta por equilibrio aún no está implementada: elija el camino más corto o el multicamino.</translation>
    </message>
    <message>
        <location filename="../engine/route_algorithms.py" line="118"/>
        <source>Unknown route choice algorithm: {name} (algorithms: {names}).</source>
        <translation>Algoritmo de elección de ruta desconocido: {name} (algoritmos: {names}).</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="100"/>
        <source>{count} OD ids with demand are not in the OD-node layer: {ids}.</source>
        <translation>{count} ids OD con demanda no están en la capa de nodos OD: {ids}.</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="106"/>
        <source>paths search</source>
        <translation>búsqueda de caminos</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="437"/>
        <source>{count} OD pairs without route, {people:,.0f} people not assigned: {pairs}</source>
        <translation>{count} pares OD sin ruta, {people:,.0f} personas no asignadas: {pairs}</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="441"/>
        <source>{count} OD pairs with the same origin and destination, {people:,.0f} people not assigned: {pairs}</source>
        <translation>{count} pares OD con el mismo origen y destino, {people:,.0f} personas no asignadas: {pairs}</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="129"/>
        <source>static volumes</source>
        <translation>volúmenes estáticos</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="286"/>
        <source>Paths {paths} go back on the same section (check the manual paths).</source>
        <translation>Los caminos {paths} vuelven por el mismo tramo (revise los caminos manuales).</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="74"/>
        <source>Unknown scenario type &quot;{type}&quot; (types: {types}).</source>
        <translation>Tipo de escenario desconocido &quot;{type}&quot; (tipos: {types}).</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="209"/>
        <source>Scenario {name}: input files not read: {error}</source>
        <translation>Escenario {name}: archivos de entrada no leídos: {error}</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="228"/>
        <source>Scenario {name}: the network and OD-node layers are not defined.</source>
        <translation>Escenario {name}: las capas de red y de nodos OD no están definidas.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="247"/>
        <source>route choice</source>
        <translation>elección de ruta</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="397"/>
        <source>Profile {profile} is not in the profile list.</source>
        <translation>El perfil {profile} no está en la lista de perfiles.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="400"/>
        <source>time settings</source>
        <translation>parámetros de tiempo</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="404"/>
        <source>dynamic assignment</source>
        <translation>asignación dinámica</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="405"/>
        <source>cells</source>
        <translation>celdas</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="409"/>
        <source>demand profiles</source>
        <translation>perfiles de demanda</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="415"/>
        <source>simulation</source>
        <translation>simulación</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="423"/>
        <source>{name}: the network is not empty after {time:.0f} s (the congestion lasts longer than estimated): max simulation time raised to {longer:.0f} s.</source>
        <translation>{name}: la red no está vacía después de {time:.0f} s (la congestión dura más de lo estimado): tiempo máximo de simulación aumentado a {longer:.0f} s.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="428"/>
        <source>{name}: clearance time {time:.0f} s</source>
        <translation>{name}: tiempo de evacuación {time:.0f} s</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="453"/>
        <source>The network is gridlocked at {time:.0f} s (the vehicles block each other and cannot move any more): the dynamic assignment stopped.</source>
        <translation>La red está bloqueada a los {time:.0f} s (los vehículos se bloquean entre sí y ya no pueden moverse): la asignación dinámica se detuvo.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="456"/>
        <source>The network is blocked by opposite flows at {time:.0f} s: the dynamic assignment stopped.</source>
        <translation>La red está bloqueada por flujos opuestos a los {time:.0f} s: la asignación dinámica se detuvo.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="469"/>
        <source>Blocked sections (fid): {sections}.</source>
        <translation>Tramos bloqueados (fid): {sections}.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="471"/>
        <source>{count:,.0f} veh</source>
        <translation>{count:,.0f} veh.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="471"/>
        <source>{count:,.0f} people</source>
        <translation>{count:,.0f} personas</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="473"/>
        <source>OD pairs of the vehicles stuck there: {pairs}.</source>
        <translation>Pares OD de los vehículos atascados allí: {pairs}.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="473"/>
        <source>OD pairs of the people stuck there: {pairs}.</source>
        <translation>Pares OD de las personas atascadas allí: {pairs}.</translation>
    </message>
    <message>
        <location filename="../engine/simulation.py" line="122"/>
        <source>{people:.0f} people are still in the network at the end of the simulation: increase the simulation time.</source>
        <translation>{people:.0f} personas siguen en la red al final de la simulación: aumente el tiempo de simulación.</translation>
    </message>
    <message>
        <location filename="../engine/time_settings.py" line="156"/>
        <source>automatic max simulation time {time:.0f} s = (static clearance {clearance:.0f} s + longest travel {travel:.0f} s + last entry {entries:.0f} s) x {ratio:g}</source>
        <translation>tiempo máximo de simulación automático {time:.0f} s = (evacuación estática {clearance:.0f} s + viaje más largo {travel:.0f} s + última entrada {entries:.0f} s) x {ratio:g}</translation>
    </message>
    <message>
        <location filename="../engine/time_settings.py" line="161"/>
        <source>automatic time step {step:g} s (shortest section {shortest:.1f} s, rounding error of the sections {error:.1%}, {cells:,.0f} cells x {steps:,.0f} steps){budget}</source>
        <translation>paso de tiempo automático {step:g} s (tramo más corto {shortest:.1f} s, error de redondeo de los tramos {error:.1%}, {cells:,.0f} celdas x {steps:,.0f} pasos){budget}</translation>
    </message>
    <message>
        <location filename="../engine/time_settings.py" line="161"/>
        <source>(larger than the accuracy needs: the cells x steps would be above {budget:,.0f})</source>
        <translation>(mayor de lo que requiere la precisión: las celdas x pasos superarían {budget:,.0f})</translation>
    </message>
    <message>
        <location filename="../engine/time_settings.py" line="161"/>
        <source>(above the budget of {budget:,.0f} cells x steps: the network is large for its short sections)</source>
        <translation>(por encima del presupuesto de {budget:,.0f} celdas x pasos: la red es grande para sus tramos cortos)</translation>
    </message>
    <message>
        <location filename="../help_dialog.py" line="71"/>
        <source>No help found for &quot;{topic}&quot; (docs/help/{topic}.md).</source>
        <translation>No se encontró ayuda para &quot;{topic}&quot; (docs/help/{topic}.md).</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="129"/>
        <source>Help</source>
        <translation>Ayuda</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="64"/>
        <source>Checks: {errors} error(s), {warnings} warning(s)</source>
        <translation>Comprobaciones: {errors} error(es), {warnings} advertencia(s)</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="64"/>
        <source>Checks: no issue found</source>
        <translation>Comprobaciones: ningún problema encontrado</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="67"/>
        <source>Error: {message}</source>
        <translation>Error: {message}</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="67"/>
        <source>Warning: {message}</source>
        <translation>Advertencia: {message}</translation>
    </message>
    <message>
        <location filename="../issues_panel.py" line="68"/>
        <source>Info: {message}</source>
        <translation>Información: {message}</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/curves_widgets.py" line="85"/>
        <source>No curve.</source>
        <translation>Sin curva.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/curves_widgets.py" line="107"/>
        <source>Density ({unit})</source>
        <translation>Densidad ({unit})</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/curves_widgets.py" line="70"/>
        <source>Share of the free speed</source>
        <translation>Proporción de la velocidad libre</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="304"/>
        <source>Factor on speed and flow</source>
        <translation>Factor sobre velocidad y caudal</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/curves_widgets.py" line="112"/>
        <source>Opposite flows</source>
        <translation>Flujos opuestos</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="34"/>
        <source>Share of the free speed kept as a function of the static density (rows, {unit}), one column per section type. Types without curve keep their speed.</source>
        <translation>Proporción de la velocidad libre conservada en función de la densidad estática (filas, {unit}), una columna por tipo de tramo. Los tipos sin curva conservan su velocidad.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="36"/>
        <source>Factor applied to the flow and the speed as a function of the density (rows, {unit}) and of the share of the people walking the other way (columns, %: 0 = one direction only, 50 = as many people each way). Used with &quot;Speeds and flow rates depending on the density&quot; (Run tab, dynamic settings).</source>
        <translation>Factor aplicado al caudal y a la velocidad en función de la densidad (filas, {unit}) y de la proporción de personas que caminan en sentido contrario (columnas, %: 0 = un solo sentido, 50 = tantas personas en cada sentido). Se usa con &quot;Velocidades y caudales según la densidad&quot; (pestaña Cálculo, parámetros dinámicos).</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="41"/>
        <source>Factor applied to the flow and the speed as a function of the density (rows, {unit}), one column per road type. The links are one way: no opposite flow. Used with &quot;Speeds and flow rates depending on the density&quot; (Run tab, dynamic settings).</source>
        <translation>Factor aplicado al caudal y a la velocidad en función de la densidad (filas, {unit}), una columna por tipo de vía. Los enlaces son de sentido único: sin flujo opuesto. Se usa con &quot;Velocidades y caudales según la densidad&quot; (pestaña Cálculo, parámetros dinámicos).</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.py" line="230"/>
        <source>Import a csv file</source>
        <translation>Importar un archivo csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="353"/>
        <source>{path} not read: {error}</source>
        <translation>{path} no leído: {error}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="58"/>
        <source>Static behaviour</source>
        <translation>Comportamiento estático</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="320"/>
        <source>No default curves for this scenario type.</source>
        <translation>No hay curvas por defecto para este tipo de escenario.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="322"/>
        <source>Replace the curves with the default ones?</source>
        <translation>¿Reemplazar las curvas por las de por defecto?</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="335"/>
        <source>{count} curves imported.</source>
        <translation>{count} curvas importadas.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="362"/>
        <source>No curve to export.</source>
        <translation>Ninguna curva que exportar.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.py" line="238"/>
        <source>Export as a csv file</source>
        <translation>Exportar como archivo csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="192"/>
        <source>Section types of the network without curve (their speed is not reduced): {types}.</source>
        <translation>Tipos de tramo de la red sin curva (su velocidad no se reduce): {types}.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="421"/>
        <source>density \ type</source>
        <translation>densidad \ tipo</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="59"/>
        <source>Dynamic behaviour</source>
        <translation>Comportamiento dinámico</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="269"/>
        <source>A curve needs two densities (rows) and two shares of opposite flow (columns): not applied.</source>
        <translation>Una curva necesita dos densidades (filas) y dos proporciones de flujo opuesto (columnas): no aplicada.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="279"/>
        <source>A curve needs two densities (rows): not applied.</source>
        <translation>Una curva necesita dos densidades (filas): no aplicada.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="287"/>
        <source>Curve not applied: {error}</source>
        <translation>Curva no aplicada: {error}</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="296"/>
        <source>density \ opposite flows (%)</source>
        <translation>densidad \ flujos opuestos (%)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="312"/>
        <source>Section types of the network without curve (constant speed and flow rate): {types}.</source>
        <translation>Tipos de tramo de la red sin curva (velocidad y caudal constantes): {types}.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="337"/>
        <source>Import csv files</source>
        <translation>Importar archivos csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="343"/>
        <source>Flow / density curve</source>
        <translation>Curva caudal / densidad</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="343"/>
        <source>Section type (TYPE field):</source>
        <translation>Tipo de tramo (campo TYPE):</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="347"/>
        <source>{path}: section type not found (name the file flow_density_type_&lt;type&gt;.csv).</source>
        <translation>{path}: tipo de tramo no encontrado (nombre el archivo flow_density_type_&lt;type&gt;.csv).</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="358"/>
        <source>Curves of the section types {types} imported.</source>
        <translation>Curvas de los tipos de tramo {types} importadas.</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab.py" line="401"/>
        <source>No curve for this section type: use Default or Import.</source>
        <translation>Sin curva para este tipo de tramo: use Por defecto o Importar.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="386"/>
        <source>{count} cells copied.</source>
        <translation>{count} celdas copiadas.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="415"/>
        <source>{count} cells pasted.</source>
        <translation>{count} celdas pegadas.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="39"/>
        <source>Matrix files</source>
        <translation>Archivos de matriz</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="74"/>
        <source>OD id {id} not found.</source>
        <translation>Id OD {id} no encontrado.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="81"/>
        <source>&quot;{text}&quot; is not an OD id or a range of OD ids (e.g. 12, 20-35).</source>
        <translation>&quot;{text}&quot; no es un id OD ni un rango de ids OD (p. ej. 12, 20-35).</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="86"/>
        <source>No OD id found in {text}.</source>
        <translation>Ningún id OD encontrado en {text}.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="138"/>
        <source>OD matrix</source>
        <translation>Matriz OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="174"/>
        <source>Warnings on the OD nodes ({count})</source>
        <translation>Advertencias sobre los nodos OD ({count})</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="241"/>
        <source>Total</source>
        <translation>Total</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="242"/>
        <source>Total attracted by each destination</source>
        <translation>Total atraído por cada destino</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="243"/>
        <source>Total emitted by each origin</source>
        <translation>Total emitido por cada origen</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="263"/>
        <source>Total of the matrix</source>
        <translation>Total de la matriz</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="278"/>
        <source>Total decreased</source>
        <translation>Total disminuido</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="278"/>
        <source>Total increased</source>
        <translation>Total aumentado</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="278"/>
        <source>Edit the total to scale the cells of the row or column</source>
        <translation>Edite el total para escalar las celdas de la fila o columna</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="289"/>
        <source>Total emitted: {total} {unit}</source>
        <translation>Total emitido: {total} {unit}</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="132"/>
        <source>Large matrix ({origins} origins x {destinations} destinations): {rows} origins and {columns} destinations shown.</source>
        <translation>Matriz grande ({origins} orígenes x {destinations} destinos): se muestran {rows} orígenes y {columns} destinos.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="311"/>
        <source>&quot;{text}&quot; is not a positive number.</source>
        <translation>&quot;{text}&quot; no es un número positivo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="343"/>
        <source>Zoom to centroid</source>
        <translation>Zoom al centroide</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="346"/>
        <source>Add row</source>
        <translation>Añadir fila</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="348"/>
        <source>Add column</source>
        <translation>Añadir columna</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="350"/>
        <source>Delete row {id}</source>
        <translation>Eliminar fila {id}</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="350"/>
        <source>Delete column {id}</source>
        <translation>Eliminar columna {id}</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="365"/>
        <source>OD id of the new origin (row):</source>
        <translation>Id OD del nuevo origen (fila):</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="365"/>
        <source>OD id of the new destination (column):</source>
        <translation>Id OD del nuevo destino (columna):</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="371"/>
        <source>OD id {id} is already in the matrix.</source>
        <translation>El id OD {id} ya está en la matriz.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="378"/>
        <source>Row {id} added.</source>
        <translation>Fila {id} añadida.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="378"/>
        <source>Column {id} added.</source>
        <translation>Columna {id} añadida.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="383"/>
        <source>Delete the row of origin {id} (total {total})?</source>
        <translation>¿Eliminar la fila del origen {id} (total {total})?</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="383"/>
        <source>Delete the column of destination {id} (total {total})?</source>
        <translation>¿Eliminar la columna del destino {id} (total {total})?</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="395"/>
        <source>Row {id} deleted.</source>
        <translation>Fila {id} eliminada.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="395"/>
        <source>Column {id} deleted.</source>
        <translation>Columna {id} eliminada.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="420"/>
        <source>Restore the matrix saved before the last change ({count} previous versions kept, {most} at most, during the session)</source>
        <translation>Restaurar la matriz guardada antes del último cambio ({count} versiones anteriores conservadas, {most} como máximo, durante la sesión)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="437"/>
        <source>Previous matrix restored ({origins} origins x {destinations} destinations).</source>
        <translation>Matriz anterior restaurada ({origins} orígenes x {destinations} destinos).</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="451"/>
        <source>Import matrix file</source>
        <translation>Importar archivo de matriz</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="455"/>
        <source>Reading the file...</source>
        <translation>Leyendo el archivo...</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="472"/>
        <source>Matrix not imported: {error}</source>
        <translation>Matriz no importada: {error}</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="463"/>
        <source>Replace the current matrix ({origins} origins x {destinations} destinations)?</source>
        <translation>¿Reemplazar la matriz actual ({origins} orígenes x {destinations} destinos)?</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="468"/>
        <source>Importing the matrix...</source>
        <translation>Importando la matriz...</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="478"/>
        <source>{origins} origins x {destinations} destinations imported.</source>
        <translation>{origins} orígenes x {destinations} destinos importados.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.py" line="534"/>
        <source>Not pasted: &quot;{text}&quot; is not a positive number.</source>
        <translation>No pegado: &quot;{text}&quot; no es un número positivo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import_dialog.py" line="56"/>
        <source>{file}: {rows} rows x {columns} columns</source>
        <translation>{file}: {rows} filas x {columns} columnas</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import_dialog.py" line="83"/>
        <source>First rows of the file: origins (rows) to destinations (columns)</source>
        <translation>Primeras filas del archivo: orígenes (filas) hacia destinos (columnas)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import_dialog.py" line="89"/>
        <source>First rows of the file:</source>
        <translation>Primeras filas del archivo:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import_dialog.py" line="112"/>
        <source>Choose 3 different fields.</source>
        <translation>Elija 3 campos diferentes.</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="57"/>
        <source>Profile followed by each OD pair (origins in rows, destinations in columns).</source>
        <translation>Perfil seguido por cada par OD (orígenes en filas, destinos en columnas).</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="70"/>
        <source>OD profiles</source>
        <translation>Perfiles OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="164"/>
        <source>Profile {id} is not defined (Profiles tab).</source>
        <translation>El perfil {id} no está definido (pestaña Perfiles).</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="183"/>
        <source>&quot;{text}&quot; is not a profile id (0, 1, 2...).</source>
        <translation>&quot;{text}&quot; no es un id de perfil (0, 1, 2...).</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="226"/>
        <source>Not pasted: &quot;{text}&quot; is not a profile id (0, 1, 2...).</source>
        <translation>No pegado: &quot;{text}&quot; no es un id de perfil (0, 1, 2...).</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="259"/>
        <source>Apply profile to all destinations...</source>
        <translation>Aplicar perfil a todos los destinos...</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="259"/>
        <source>Apply profile to all origins...</source>
        <translation>Aplicar perfil a todos los orígenes...</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="267"/>
        <source>Profile for all the destinations of origin {id}:</source>
        <translation>Perfil para todos los destinos del origen {id}:</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="268"/>
        <source>Profile for all the origins of destination {id}:</source>
        <translation>Perfil para todos los orígenes del destino {id}:</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="269"/>
        <source>Apply profile</source>
        <translation>Aplicar perfil</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="279"/>
        <source>Profile {profile} applied to {count} OD pairs.</source>
        <translation>Perfil {profile} aplicado a {count} pares OD.</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="298"/>
        <source>Restore the OD profiles saved before the last change ({count} previous versions kept, {most} at most, during the session)</source>
        <translation>Restaurar los perfiles OD guardados antes del último cambio ({count} versiones anteriores conservadas, {most} como máximo, durante la sesión)</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.py" line="310"/>
        <source>Previous OD profiles restored.</source>
        <translation>Perfiles OD anteriores restaurados.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="63"/>
        <source>Profiles used in the OD profiles but not defined: {ids}</source>
        <translation>Perfiles usados en los perfiles OD pero no definidos: {ids}</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="66"/>
        <source>Profiles defined but used by no OD pair: {ids}</source>
        <translation>Perfiles definidos pero no usados por ningún par OD: {ids}</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="120"/>
        <source>Profiles</source>
        <translation>Perfiles</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="138"/>
        <source>No scenario selected.</source>
        <translation>Ningún escenario seleccionado.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="149"/>
        <source>Profile 0 is the ASAP profile: one was inserted, the other profiles moved to 1, 2... (OD profiles updated).</source>
        <translation>El perfil 0 es el perfil lo antes posible: se insertó uno, los demás perfiles pasaron a 1, 2... (perfiles OD actualizados).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="268"/>
        <source>Arrivals over</source>
        <translation>Llegadas durante</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="268"/>
        <source>Departures over</source>
        <translation>Salidas durante</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="212"/>
        <source>Sum</source>
        <translation>Suma</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="204"/>
        <source>Sum of the profile: 100 % expected</source>
        <translation>Suma del perfil: se espera 100 %</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="205"/>
        <source>Profile 0: ASAP (the whole demand at the start), not editable</source>
        <translation>Perfil 0: lo antes posible (toda la demanda al inicio), no editable</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="218"/>
        <source>Profile / {unit} (start of each interval). Values in % (20 = 20 %), 100 % per profile.</source>
        <translation>Perfil / {unit} (inicio de cada intervalo). Valores en % (20 = 20 %), 100 % por perfil.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="247"/>
        <source>Time ({unit})</source>
        <translation>Tiempo ({unit})</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Profile</source>
        <translation>Perfil</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="254"/>
        <source>Add a profile to see it here (profile 0: ASAP).</source>
        <translation>Añada un perfil para verlo aquí (perfil 0: lo antes posible).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="293"/>
        <source>The time step of the profiles is shorter than the time step of the simulation ({step:g} s).</source>
        <translation>El paso de tiempo de los perfiles es más corto que el paso de tiempo de la simulación ({step:g} s).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="293"/>
        <source>{count} intervals: profiles resampled.</source>
        <translation>{count} intervalos: perfiles remuestreados.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="309"/>
        <source>&quot;{text}&quot; is not a positive share or percentage.</source>
        <translation>&quot;{text}&quot; no es una proporción o un porcentaje positivo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="331"/>
        <source>Profile {id} ({type}) added.</source>
        <translation>Perfil {id} ({type}) añadido.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="342"/>
        <source>Set to 100 %</source>
        <translation>Ajustar a 100 %</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="112"/>
        <source>Move up</source>
        <translation>Subir</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="113"/>
        <source>Move down</source>
        <translation>Bajar</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="348"/>
        <source>Delete profile</source>
        <translation>Eliminar perfil</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="356"/>
        <source>Profile {id} is empty: nothing to scale.</source>
        <translation>El perfil {id} está vacío: nada que escalar.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="360"/>
        <source>Profile {id} set to 100 % (from {total}).</source>
        <translation>Perfil {id} ajustado a 100 % (desde {total}).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="407"/>
        <source>Not pasted: &quot;{text}&quot; is not a positive percentage.</source>
        <translation>No pegado: &quot;{text}&quot; no es un porcentaje positivo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="434"/>
        <source>Profile {old} is now profile {new} (OD profiles updated).</source>
        <translation>El perfil {old} es ahora el perfil {new} (perfiles OD actualizados).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="442"/>
        <source>Delete profile {id}?</source>
        <translation>¿Eliminar el perfil {id}?</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="444"/>
        <source>{count} OD pairs follow it: they will follow profile 0 (ASAP).</source>
        <translation>{count} pares OD lo siguen: seguirán el perfil 0 (lo antes posible).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="446"/>
        <source>The next profiles move up by one (OD profiles updated).</source>
        <translation>Los perfiles siguientes suben una posición (perfiles OD actualizados).</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.py" line="451"/>
        <source>Profile {id} deleted.</source>
        <translation>Perfil {id} eliminado.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="313"/>
        <source>The OD-node layer of the scenario is not found.</source>
        <translation>No se encuentra la capa de nodos OD del escenario.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="138"/>
        <source>Field {field} (OD ids) not found in {layer}.</source>
        <translation>Campo {field} (ids OD) no encontrado en {layer}.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="145"/>
        <source>The matrix has no volume: no OD node shown.</source>
        <translation>La matriz no tiene volumen: no se muestra ningún nodo OD.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="146"/>
        <source>No OD id of {layer} is in the matrix: no OD node shown.</source>
        <translation>Ningún id OD de {layer} está en la matriz: no se muestra ningún nodo OD.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="148"/>
        <source>The OD nodes of the matrix have no volume: none shown.</source>
        <translation>Los nodos OD de la matriz no tienen volumen: no se muestra ninguno.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="186"/>
        <source>The profiles of the forced routes follow the OD profiles.</source>
        <translation>Los perfiles de las rutas forzadas siguen los perfiles OD.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="205"/>
        <source>The OD-node layer of the scenario is not defined or cannot be read (Scenario tab).</source>
        <translation>La capa de nodos OD del escenario no está definida o no se puede leer (pestaña Escenario).</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="216"/>
        <source>The OD-node layer has no OD node.</source>
        <translation>La capa de nodos OD no tiene ningún nodo OD.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="223"/>
        <source>Matrix of {count} OD nodes created.</source>
        <translation>Matriz de {count} nodos OD creada.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="246"/>
        <source>Layer {layer} not read for the demand checks: {error}</source>
        <translation>Capa {layer} no leída para las comprobaciones de la demanda: {error}</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="259"/>
        <source>The OD-node layer of the scenario is not defined or cannot be read: origins and destinations not checked.</source>
        <translation>La capa de nodos OD del escenario no está definida o no se puede leer: orígenes y destinos no comprobados.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="279"/>
        <source>OD node {id} not found in {layer}.</source>
        <translation>Nodo OD {id} no encontrado en {layer}.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="307"/>
        <source>{layer} cannot be edited.</source>
        <translation>{layer} no se puede editar.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="322"/>
        <source>Give up the {count} change(s) not saved?</source>
        <translation>¿Descartar los {count} cambio(s) no guardados?</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="360"/>
        <source>Left click on the map to add a node.</source>
        <translation>Clic izquierdo en el mapa para añadir un nodo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="374"/>
        <source>The node could not be added.</source>
        <translation>No se pudo añadir el nodo.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="383"/>
        <source>Node added ({count} not saved yet).</source>
        <translation>Nodo añadido ({count} aún sin guardar).</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="382"/>
        <source>No edition in progress.</source>
        <translation>Ninguna edición en curso.</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="402"/>
        <source>Saving the OD nodes...</source>
        <translation>Guardando los nodos OD...</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="414"/>
        <source>{count} nodes added.</source>
        <translation>{count} nodos añadidos.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="405"/>
        <source>Editing {layer}: {changes}</source>
        <translation>Editando {layer}: {changes}</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab.py" line="444"/>
        <source>⚠ {count} OD node(s) not connected to a connector section of the network: {ids}</source>
        <translation>⚠ {count} nodo(s) OD no conectados a un tramo conector de la red: {ids}</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="681"/>
        <source>Edition of {layer} stopped: {count} change(s) not saved.</source>
        <translation>Edición de {layer} detenida: {count} cambio(s) no guardados.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="153"/>
        <source>Scenario {name}: layer {layer} not found.</source>
        <translation>Escenario {name}: capa {layer} no encontrada.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="640"/>
        <source>The network layer of the scenario is not found.</source>
        <translation>No se encuentra la capa de red del escenario.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="226"/>
        <source>Load the network of the scenario (&quot;Zoom to current network&quot;) and select links on the map.</source>
        <translation>Cargue la red del escenario (&quot;Zoom a la red actual&quot;) y seleccione enlaces en el mapa.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="236"/>
        <source>The selection is on another layer ({layer}): select links of the network of the scenario ({network}).</source>
        <translation>La selección está en otra capa ({layer}): seleccione enlaces de la red del escenario ({network}).</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="114"/>
        <source>No link selected in the network of the scenario ({network}).</source>
        <translation>Ningún enlace seleccionado en la red del escenario ({network}).</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="263"/>
        <source>No value to write: fill at least one cell.</source>
        <translation>Ningún valor que escribir: rellene al menos una celda.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="267"/>
        <source>Update {count} selected links of {network} with these values?</source>
        <translation>¿Actualizar {count} enlaces seleccionados de {network} con estos valores?</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="273"/>
        <source>Writing the properties...</source>
        <translation>Escribiendo las propiedades...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="278"/>
        <source>{count} links updated.</source>
        <translation>{count} enlaces actualizados.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="340"/>
        <source>Left click on the map for each vertex of the link, right click for the last one.</source>
        <translation>Clic izquierdo en el mapa para cada vértice del enlace, clic derecho para el último.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="373"/>
        <source>The link could not be added.</source>
        <translation>No se pudo añadir el enlace.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="377"/>
        <source>Link added ({count} not saved yet).</source>
        <translation>Enlace añadido ({count} aún sin guardar).</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="385"/>
        <source>Saving the network...</source>
        <translation>Guardando la red...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="392"/>
        <source>{count} links added.</source>
        <translation>{count} enlaces añadidos.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="414"/>
        <source>Add a link in the opposite direction (same attributes, vertices reversed) for each of the {count} selected links of {network}?</source>
        <translation>¿Añadir un enlace en sentido opuesto (mismos atributos, vértices invertidos) para cada uno de los {count} enlaces seleccionados de {network}?</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="419"/>
        <source>Adding the opposite links...</source>
        <translation>Añadiendo los enlaces opuestos...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="424"/>
        <source>{count} opposite links added.</source>
        <translation>{count} enlaces opuestos añadidos.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="426"/>
        <source>{count} selected links already had their opposite.</source>
        <translation>{count} enlaces seleccionados ya tenían su opuesto.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="441"/>
        <source>Link type {code}</source>
        <translation>Tipo de enlace {code}</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="491"/>
        <source>Set default for missing values</source>
        <translation>Poner valores por defecto en los valores faltantes</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="496"/>
        <source>Set default for missing values ({count} links with missing values on mandatory fields)</source>
        <translation>Poner valores por defecto en los valores faltantes ({count} enlaces con valores faltantes en campos obligatorios)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="498"/>
        <source>Mandatory fields: {fields} (links ignored by their status left out)</source>
        <translation>Campos obligatorios: {fields} (excluidos los enlaces ignorados por su estado)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="501"/>
        <source>Setting the missing values...</source>
        <translation>Rellenando los valores faltantes...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="505"/>
        <source>Load the network of the scenario (&quot;Zoom to current network&quot;).</source>
        <translation>Cargue la red del escenario (&quot;Zoom a la red actual&quot;).</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="515"/>
        <source>{count} missing values set.</source>
        <translation>{count} valores faltantes rellenados.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="517"/>
        <source>{count} links without a known type: not changed.</source>
        <translation>{count} enlaces sin tipo conocido: sin cambios.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="534"/>
        <source>Raw style</source>
        <translation>Estilo básico</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="535"/>
        <source>Base style of the network</source>
        <translation>Estilo base de la red</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="537"/>
        <source>Links to check</source>
        <translation>Enlaces por revisar</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="538"/>
        <source>Links with errors in red, with warnings in orange (last network check)</source>
        <translation>Enlaces con errores en rojo, con advertencias en naranja (última comprobación de la red)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="561"/>
        <source>Errors</source>
        <translation>Errores</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="561"/>
        <source>Warnings</source>
        <translation>Advertencias</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="561"/>
        <source>Other links</source>
        <translation>Otros enlaces</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="573"/>
        <source>No value of {field} in the network.</source>
        <translation>Ningún valor de {field} en la red.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="643"/>
        <source>The changes not saved are not checked: save the links first.</source>
        <translation>Los cambios no guardados no se comprueban: guarde primero los enlaces.</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="645"/>
        <source>Checking the network...</source>
        <translation>Comprobando la red...</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="648"/>
        <source>The network could not be checked: {error}</source>
        <translation>No se pudo comprobar la red: {error}</translation>
    </message>
    <message>
        <location filename="../modules/network/tab.py" line="659"/>
        <source>Network checked: {errors} error(s), {warnings} warning(s).</source>
        <translation>Red comprobada: {errors} error(es), {warnings} advertencia(s).</translation>
    </message>
    <message>
        <location filename="../modules/project/tab.py" line="63"/>
        <source>Folder of the new project (empty folder)</source>
        <translation>Carpeta del nuevo proyecto (carpeta vacía)</translation>
    </message>
    <message>
        <location filename="../modules/project/tab.py" line="70"/>
        <source>Select the CRS and the folder of the project.</source>
        <translation>Seleccione el SRC y la carpeta del proyecto.</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="152"/>
        <source>No project open: create or open one (Project tab).</source>
        <translation>Ningún proyecto abierto: cree o abra uno (pestaña Proyecto).</translation>
    </message>
    <message>
        <location filename="../modules/project/tab.py" line="109"/>
        <source>{count} scenario(s). Select a scenario in the list to edit it.</source>
        <translation>{count} escenario(s). Seleccione un escenario en la lista para editarlo.</translation>
    </message>
    <message>
        <location filename="../modules/results/results_widgets.py" line="168"/>
        <source>Select cells on the map.</source>
        <translation>Seleccione celdas en el mapa.</translation>
    </message>
    <message>
        <location filename="../modules/results/results_widgets.py" line="202"/>
        <source>Time</source>
        <translation>Tiempo</translation>
    </message>
    <message>
        <location filename="../modules/results/results_widgets.py" line="215"/>
        <source>{count} cells selected: the first {shown} plotted</source>
        <translation>{count} celdas seleccionadas: se representan las {shown} primeras</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Density</source>
        <translation>Densidad</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Queue</source>
        <translation>Cola</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Population</source>
        <translation>Población</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Population, direction 1</source>
        <translation>Población, sentido 1</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Population, direction 2</source>
        <translation>Población, sentido 2</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Flow rate</source>
        <translation>Caudal</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Flow rate, direction 1</source>
        <translation>Caudal, sentido 1</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Flow rate, direction 2</source>
        <translation>Caudal, sentido 2</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Speed</source>
        <translation>Velocidad</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Speed, direction 1</source>
        <translation>Velocidad, sentido 1</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="42"/>
        <source>Speed, direction 2</source>
        <translation>Velocidad, sentido 2</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="63"/>
        <source>Throughput, direction 1</source>
        <translation>Capacidad, sentido 1</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="64"/>
        <source>Throughput, direction 2</source>
        <translation>Capacidad, sentido 2</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="127"/>
        <source>Static outputs</source>
        <translation>Resultados estáticos</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="127"/>
        <source>Help on the static outputs</source>
        <translation>Ayuda sobre los resultados estáticos</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="129"/>
        <source>Dynamic outputs</source>
        <translation>Resultados dinámicos</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="129"/>
        <source>Help on the dynamic outputs</source>
        <translation>Ayuda sobre los resultados dinámicos</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="205"/>
        <source>{name} - {kind}</source>
        <translation>{name} - {kind}</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="222"/>
        <source>static</source>
        <translation>estático</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="222"/>
        <source>OD pair routes</source>
        <translation>rutas del par OD</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="222"/>
        <source>dynamic</source>
        <translation>dinámico</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="243"/>
        <source>No results to zoom to: run the scenario first.</source>
        <translation>Ningún resultado al que hacer zoom: ejecute primero el escenario.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="261"/>
        <source>Dynamic results not read: {error}</source>
        <translation>Resultados dinámicos no leídos: {error}</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="286"/>
        <source>{name} - video</source>
        <translation>{name} - vídeo</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="419"/>
        <source>No dynamic results to play: run the dynamic assignment first.</source>
        <translation>Ningún resultado dinámico que reproducir: ejecute primero la asignación dinámica.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="520"/>
        <source>no unit</source>
        <translation>sin unidad</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="527"/>
        <source>Run the dynamic assignment to plot its outputs.</source>
        <translation>Ejecute la asignación dinámica para representar sus resultados.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="531"/>
        <source>Tick an output.</source>
        <translation>Marque un resultado.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="533"/>
        <source>Select cells on the map (show an output of the Aggregated tab or the video).</source>
        <translation>Seleccione celdas en el mapa (muestre un resultado de la pestaña Agregado o el vídeo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="551"/>
        <source>The result layer of the scenario is not found: run the scenario.</source>
        <translation>No se encuentra la capa de resultados del escenario: ejecute el escenario.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="563"/>
        <source>Layer {layer} shown.</source>
        <translation>Capa {layer} mostrada.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="608"/>
        <source>Static assignment</source>
        <translation>Asignación estática</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="608"/>
        <source>Static per direction</source>
        <translation>Estática por sentido</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="60"/>
        <source>Routes</source>
        <translation>Rutas</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="167"/>
        <source>Max queue</source>
        <translation>Cola máx.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="612"/>
        <source>Peak time density</source>
        <translation>Densidad en hora punta</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="613"/>
        <source>Max throughput</source>
        <translation>Capacidad máx.</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="166"/>
        <source>Max flow rate</source>
        <translation>Caudal máx.</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="178"/>
        <source>Clearance time</source>
        <translation>Tiempo de evacuación</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="650"/>
        <source>Routes not read: {error}</source>
        <translation>Rutas no leídas: {error}</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="670"/>
        <source>No route from {origin} to {destination}.</source>
        <translation>Ninguna ruta de {origin} a {destination}.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="675"/>
        <source>The routes layer of the scenario is not found: run the scenario.</source>
        <translation>No se encuentra la capa de rutas del escenario: ejecute el escenario.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="181"/>
        <source>OD pair {index} of {count}: {people:,.0f} {unit}, {paths} path(s)</source>
        <translation>Par OD {index} de {count}: {people:,.0f} {unit}, {paths} camino(s)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="716"/>
        <source>The inputs changed after this run: the results may be out of date, run the scenario again.</source>
        <translation>Las entradas cambiaron después de este cálculo: los resultados pueden estar desactualizados, vuelva a ejecutar el escenario.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="723"/>
        <source>The static layers were not written by the last run: run the scenario again.</source>
        <translation>Las capas estáticas no fueron escritas por el último cálculo: vuelva a ejecutar el escenario.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="736"/>
        <source>No static results: run the static or the dynamic assignment (Run tab).</source>
        <translation>Sin resultados estáticos: ejecute la asignación estática o dinámica (pestaña Cálculo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="737"/>
        <source>No dynamic results: run the dynamic assignment (Run tab).</source>
        <translation>Sin resultados dinámicos: ejecute la asignación dinámica (pestaña Cálculo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="739"/>
        <source>No static layers: run the static or the dynamic assignment (Run tab).</source>
        <translation>Sin capas estáticas: ejecute la asignación estática o dinámica (pestaña Cálculo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="742"/>
        <source>More than {count:,} routes: the routes file is a table without geometry, the routes cannot be shown on the map.</source>
        <translation>Más de {count:,} rutas: el archivo de rutas es una tabla sin geometría, las rutas no se pueden mostrar en el mapa.</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="742"/>
        <source>No routes: tick &quot;Save route file&quot; and run the static or the dynamic assignment (Run tab).</source>
        <translation>Sin rutas: marque &quot;Guardar archivo de rutas&quot; y ejecute la asignación estática o dinámica (pestaña Cálculo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="753"/>
        <source>Scenario {name}: no results, run it first (Run tab).</source>
        <translation>Escenario {name}: sin resultados, ejecútelo primero (pestaña Cálculo).</translation>
    </message>
    <message>
        <location filename="../modules/results/tab.py" line="755"/>
        <source>Results of scenario {name}:</source>
        <translation>Resultados del escenario {name}:</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>#</source>
        <translation>#</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Origin</source>
        <translation>Origen</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Destination</source>
        <translation>Destino</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Demand</source>
        <translation>Demanda</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Share (%)</source>
        <translation>Proporción (%)</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="151"/>
        <source>Via points (lat, lng)</source>
        <translation>Puntos intermedios (lat, lng)</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="334"/>
        <source>Full OD demand (ie 100%) from the OD matrix</source>
        <translation>Demanda OD completa (es decir 100 %) de la matriz OD</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="159"/>
        <source>Paths forced through points: they replace the paths of the algorithm for their OD pair. Click a number to show the path on the map; right-click a cell to pick it on the map</source>
        <translation>Caminos forzados por puntos: reemplazan los caminos del algoritmo para su par OD. Haga clic en un número para mostrar el camino en el mapa; clic derecho en una celda para elegirla en el mapa</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="200"/>
        <source>Click to show the path on the map</source>
        <translation>Haga clic para mostrar el camino en el mapa</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="227"/>
        <source>This OD pair is not in the OD matrix</source>
        <translation>Este par OD no está en la matriz OD</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="258"/>
        <source>&quot;{text}&quot; is not a number.</source>
        <translation>&quot;{text}&quot; no es un número.</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="333"/>
        <source>Update demand</source>
        <translation>Actualizar la demanda</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="338"/>
        <source>Pick on map</source>
        <translation>Elegir en el mapa</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="340"/>
        <source>Delete via points</source>
        <translation>Eliminar los puntos intermedios</translation>
    </message>
    <message>
        <location filename="../modules/routes/forced_paths.py" line="341"/>
        <source>Re-order via points</source>
        <translation>Reordenar los puntos intermedios</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="404"/>
        <source>{name} - forced path</source>
        <translation>{name} - camino forzado</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="404"/>
        <source>{name} - forced route</source>
        <translation>{name} - ruta forzada</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="121"/>
        <source>Route choice algorithm: {algorithm} (parameters in the Run tab).</source>
        <translation>Algoritmo de elección de ruta: {algorithm} (parámetros en la pestaña Cálculo).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="135"/>
        <source>Computing the routes...</source>
        <translation>Calculando las rutas...</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="139"/>
        <source>Route choice failed: {error}</source>
        <translation>Falló la elección de ruta: {error}</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="348"/>
        <source>Scenario {name}: the input files changed, read again.</source>
        <translation>Escenario {name}: los archivos de entrada cambiaron, se vuelven a leer.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="150"/>
        <source>{people:,.0f} people are not assigned: {no_route} OD pairs without route, {same_od} with the same origin and destination (OD pairs listed in the log).</source>
        <translation>{people:,.0f} personas no están asignadas: {no_route} pares OD sin ruta, {same_od} con el mismo origen y destino (pares OD listados en el registro).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="163"/>
        <source>{name} - routes</source>
        <translation>{name} - rutas</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="169"/>
        <source>Compute the routes first (Compute routes).</source>
        <translation>Calcule primero las rutas (Calcular rutas).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="211"/>
        <source>The demand of the OD pair {origin} -&gt; {destination} was not updated (not in the OD matrix, or negative).</source>
        <translation>La demanda del par OD {origin} -&gt; {destination} no se actualizó (no está en la matriz OD, o es negativa).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="220"/>
        <source>Demand of the OD pair {origin} -&gt; {destination} set to {value:g} in the OD matrix.</source>
        <translation>Demanda del par OD {origin} -&gt; {destination} fijada en {value:g} en la matriz OD.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="238"/>
        <source>Invalid value: {error}</source>
        <translation>Valor no válido: {error}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="285"/>
        <source>Path {index} of {count}</source>
        <translation>Camino {index} de {count}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="285"/>
        <source>{count} forced paths</source>
        <translation>{count} caminos forzados</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="288"/>
        <source>No forced path: add one.</source>
        <translation>Ningún camino forzado: añada uno.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="325"/>
        <source>Complete share on shortest path</source>
        <translation>Completar la proporción con el camino más corto</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="326"/>
        <source>The share missing to 100 % takes the route(s) returned by the route choice algorithm</source>
        <translation>La proporción que falta hasta el 100 % toma la(s) ruta(s) devuelta(s) por el algoritmo de elección de ruta</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="330"/>
        <source>OD {origin} -&gt; {destination}: the shares of the forced paths sum to {total:g} %, not 100 %.</source>
        <translation>OD {origin} -&gt; {destination}: las proporciones de los caminos forzados suman {total:g} %, no 100 %.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="333"/>
        <source>OD {origin} -&gt; {destination}: the shares of the forced paths sum to {total:g} %, more than 100 %.</source>
        <translation>OD {origin} -&gt; {destination}: las proporciones de los caminos forzados suman {total:g} %, más del 100 %.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="339"/>
        <source>Path {index} (OD {origin} -&gt; {destination}): no route with its via points.</source>
        <translation>Camino {index} (OD {origin} -&gt; {destination}): ninguna ruta con sus puntos intermedios.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="348"/>
        <source>Path {index}: with its via points it goes back through section(s) {sections} (fid) (a U-turn): the simulation does not allow it, move or delete a via point.</source>
        <translation>Camino {index}: con sus puntos intermedios vuelve a pasar por el/los tramo(s) {sections} (fid) (un cambio de sentido): la simulación no lo permite, mueva o elimine un punto intermedio.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="371"/>
        <source>Looking for the forced routes...</source>
        <translation>Buscando las rutas forzadas...</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="376"/>
        <source>Forced routes not checked: {error}</source>
        <translation>Rutas forzadas no comprobadas: {error}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="443"/>
        <source>Origin {id}</source>
        <translation>Origen {id}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="443"/>
        <source>Destination {id}</source>
        <translation>Destino {id}</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="496"/>
        <source>Click on the map to add via points to path {n} (right-click: done, Esc: stop).</source>
        <translation>Haga clic en el mapa para añadir puntos intermedios al camino {n} (clic derecho: terminar, Esc: detener).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="499"/>
        <source>Click on the map near the OD node to use as the {kind} of path {n} (Esc: cancel).</source>
        <translation>Haga clic en el mapa cerca del nodo OD que se usará como {kind} del camino {n} (Esc: cancelar).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="499"/>
        <source>origin</source>
        <translation>origen</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="499"/>
        <source>destination</source>
        <translation>destino</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="510"/>
        <source>The scenario has no OD node.</source>
        <translation>El escenario no tiene ningún nodo OD.</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="548"/>
        <source>Click the via points of path {n} on the map in their new order (right-click: apply, Esc: cancel).</source>
        <translation>Haga clic en los puntos intermedios del camino {n} en el mapa en su nuevo orden (clic derecho: aplicar, Esc: cancelar).</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="626"/>
        <source>{paths} paths, {people:,.0f} people</source>
        <translation>{paths} caminos, {people:,.0f} personas</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab.py" line="626"/>
        <source>(the first {count:,} are listed)</source>
        <translation>(se listan los {count:,} primeros)</translation>
    </message>
    <message>
        <location filename="../simulation_settings.py" line="37"/>
        <source>Scenario: {name}</source>
        <translation>Escenario: {name}</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="70"/>
        <source>Levels of service A to F ({unit}):</source>
        <translation>Niveles de servicio A a F ({unit}):</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="74"/>
        <source>The scenario has no flow / density curves.</source>
        <translation>El escenario no tiene curvas caudal / densidad.</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="102"/>
        <source>Advanced settings of the dynamic assignment</source>
        <translation>Parámetros avanzados de la asignación dinámica</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="114"/>
        <source>Computing from the routes...</source>
        <translation>Calculando a partir de las rutas...</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="124"/>
        <source>The default cannot be computed: {error}</source>
        <translation>No se puede calcular el valor por defecto: {error}</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="152"/>
        <source>Levels of service: the 6 upper densities of A to F, separated by commas.</source>
        <translation>Niveles de servicio: las 6 densidades superiores de A a F, separadas por comas.</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.py" line="157"/>
        <source>The time step and the max simulation time are hours:minutes:seconds (H:mm:ss).</source>
        <translation>El paso de tiempo y el tiempo máximo de simulación se expresan en horas:minutos:segundos (H:mm:ss).</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="69"/>
        <source>Not implemented yet</source>
        <translation>Aún no implementado</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="90"/>
        <source>Write the routes of the OD pairs in the results (needed to show them in the Results tab). Above {count:,} routes the file is a table without geometry: much lighter, but the routes cannot be shown on the map. Unticked: no routes file</source>
        <translation>Escribir las rutas de los pares OD en los resultados (necesario para mostrarlas en la pestaña Resultados). Por encima de {count:,} rutas el archivo es una tabla sin geometría: mucho más ligero, pero las rutas no se pueden mostrar en el mapa. Sin marcar: sin archivo de rutas</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="96"/>
        <source>Run</source>
        <translation>Cálculo</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="97"/>
        <source>Route choice</source>
        <translation>Elección de ruta</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="99"/>
        <source>Split of the demand between the paths</source>
        <translation>Reparto de la demanda entre los caminos</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="101"/>
        <source>Simulation time step and max time</source>
        <translation>Paso de tiempo y tiempo máximo de la simulación</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="157"/>
        <source>&quot;{text}&quot; is not a positive percentage.</source>
        <translation>&quot;{text}&quot; no es un porcentaje positivo.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="168"/>
        <source>The shares are all 0: nothing to scale.</source>
        <translation>Todas las proporciones son 0: nada que escalar.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="174"/>
        <source>The shares of the demand on the paths set to 100 % (from {total} %).</source>
        <translation>Proporciones de la demanda en los caminos ajustadas a 100 % (desde {total} %).</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="182"/>
        <source>Scenario {name}: the shares of the demand on the paths must sum to 100 % (now {total} %).</source>
        <translation>Escenario {name}: las proporciones de la demanda en los caminos deben sumar 100 % (ahora {total} %).</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="212"/>
        <source>Path {number}</source>
        <translation>Camino {number}</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="218"/>
        <source>Sum of the shares: 100 % expected</source>
        <translation>Suma de las proporciones: se espera 100 %</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="262"/>
        <source>Network not valid: {error}</source>
        <translation>Red no válida: {error}</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="281"/>
        <source>The dynamic assignment is not available for more than {limit} OD pairs yet: {scenarios}.</source>
        <translation>La asignación dinámica aún no está disponible para más de {limit} pares OD: {scenarios}.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="281"/>
        <source>{name} ({count} OD pairs)</source>
        <translation>{name} ({count} pares OD)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="384"/>
        <source>Scenarios are running: wait for the end or cancel.</source>
        <translation>Hay escenarios en ejecución: espere a que terminen o cancele.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="308"/>
        <source>Tick the scenarios to run in the scenario list.</source>
        <translation>Marque los escenarios que se van a ejecutar en la lista de escenarios.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="322"/>
        <source>Inputs and layers read: {seconds:.2f} s</source>
        <translation>Entradas y capas leídas: {seconds:.2f} s</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="331"/>
        <source>Running {names}...</source>
        <translation>Ejecutando {names}...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="342"/>
        <source>Reading the inputs...</source>
        <translation>Leyendo las entradas...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="351"/>
        <source>Scenario {name}: the layers changed, network built again.</source>
        <translation>Escenario {name}: las capas cambiaron, red reconstruida.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="351"/>
        <source>Scenario {name}: network built from the layers.</source>
        <translation>Escenario {name}: red construida a partir de las capas.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="364"/>
        <source>Running {name} ({index}/{count})...</source>
        <translation>Ejecutando {name} ({index}/{count})...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="371"/>
        <source>Stopping after the scenario running...</source>
        <translation>Deteniendo después del escenario en curso...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="379"/>
        <source>No scenario is running.</source>
        <translation>Ningún escenario en ejecución.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="399"/>
        <source>{name}: failed ({error})</source>
        <translation>{name}: falló ({error})</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="403"/>
        <source>The last run failed, the results are those of a previous run: {error}</source>
        <translation>El último cálculo falló, los resultados son los de un cálculo anterior: {error}</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="409"/>
        <source>{name}: static assignment, max {people:,.0f} people on a section</source>
        <translation>{name}: asignación estática, máx. {people:,.0f} personas en un tramo</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="412"/>
        <source>{name}: execution times (total {total:.1f} s)</source>
        <translation>{name}: tiempos de ejecución (total {total:.1f} s)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="420"/>
        <source>Cancelled.</source>
        <translation>Cancelado.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="429"/>
        <source>Done, with warnings:</source>
        <translation>Terminado, con advertencias:</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="431"/>
        <source>All good, go to the Results tab.</source>
        <translation>Todo bien, vaya a la pestaña Resultados.</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="440"/>
        <source>Writing the results of {name} ({index}/{count})...</source>
        <translation>Escribiendo los resultados de {name} ({index}/{count})...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="466"/>
        <source>automatic</source>
        <translation>automático</translation>
    </message>
    <message>
        <location filename="../modules/run/tab.py" line="467"/>
        <source>{name}: route choice {algorithm}, time step {step}, max simulation time {time}</source>
        <translation>{name}: elección de ruta {algorithm}, paso de tiempo {step}, tiempo máximo de simulación {time}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="60"/>
        <source>Import the network layer (lines)</source>
        <translation>Importar la capa de red (líneas)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="60"/>
        <source>Import the OD-node layer (points)</source>
        <translation>Importar la capa de nodos OD (puntos)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="63"/>
        <source>Standard field</source>
        <translation>Campo estándar</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="63"/>
        <source>Field of the file</source>
        <translation>Campo del archivo</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="63"/>
        <source>Default value</source>
        <translation>Valor por defecto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="63"/>
        <source>Keep field</source>
        <translation>Conservar el campo</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="80"/>
        <source>Value of the field when not given by a field of the file</source>
        <translation>Valor del campo cuando no lo da un campo del archivo</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="89"/>
        <source>Required field: always kept</source>
        <translation>Campo obligatorio: siempre se conserva</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="89"/>
        <source>Untick to leave the field out of the imported layer</source>
        <translation>Desmarque para dejar el campo fuera de la capa importada</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="114"/>
        <source>GIS file to import</source>
        <translation>Archivo SIG a importar</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="125"/>
        <source>File not read: {error}</source>
        <translation>Archivo no leído: {error}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="260"/>
        <source>Layer not read: {error}</source>
        <translation>Capa no leída: {error}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="147"/>
        <source>This layer has no lines ({geometry}).</source>
        <translation>Esta capa no tiene líneas ({geometry}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="147"/>
        <source>This layer has no points ({geometry}).</source>
        <translation>Esta capa no tiene puntos ({geometry}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="148"/>
        <source>no geometry</source>
        <translation>sin geometría</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="151"/>
        <source>{count} features, no CRS: the project CRS ({crs}) is assumed.</source>
        <translation>{count} entidades, sin SRC: se asume el SRC del proyecto ({crs}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="154"/>
        <source>{count} features in {crs}: reprojected in the project CRS ({project}).</source>
        <translation>{count} entidades en {crs}: reproyectadas al SRC del proyecto ({project}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="158"/>
        <source>{count} features in the project CRS ({crs}).</source>
        <translation>{count} entidades en el SRC del proyecto ({crs}).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="199"/>
        <source>Required fields without field of the file nor default value: {fields}.</source>
        <translation>Campos obligatorios sin campo del archivo ni valor por defecto: {fields}.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer_dialog.py" line="202"/>
        <source>Every required field has a field of the file or a default value.</source>
        <translation>Cada campo obligatorio tiene un campo del archivo o un valor por defecto.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.py" line="84"/>
        <source>The project has no layer of this kind.</source>
        <translation>El proyecto no tiene ninguna capa de este tipo.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.py" line="121"/>
        <source>File: {file}</source>
        <translation>Archivo: {file}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.py" line="129"/>
        <source>The project has no layer of this kind: import or create one.</source>
        <translation>El proyecto no tiene ninguna capa de este tipo: importe o cree una.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.py" line="133"/>
        <source>Select the file to import (&quot;Browse...&quot;).</source>
        <translation>Seleccione el archivo a importar (&quot;Examinar...&quot;).</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="289"/>
        <source>Pedestrians</source>
        <translation>Peatones</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="289"/>
        <source>Cars</source>
        <translation>Coches</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="32"/>
        <source>Abstracts</source>
        <translation>Abstractos</translation>
    </message>
    <message>
        <location filename="../ui_utils.py" line="126"/>
        <source>Cancel</source>
        <translation>Cancelar</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="77"/>
        <source>Apply</source>
        <translation>Aplicar</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="89"/>
        <source>Drop duplicates</source>
        <translation>Eliminar duplicados</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="120"/>
        <source>scenario</source>
        <translation>escenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="130"/>
        <source>The project has no scenario to copy.</source>
        <translation>El proyecto no tiene ningún escenario que copiar.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="132"/>
        <source>{name} - copy</source>
        <translation>{name} - copia</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="151"/>
        <source>A copy has the type of the scenario it is copied from.</source>
        <translation>Una copia tiene el tipo del escenario del que se copia.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="169"/>
        <source>Creating the scenario...</source>
        <translation>Creando el escenario...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="178"/>
        <source>The network and OD-node layers must have different names.</source>
        <translation>Las capas de red y de nodos OD deben tener nombres diferentes.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="221"/>
        <source>Updating the scenario...</source>
        <translation>Actualizando el escenario...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="247"/>
        <source>No layer.</source>
        <translation>Ninguna capa.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="250"/>
        <source>File {file} not found in the layers folder of the project.</source>
        <translation>Archivo {file} no encontrado en la carpeta de capas del proyecto.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="280"/>
        <source>Drop {count} duplicated OD nodes from {file}? The first node of each ID is kept; the layer is modified for every scenario using it.</source>
        <translation>¿Eliminar {count} nodos OD duplicados de {file}? Se conserva el primer nodo de cada ID; la capa se modifica para todos los escenarios que la usan.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="286"/>
        <source>Nodes {nodes} have duplicates in their ID but have different locations. If you press &quot;Yes&quot;, you will lose the duplicated nodes.
If you press &quot;No&quot;, please rename the IDs before going further.</source>
        <translation>Los nodos {nodes} tienen duplicados en su ID pero con ubicaciones diferentes. Si pulsa &quot;Sí&quot;, perderá los nodos duplicados.
Si pulsa &quot;No&quot;, renombre los ID antes de continuar.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="291"/>
        <source>Dropping the duplicates...</source>
        <translation>Eliminando los duplicados...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="296"/>
        <source>Duplicates not dropped: {error}</source>
        <translation>Duplicados no eliminados: {error}</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="298"/>
        <source>{count} duplicated OD nodes dropped from {file}.</source>
        <translation>{count} nodos OD duplicados eliminados de {file}.</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="317"/>
        <source>No project: create or open one (menu Project).</source>
        <translation>Ningún proyecto: cree o abra uno (menú Proyecto).</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab.py" line="317"/>
        <source>No scenario: click + in the scenario list to create one.</source>
        <translation>Ningún escenario: haga clic en + en la lista de escenarios para crear uno.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/animation.py" line="91"/>
        <source>Stop</source>
        <translation>Stop</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/model.py" line="171"/>
        <source>The links of the stop and go id &quot;{id}&quot; are in several cycles running at the same time: {cycles}.</source>
        <translation>Los enlaces del id de stop and go &quot;{id}&quot; están en varios ciclos que funcionan al mismo tiempo: {cycles}.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/model.py" line="174"/>
        <source>No link of the network has the stop and go id &quot;{id}&quot;.</source>
        <translation>Ningún enlace de la red tiene el id de stop and go &quot;{id}&quot;.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="73"/>
        <source>Select a cycle.</source>
        <translation>Seleccione un ciclo.</translation>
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
        <translation>stop de {start:g} a {end:g} {unit}</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="153"/>
        <source>go from {start:g} to {end:g} {unit}</source>
        <translation>go de {start:g} a {end:g} {unit}</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="170"/>
        <source>Pattern: stop / go / stop</source>
        <translation>Patrón: stop / go / stop</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="170"/>
        <source>Pattern: go / stop / go</source>
        <translation>Patrón: go / stop / go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/phasing_widget.py" line="171"/>
        <source>Remove from the cycle</source>
        <translation>Quitar del ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="255"/>
        <source>until the end</source>
        <translation>hasta el final</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="61"/>
        <source>Stop and go</source>
        <translation>Stop and go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="105"/>
        <source>Type a stop and go id.</source>
        <translation>Escriba un id de stop and go.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="109"/>
        <source>Load the network of the scenario (Network tab: &quot;Zoom to current network&quot;) and select links on the map.</source>
        <translation>Cargue la red del escenario (pestaña Red: &quot;Zoom a la red actual&quot;) y seleccione enlaces en el mapa.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="118"/>
        <source>Writing the stop and go id...</source>
        <translation>Escribiendo el id de stop and go...</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="126"/>
        <source>Stop and go id &quot;{id}&quot; set on {count} links.</source>
        <translation>Id de stop and go &quot;{id}&quot; asignado a {count} enlaces.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="161"/>
        <source>No stop and go id in the network yet: set it on selected links first.</source>
        <translation>Aún no hay ningún id de stop and go en la red: asígnelo primero a enlaces seleccionados.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="192"/>
        <source>Remove the cycle &quot;{name}&quot; and its phasing?</source>
        <translation>¿Quitar el ciclo &quot;{name}&quot; y su fasaje?</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="203"/>
        <source>Remove cycle</source>
        <translation>Quitar ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="240"/>
        <source>&quot;{text}&quot; is not a valid value.</source>
        <translation>&quot;{text}&quot; no es un valor válido.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="288"/>
        <source>The stop and go id &quot;{id}&quot; is already in the cycle &quot;{cycle}&quot;.</source>
        <translation>El id de stop and go &quot;{id}&quot; ya está en el ciclo &quot;{cycle}&quot;.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="352"/>
        <source>⚠ The scenario also has {count} stop and go rule(s) by section name (older versions): they are still applied.</source>
        <translation>⚠ El escenario también tiene {count} regla(s) de stop and go por nombre de tramo (versiones anteriores): se siguen aplicando.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="356"/>
        <source>Remove the stop and go rules by section name of the scenario?</source>
        <translation>¿Quitar las reglas de stop and go por nombre de tramo del escenario?</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="364"/>
        <source>Define a cycle first.</source>
        <translation>Defina primero un ciclo.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="364"/>
        <source>No stop and go id in the network: set it on selected links (top of the tab).</source>
        <translation>Ningún id de stop and go en la red: asígnelo a enlaces seleccionados (parte superior de la pestaña).</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="105"/>
        <source>Default values</source>
        <translation>Valores por defecto</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="105"/>
        <source>Description</source>
        <translation>Descripción</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="105"/>
        <source>Delete</source>
        <translation>Eliminar</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="115"/>
        <source>Add a link type: a new row where the type and the description are to be set</source>
        <translation>Añadir un tipo de enlace: una nueva fila donde definir el tipo y la descripción</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="116"/>
        <source>Raw new type</source>
        <translation>Nuevo tipo vacío</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="117"/>
        <source>The new type gets the default values of the plugin and curves with a ratio of 1 (no effect of the density)</source>
        <translation>El nuevo tipo recibe los valores por defecto del complemento y curvas con un factor de 1 (sin efecto de la densidad)</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="119"/>
        <source>Copy from type</source>
        <translation>Copiar del tipo</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="120"/>
        <source>The new type gets the default values and the curves of the type chosen</source>
        <translation>El nuevo tipo recibe los valores por defecto y las curvas del tipo elegido</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="155"/>
        <source>Default values of the link type (speed...)</source>
        <translation>Valores por defecto del tipo de enlace (velocidad...)</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="192"/>
        <source>Delete the link type and its curves</source>
        <translation>Eliminar el tipo de enlace y sus curvas</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="192"/>
        <source>The connector cannot be deleted</source>
        <translation>El conector no se puede eliminar</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="205"/>
        <source>Delete the link type {code} - {name} and its curves (static and dynamic)? The links of this type keep their type value. Applied with the Apply button.</source>
        <translation>¿Eliminar el tipo de enlace {code} - {name} y sus curvas (estáticas y dinámicas)? Los enlaces de este tipo conservan su valor de tipo. Se aplica con el botón Aplicar.</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="224"/>
        <source>Type to add (a whole number from 1: 0 is the connector)</source>
        <translation>Tipo a añadir (un número entero desde 1: 0 es el conector)</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="247"/>
        <source>Row {row}: the type must be a whole number.</source>
        <translation>Fila {row}: el tipo debe ser un número entero.</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="249"/>
        <source>Row {row}: the type must be above {connector} (the connector).</source>
        <translation>Fila {row}: el tipo debe ser mayor que {connector} (el conector).</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="252"/>
        <source>Row {row}: the type {code} is already used.</source>
        <translation>Fila {row}: el tipo {code} ya se usa.</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="264"/>
        <source>Row {row}: the description must be set.</source>
        <translation>Fila {row}: la descripción debe estar definida.</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="266"/>
        <source>Row {row}: the description &quot;{text}&quot; is already used (row {other}).</source>
        <translation>Fila {row}: la descripción &quot;{text}&quot; ya se usa (fila {other}).</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="138"/>
        <source>Saved in:</source>
        <translation>Guardado en:</translation>
    </message>
    <message>
        <location filename="../network_settings.py" line="322"/>
        <source>Saving the link types...</source>
        <translation>Guardando los tipos de enlace...</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="45"/>
        <source>Show route(s) for:</source>
        <translation>Mostrar la(s) ruta(s) de:</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="47"/>
        <source>Origin:</source>
        <translation>Origen:</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="47"/>
        <source>Origin of the OD pair (type to search)</source>
        <translation>Origen del par OD (escriba para buscar)</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="47"/>
        <source>Destination:</source>
        <translation>Destino:</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="47"/>
        <source>Destination of the OD pair (type to search)</source>
        <translation>Destino del par OD (escriba para buscar)</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="57"/>
        <source>Search...</source>
        <translation>Buscar...</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="61"/>
        <source>Previous OD pair</source>
        <translation>Par OD anterior</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="61"/>
        <source>Next OD pair</source>
        <translation>Par OD siguiente</translation>
    </message>
    <message>
        <location filename="../pair_browser.py" line="120"/>
        <source>No OD pair with a route.</source>
        <translation>Ningún par OD con ruta.</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="57"/>
        <source>Settings file {path} not read ({error}): default settings.</source>
        <translation>Archivo de configuración {path} no leído ({error}): configuración por defecto.</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="72"/>
        <source>Settings not saved in {path}: {error}</source>
        <translation>Configuración no guardada en {path}: {error}</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="132"/>
        <source>Same as QGIS</source>
        <translation>Igual que QGIS</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="130"/>
        <source>Light</source>
        <translation>Claro</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="130"/>
        <source>Dark</source>
        <translation>Oscuro</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow.py" line="147"/>
        <source>QDynaFlow</source>
        <translation>QDynaFlow</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="150"/>
        <source>The language will change at the next start of the plugin (Plugin Reloader or QGIS restart).</source>
        <translation>El idioma cambiará en el próximo inicio del complemento (Plugin Reloader o reinicio de QGIS).</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow.py" line="184"/>
        <source>&amp;QDynaFlow</source>
        <translation>&amp;QDynaFlow</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="115"/>
        <source>Project</source>
        <translation>Proyecto</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="115"/>
        <source>New project...</source>
        <translation>Nuevo proyecto...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="116"/>
        <source>Open project...</source>
        <translation>Abrir proyecto...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog.py" line="71"/>
        <source>Close</source>
        <translation>Cerrar</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="137"/>
        <source>View</source>
        <translation>Ver</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="119"/>
        <source>Settings</source>
        <translation>Configuración</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="119"/>
        <source>Plugin settings...</source>
        <translation>Configuración del complemento...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="121"/>
        <source>Simulation settings...</source>
        <translation>Configuración de la simulación...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="123"/>
        <source>Network settings...</source>
        <translation>Configuración de la red...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="124"/>
        <source>Matrix settings...</source>
        <translation>Configuración de las matrices...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="126"/>
        <source>Symbology settings...</source>
        <translation>Configuración de la simbología...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="139"/>
        <source>Advanced modules</source>
        <translation>Módulos avanzados</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="129"/>
        <source>User guide</source>
        <translation>Guía del usuario</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="138"/>
        <source>Scenario list</source>
        <translation>Lista de escenarios</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="207"/>
        <source>Loading the project...</source>
        <translation>Cargando el proyecto...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="211"/>
        <source>Project not loaded: {error}</source>
        <translation>Proyecto no cargado: {error}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="214"/>
        <source>Project {folder}: {count} scenario(s)</source>
        <translation>Proyecto {folder}: {count} escenario(s)</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="231"/>
        <source>This folder already holds a project: replace its project file?</source>
        <translation>Esta carpeta ya contiene un proyecto: ¿reemplazar su archivo de proyecto?</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="234"/>
        <source>Creating the project...</source>
        <translation>Creando el proyecto...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="238"/>
        <source>Folder of the project</source>
        <translation>Carpeta del proyecto</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="252"/>
        <source>Project not saved: {error}</source>
        <translation>Proyecto no guardado: {error}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="266"/>
        <source>Renaming the scenario...</source>
        <translation>Renombrando el escenario...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="275"/>
        <source>Loading the scenario...</source>
        <translation>Cargando el escenario...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="291"/>
        <source>No project: create or open one.</source>
        <translation>Ningún proyecto: cree o abra uno.</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="306"/>
        <source>Scenario type: {type}</source>
        <translation>Tipo de escenario: {type}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="351"/>
        <source>Select a scenario first.</source>
        <translation>Seleccione primero un escenario.</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog.py" line="71"/>
        <source>Float or dock the panel</source>
        <translation>Desacoplar o acoplar el panel</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="372"/>
        <source>The opposite links could not be added.</source>
        <translation>No se pudieron añadir los enlaces opuestos.</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="549"/>
        <source>Nobody</source>
        <translation>Nadie</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="743"/>
        <source>No value</source>
        <translation>Sin valor</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="64"/>
        <source>Scenario name:</source>
        <translation>Nombre del escenario:</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="83"/>
        <source>Rename scenario</source>
        <translation>Renombrar escenario</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="88"/>
        <source>Scenario not renamed: {error}</source>
        <translation>Escenario no renombrado: {error}</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="92"/>
        <source>Delete the scenario &quot;{name}&quot; and its results?</source>
        <translation>¿Eliminar el escenario &quot;{name}&quot; y sus resultados?</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="125"/>
        <source>Order not saved: {error}</source>
        <translation>Orden no guardado: {error}</translation>
    </message>
    <message>
        <location filename="../tab_base.py" line="62"/>
        <source>No scenario selected: create or select one in the list.</source>
        <translation>Ningún escenario seleccionado: cree o seleccione uno en la lista.</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="122"/>
        <source>Version {version}</source>
        <translation>Versión {version}</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="123"/>
        <source>&lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;All&lt;/a&gt; icons by &lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Icons8&lt;/a&gt;</source>
        <translation>&lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Todos&lt;/a&gt; los iconos por &lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Icons8&lt;/a&gt;</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="124"/>
        <source>Author: &lt;a target=&quot;_blank&quot; href=&quot;https://www.open-dc.com&quot;&gt; OpenDC &lt;/a&gt;(info@open-dc.com)</source>
        <translation>Autor: &lt;a target=&quot;_blank&quot; href=&quot;https://www.open-dc.com&quot;&gt; OpenDC &lt;/a&gt;(info@open-dc.com)</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="130"/>
        <source>CSV files (*.csv)</source>
        <translation>Archivos CSV (*.csv)</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="131"/>
        <source>GIS layers (*.gpkg *.shp *.dbf *.geojson *.json *.parquet *.fgb *.gml *.kml *.sqlite);;All files (*)</source>
        <translation>Capas SIG (*.gpkg *.shp *.dbf *.geojson *.json *.parquet *.fgb *.gml *.kml *.sqlite);;Todos los archivos (*)</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="164"/>
        <source>Density at peak time</source>
        <translation>Densidad en hora punta</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="165"/>
        <source>Max population</source>
        <translation>Población máx.</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="172"/>
        <source>Paths</source>
        <translation>Caminos</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="173"/>
        <source>People assigned</source>
        <translation>Personas asignadas</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="174"/>
        <source>OD pairs without route</source>
        <translation>Pares OD sin ruta</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="175"/>
        <source>OD pairs with the same origin and destination</source>
        <translation>Pares OD con el mismo origen y destino</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="176"/>
        <source>People not assigned</source>
        <translation>Personas no asignadas</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="177"/>
        <source>Max static assignment on a section (ppl)</source>
        <translation>Asignación estática máx. en un tramo (pers.)</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="179"/>
        <source>Opposite flows blocked</source>
        <translation>Flujos opuestos bloqueados</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="180"/>
        <source>Peak time</source>
        <translation>Hora punta</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="181"/>
        <source>People in the network at peak time</source>
        <translation>Personas en la red en hora punta</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="182"/>
        <source>Max people queuing</source>
        <translation>Máx. de personas en cola</translation>
    </message>
    <message>
        <location filename="../ui_config.py" line="183"/>
        <source>Time with queues</source>
        <translation>Tiempo con colas</translation>
    </message>
    <message>
        <location filename="../ui_utils.py" line="132"/>
        <source>OK</source>
        <translation>Aceptar</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="33"/>
        <source>minutes</source>
        <translation>minutos</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="33"/>
        <source>seconds</source>
        <translation>segundos</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>Unit</source>
        <translation>Unidad</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>Start time</source>
        <translation>Hora de inicio</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>Duration</source>
        <translation>Duración</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="63"/>
        <source>End time</source>
        <translation>Hora de fin</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab.py" line="173"/>
        <source>Duration ({unit}):</source>
        <translation>Duración ({unit}):</translation>
    </message>
    <message>
        <location filename="../dependencies.py" line="76"/>
        <source>QDynaFlow needs Python libraries that are not installed in this QGIS: {names}.

The QGIS installers for Windows include them. On Linux, install them with the packages of your distribution (for example python3-geopandas, python3-scipy). On macOS, or if no package exists, install them with pip in the Python of QGIS (Plugins &gt; Python Console: import subprocess, sys; subprocess.run([sys.executable, &quot;-m&quot;, &quot;pip&quot;, &quot;install&quot;, &quot;{names_pip}&quot;])).

Then restart QGIS.</source>
        <translation>QDynaFlow necesita bibliotecas de Python que no están instaladas en este QGIS: {names}.

Los instaladores de QGIS para Windows las incluyen. En Linux, instálelas con los paquetes de su distribución (por ejemplo python3-geopandas, python3-scipy). En macOS, o si no existe ningún paquete, instálelas con pip en el Python de QGIS (Complementos &gt; Consola de Python: import subprocess, sys; subprocess.run([sys.executable, &quot;-m&quot;, &quot;pip&quot;, &quot;install&quot;, &quot;{names_pip}&quot;])).

Luego reinicie QGIS.</translation>
    </message>
    <message>
        <location filename="../dependencies.py" line="99"/>
        <source>Missing Python libraries: {names}. Click the QDynaFlow button for help.</source>
        <translation>Faltan bibliotecas de Python: {names}. Pulse el botón QDynaFlow para más información.</translation>
    </message>
    <message>
        <location filename="../dependencies.py" line="84"/>
        <source>These Python libraries are installed in this QGIS but fail to load, so their installation is damaged: {names}.

This happens when a new QGIS version is installed over an older one without uninstalling it first, leaving files of the old libraries. Uninstall QGIS, delete what is left of its folder, then install QGIS again in a new folder.

Errors:
{errors}</source>
        <translation>Estas bibliotecas de Python están instaladas en este QGIS pero no se pueden cargar, por lo que su instalación está dañada: {names}.

Esto ocurre cuando se instala una nueva versión de QGIS sobre una anterior sin desinstalarla antes, lo que deja archivos de las bibliotecas antiguas. Desinstale QGIS, elimine lo que quede de su carpeta y vuelva a instalar QGIS en una carpeta nueva.

Errores:
{errors}</translation>
    </message>
    <message>
        <location filename="../dependencies.py" line="103"/>
        <source>Damaged Python libraries: {names}. Click the QDynaFlow button for help.</source>
        <translation>Bibliotecas de Python dañadas: {names}. Pulse el botón QDynaFlow para más información.</translation>
    </message>
</context>
<context>
    <name>ImportLayer</name>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="14"/>
        <source>Import a layer</source>
        <translation>Importar una capa</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="22"/>
        <source>File:</source>
        <translation>Archivo:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="38"/>
        <source>Browse...</source>
        <translation>Examinar...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="47"/>
        <source>Layer:</source>
        <translation>Capa:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="54"/>
        <source>Layer of the file to import (files holding several layers)</source>
        <translation>Capa del archivo a importar (archivos con varias capas)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/import_layer.ui" line="73"/>
        <source>Field of the file giving each standard field, else its default value (required fields in bold); the other fields of the file are kept.</source>
        <translation>Campo del archivo que da cada campo estándar, si no su valor por defecto (campos obligatorios en negrita); los demás campos del archivo se conservan.</translation>
    </message>
</context>
<context>
    <name>LayerChoice</name>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="29"/>
        <source>Layer of the project</source>
        <translation>Capa del proyecto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="32"/>
        <source>Use a layer of the layers folder of the project (shared with the scenarios using it)</source>
        <translation>Usar una capa de la carpeta de capas del proyecto (compartida con los escenarios que la usan)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="42"/>
        <source>Copy of a project layer</source>
        <translation>Copia de una capa del proyecto</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="45"/>
        <source>Copy a layer of the project as a new layer of this scenario</source>
        <translation>Copiar una capa del proyecto como nueva capa de este escenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="55"/>
        <source>as</source>
        <translation>como</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="65"/>
        <source>Import from a file</source>
        <translation>Importar desde un archivo</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="68"/>
        <source>Copy a GIS file in the layers folder, with its fields matched to the standard fields</source>
        <translation>Copiar un archivo SIG en la carpeta de capas, con sus campos asociados a los campos estándar</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="75"/>
        <source>Browse...</source>
        <translation>Examinar...</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="85"/>
        <source>New empty layer</source>
        <translation>Nueva capa vacía</translation>
    </message>
    <message>
        <location filename="../modules/scenario/layer_choice.ui" line="88"/>
        <source>New layer with the standard fields of the scenario type, in the project CRS</source>
        <translation>Nueva capa con los campos estándar del tipo de escenario, en el SRC del proyecto</translation>
    </message>
</context>
<context>
    <name>MatrixEditor</name>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="31"/>
        <source>Tables from OD nodes</source>
        <translation>Tablas desde los nodos OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="34"/>
        <source>Create a square matrix of zeros with one row and one column per node of the OD-node layer (shown while the matrix is empty or has no volume)</source>
        <translation>Crear una matriz cuadrada de ceros con una fila y una columna por nodo de la capa de nodos OD (se muestra mientras la matriz está vacía o sin volumen)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="57"/>
        <source>Restore previous matrix</source>
        <translation>Restaurar la matriz anterior</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="60"/>
        <source>Restore the matrix saved before the last change (the last 10 changes of the session can be undone)</source>
        <translation>Restaurar la matriz guardada antes del último cambio (se pueden deshacer los 10 últimos cambios de la sesión)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="67"/>
        <source>Import matrix file</source>
        <translation>Importar archivo de matriz</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="70"/>
        <source>Replace the matrix with the one of a file (csv, xls, xlsx, dbf): fields of the origins, destinations and volumes, or square matrix</source>
        <translation>Reemplazar la matriz por la de un archivo (csv, xls, xlsx, dbf): campos de los orígenes, destinos y volúmenes, o matriz cuadrada</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="77"/>
        <source>Help on the OD matrix</source>
        <translation>Ayuda sobre la matriz OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="168"/>
        <source>Origins:</source>
        <translation>Orígenes:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="175"/>
        <source>An OD id (rows shown from it), or OD ids and ranges: 12, 20-35</source>
        <translation>Un id OD (filas mostradas desde él), o ids OD y rangos: 12, 20-35</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="185"/>
        <source>Destinations:</source>
        <translation>Destinos:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="192"/>
        <source>An OD id (columns shown from it), or OD ids and ranges: 12, 20-35</source>
        <translation>Un id OD (columnas mostradas desde él), o ids OD y rangos: 12, 20-35</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="202"/>
        <source>Show</source>
        <translation>Mostrar</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_editor.ui" line="205"/>
        <source>Show the origins and destinations searched (empty: from the first ones)</source>
        <translation>Mostrar los orígenes y destinos buscados (vacío: desde los primeros)</translation>
    </message>
</context>
<context>
    <name>MatrixImportDialog</name>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="14"/>
        <source>Import matrix file</source>
        <translation>Importar archivo de matriz</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="30"/>
        <source>Columns: one row per OD pair (origin, destination, volume)</source>
        <translation>Columnas: una fila por par OD (origen, destino, volumen)</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="42"/>
        <source>Field origin:</source>
        <translation>Campo origen:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="52"/>
        <source>Field destination:</source>
        <translation>Campo destino:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="62"/>
        <source>Field volume:</source>
        <translation>Campo volumen:</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="74"/>
        <source>Square matrix: first column = origins, first row = destinations, cells = volumes</source>
        <translation>Matriz cuadrada: primera columna = orígenes, primera fila = destinos, celdas = volúmenes</translation>
    </message>
    <message>
        <location filename="../modules/demand/matrix_import.ui" line="81"/>
        <source>First rows of the file:</source>
        <translation>Primeras filas del archivo:</translation>
    </message>
</context>
<context>
    <name>MatrixSettings</name>
    <message>
        <location filename="../ui/matrix_settings.ui" line="14"/>
        <source>Matrix settings</source>
        <translation>Configuración de las matrices</translation>
    </message>
    <message>
        <location filename="../ui/matrix_settings.ui" line="22"/>
        <source>Use CSV format under</source>
        <translation>Usar el formato CSV por debajo de</translation>
    </message>
    <message>
        <location filename="../ui/matrix_settings.ui" line="29"/>
        <source>Number of OD pairs (records of the OD matrix) under which the OD matrix and OD profiles are CSV files, instead of Parquet files</source>
        <translation>Número de pares OD (registros de la matriz OD) por debajo del cual la matriz OD y los perfiles OD son archivos CSV, en lugar de archivos Parquet</translation>
    </message>
    <message>
        <location filename="../ui/matrix_settings.ui" line="48"/>
        <source>OD</source>
        <translation>OD</translation>
    </message>
    <message>
        <location filename="../ui/matrix_settings.ui" line="67"/>
        <source>The OD matrix and the OD profiles of a scenario are converted to the format that suits their number of OD pairs the next time the scenario is opened.</source>
        <translation>La matriz OD y los perfiles OD de un escenario se convierten al formato adecuado a su número de pares OD la próxima vez que se abre el escenario.</translation>
    </message>
</context>
<context>
    <name>NetworkSettings</name>
    <message>
        <location filename="../ui/network_settings.ui" line="14"/>
        <source>Network settings</source>
        <translation>Configuración de la red</translation>
    </message>
    <message>
        <location filename="../ui/network_settings.ui" line="20"/>
        <source>Link types of each scenario type. The new types are saved in the plugin settings (new projects) and in the project.</source>
        <translation>Tipos de enlace de cada tipo de escenario. Los nuevos tipos se guardan en la configuración del complemento (nuevos proyectos) y en el proyecto.</translation>
    </message>
    <message>
        <location filename="../ui/network_settings.ui" line="51"/>
        <source>Apply</source>
        <translation>Aplicar</translation>
    </message>
    <message>
        <location filename="../ui/network_settings.ui" line="74"/>
        <source>Cancel</source>
        <translation>Cancelar</translation>
    </message>
</context>
<context>
    <name>OdProfilesEditor</name>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="57"/>
        <source>Restore previous OD profiles</source>
        <translation>Restaurar los perfiles OD anteriores</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="64"/>
        <source>Help on the OD profiles</source>
        <translation>Ayuda sobre los perfiles OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="98"/>
        <source>Origins:</source>
        <translation>Orígenes:</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="105"/>
        <source>An OD id (rows shown from it), or OD ids and ranges: 12, 20-35</source>
        <translation>Un id OD (filas mostradas desde él), o ids OD y rangos: 12, 20-35</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="115"/>
        <source>Destinations:</source>
        <translation>Destinos:</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="122"/>
        <source>An OD id (columns shown from it), or OD ids and ranges: 12, 20-35</source>
        <translation>Un id OD (columnas mostradas desde él), o ids OD y rangos: 12, 20-35</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="132"/>
        <source>Show</source>
        <translation>Mostrar</translation>
    </message>
    <message>
        <location filename="../modules/demand/od_profiles_editor.ui" line="135"/>
        <source>Show the origins and destinations searched (empty: from the first ones)</source>
        <translation>Mostrar los orígenes y destinos buscados (vacío: desde los primeros)</translation>
    </message>
</context>
<context>
    <name>PluginSettings</name>
    <message>
        <location filename="../ui/plugin_settings.ui" line="14"/>
        <source>Plugin settings</source>
        <translation>Configuración del complemento</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="22"/>
        <source>Mode:</source>
        <translation>Modo:</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="29"/>
        <source>Colours of the QDynaFlow panel (QGIS keeps its own theme)</source>
        <translation>Colores del panel QDynaFlow (QGIS conserva su propio tema)</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="36"/>
        <source>Language:</source>
        <translation>Idioma:</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="43"/>
        <source>Language of the QDynaFlow panel, applied at the next start of the plugin</source>
        <translation>Idioma del panel QDynaFlow, aplicado en el próximo inicio del complemento</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="50"/>
        <source>Layers group:</source>
        <translation>Grupo de capas:</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="57"/>
        <source>Group of the layers panel where the layers are loaded, in the subgroups inputs and results (created if it is not in the project); applies to the layers loaded from now on</source>
        <translation>Grupo del panel de capas donde se cargan las capas, en los subgrupos inputs y results (se crea si no está en el proyecto); se aplica a las capas cargadas a partir de ahora</translation>
    </message>
</context>
<context>
    <name>ProfilesEditor</name>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="31"/>
        <source>Departures</source>
        <translation>Salidas</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="34"/>
        <source>The profiles give the departures from the origins</source>
        <translation>Los perfiles dan las salidas desde los orígenes</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="41"/>
        <source>Arrivals</source>
        <translation>Llegadas</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="44"/>
        <source>The profiles give the arrivals at the destinations: each path leaves earlier by its walk time (Run tab option &quot;Profiles given as arrivals&quot;)</source>
        <translation>Los perfiles dan las llegadas a los destinos: cada camino sale antes según su tiempo de recorrido (opción de la pestaña Cálculo &quot;Perfiles dados como llegadas&quot;)</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="67"/>
        <source>Departures over</source>
        <translation>Salidas durante</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="74"/>
        <source>Duration of the profiles</source>
        <translation>Duración de los perfiles</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="112"/>
        <source>Time step:</source>
        <translation>Paso de tiempo:</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="119"/>
        <source>Duration of the intervals of the profiles (one column each)</source>
        <translation>Duración de los intervalos de los perfiles (una columna cada uno)</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="157"/>
        <source>Help on the profiles</source>
        <translation>Ayuda sobre los perfiles</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="171"/>
        <source>Add profile</source>
        <translation>Añadir perfil</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="174"/>
        <source>Add a profile of the type chosen (its values can then be edited)</source>
        <translation>Añadir un perfil del tipo elegido (sus valores se pueden editar después)</translation>
    </message>
    <message>
        <location filename="../modules/demand/profiles_editor.ui" line="181"/>
        <source>Profile type:</source>
        <translation>Tipo de perfil:</translation>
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
        <translation>Ningún proyecto: cree o abra uno (menú Proyecto)</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="98"/>
        <source>Project</source>
        <translation>Proyecto</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="104"/>
        <source>Scenario</source>
        <translation>Escenario</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="110"/>
        <source>Network</source>
        <translation>Red</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="116"/>
        <source>Demand</source>
        <translation>Demanda</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="122"/>
        <source>Static behaviour</source>
        <translation>Comportamiento estático</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="128"/>
        <source>Dynamic behaviour</source>
        <translation>Comportamiento dinámico</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="134"/>
        <source>Routes</source>
        <translation>Rutas</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="140"/>
        <source>Stop and go</source>
        <translation>Stop and go</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="146"/>
        <source>Run</source>
        <translation>Cálculo</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="152"/>
        <source>Results</source>
        <translation>Resultados</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="178"/>
        <source>Messages</source>
        <translation>Mensajes</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="185"/>
        <source>Clear the log console</source>
        <translation>Vaciar la consola de registro</translation>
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
        <translation>Parámetros avanzados de la asignación dinámica</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="42"/>
        <source>Help on the advanced settings</source>
        <translation>Ayuda sobre los parámetros avanzados</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="56"/>
        <source>Simulation time step:</source>
        <translation>Paso de tiempo de la simulación:</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="116"/>
        <source>Automatic</source>
        <translation>Automático</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="68"/>
        <source>Computed at each dynamic run: the largest round step that divides the profile interval, crosses the short sections in a step at most, and keeps the rounding error of the sections under 5 % (a larger one if there would be too many cells x steps); never shorter than 1 s. The value shown is the one of the last run</source>
        <translation>Calculado en cada cálculo dinámico: el mayor paso redondo que divide el intervalo de los perfiles, recorre los tramos cortos en un paso como máximo y mantiene el error de redondeo de los tramos por debajo del 5 % (uno mayor si hubiera demasiadas celdas x pasos); nunca inferior a 1 s. El valor mostrado es el del último cálculo</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="75"/>
        <source>Time resolution (hours:minutes:seconds.milliseconds, no limit: a time step of 30 minutes for trains across a continent): cells are &quot;free speed x time step&quot; long</source>
        <translation>Resolución temporal (horas:minutos:segundos.milisegundos, sin límite: un paso de 30 minutos para trenes a través de un continente): las celdas miden &quot;velocidad libre x paso de tiempo&quot;</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="82"/>
        <source>Default time step: computed from the routes and the demand profiles (automatic)</source>
        <translation>Paso de tiempo por defecto: calculado a partir de las rutas y de los perfiles de demanda (automático)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="107"/>
        <source>Max simulation time:</source>
        <translation>Tiempo máximo de simulación:</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="119"/>
        <source>Computed at each dynamic run, after the routes: (max static clearance time + longest travel time + last entry of the profiles) x ratio. The value shown is the one of the last run</source>
        <translation>Calculado en cada cálculo dinámico, después de las rutas: (tiempo de evacuación estático máx. + tiempo de viaje más largo + última entrada de los perfiles) x factor. El valor mostrado es el del último cálculo</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="126"/>
        <source>Maximum simulated time (hours:minutes:seconds, hours beyond 24 allowed)</source>
        <translation>Tiempo simulado máximo (horas:minutos:segundos, se admiten más de 24 horas)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="133"/>
        <source>Ratio:</source>
        <translation>Factor:</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="140"/>
        <source>Automatic max simulation time: the sum of the three times is multiplied by this ratio, to leave room for the congestion</source>
        <translation>Tiempo máximo de simulación automático: la suma de los tres tiempos se multiplica por este factor, para dejar margen a la congestión</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="159"/>
        <source>Default max simulation time: computed from the routes and the demand profiles (automatic)</source>
        <translation>Tiempo máximo de simulación por defecto: calculado a partir de las rutas y de los perfiles de demanda (automático)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="184"/>
        <source>Levels of service A to F:</source>
        <translation>Niveles de servicio A a F:</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="191"/>
        <source>Upper densities of the levels of service A to F, separated by commas (beyond F: Q)</source>
        <translation>Densidades superiores de los niveles de servicio A a F, separadas por comas (más allá de F: Q)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="198"/>
        <source>Blocked after (steps):</source>
        <translation>Bloqueado tras (pasos):</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="205"/>
        <source>Number of steps without any movement after which the network is considered blocked</source>
        <translation>Número de pasos sin ningún movimiento tras los cuales la red se considera bloqueada</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="218"/>
        <source>Vehicle length (m):</source>
        <translation>Longitud del vehículo (m):</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="225"/>
        <source>Average length of a vehicle in a queue, gap included: one vehicle per lane every this length at the max density</source>
        <translation>Longitud media de un vehículo en una cola, separación incluida: un vehículo por carril cada esta longitud a la densidad máxima</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="243"/>
        <source>Speeds and flow rates depending on the density (flow / density curves)</source>
        <translation>Velocidades y caudales según la densidad (curvas caudal / densidad)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="250"/>
        <source>Smooth the demand profiles (linear within the intervals)</source>
        <translation>Suavizar los perfiles de demanda (lineales dentro de los intervalos)</translation>
    </message>
    <message>
        <location filename="../modules/run/run_settings.ui" line="257"/>
        <source>Profiles given as arrivals (departures offset by the walk time)</source>
        <translation>Perfiles dados como llegadas (salidas adelantadas según el tiempo de recorrido)</translation>
    </message>
</context>
<context>
    <name>ScenarioList</name>
    <message>
        <location filename="../ui/scenario_list.ui" line="34"/>
        <source>Scenarios</source>
        <translation>Escenarios</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="54"/>
        <source>New scenario</source>
        <translation>Nuevo escenario</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="61"/>
        <source>New scenario copied from the selected one</source>
        <translation>Nuevo escenario copiado del seleccionado</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="68"/>
        <source>Rename the selected scenario</source>
        <translation>Renombrar el escenario seleccionado</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="75"/>
        <source>Delete the selected scenario</source>
        <translation>Eliminar el escenario seleccionado</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="84"/>
        <source>Scenarios of the project: the tabs show the selected one</source>
        <translation>Escenarios del proyecto: las pestañas muestran el seleccionado</translation>
    </message>
</context>
<context>
    <name>SimulationSettings</name>
    <message>
        <location filename="../ui/simulation_settings.ui" line="14"/>
        <source>Simulation settings</source>
        <translation>Configuración de la simulación</translation>
    </message>
    <message>
        <location filename="../ui/simulation_settings.ui" line="29"/>
        <source>Node tolerance (m):</source>
        <translation>Tolerancia de nodos (m):</translation>
    </message>
    <message>
        <location filename="../ui/simulation_settings.ui" line="36"/>
        <source>Section ends closer than this distance are the same node</source>
        <translation>Los extremos de tramo más cercanos que esta distancia son el mismo nodo</translation>
    </message>
</context>
<context>
    <name>SymbologySettings</name>
    <message>
        <location filename="../ui/symbology_settings.ui" line="14"/>
        <source>Symbology settings</source>
        <translation>Configuración de la simbología</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="22"/>
        <source>Labels shown below the scale 1:</source>
        <translation>Etiquetas mostradas por debajo de la escala 1:</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="29"/>
        <source>Labels of the network attributes shown on the map only when zoomed in beyond this scale</source>
        <translation>Etiquetas de los atributos de la red mostradas en el mapa solo con un zoom mayor que esta escala</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="47"/>
        <source>Untick the other QDynaFlow layers of the same geometry when a layer is shown</source>
        <translation>Desmarcar las demás capas QDynaFlow de la misma geometría cuando se muestra una capa</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="50"/>
        <source>A layer loaded or shown by the plugin unticks the other layers of the QDynaFlow group with the same geometry type (lines, points) in the layers panel: the OD nodes stay when a network attribute is shown (the layers shown by the same action stay ticked)</source>
        <translation>Una capa cargada o mostrada por el complemento desmarca las demás capas del grupo QDynaFlow con el mismo tipo de geometría (líneas, puntos) en el panel de capas: los nodos OD se mantienen cuando se muestra un atributo de la red (las capas mostradas por la misma acción siguen marcadas)</translation>
    </message>
</context>
<context>
    <name>TabDemand</name>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="23"/>
        <source>Show nodes attributes</source>
        <translation>Mostrar atributos de los nodos</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="26"/>
        <source>Style of the OD-node layer of the scenario on the map, from the totals of the matrix</source>
        <translation>Estilo de la capa de nodos OD del escenario en el mapa, a partir de los totales de la matriz</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="32"/>
        <source>Raw style</source>
        <translation>Estilo básico</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="35"/>
        <source>Base style of the OD nodes</source>
        <translation>Estilo base de los nodos OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="42"/>
        <source>Emissions/Attractions</source>
        <translation>Emisiones/Atracciones</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="45"/>
        <source>Circles sized by the total emitted + attracted by each node, pie of the emitted and attracted shares</source>
        <translation>Círculos proporcionales al total emitido + atraído por cada nodo, sector de las partes emitida y atraída</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="52"/>
        <source>Origins</source>
        <translation>Orígenes</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="55"/>
        <source>Nodes emitting a demand</source>
        <translation>Nodos que emiten demanda</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="62"/>
        <source>Destinations</source>
        <translation>Destinos</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="65"/>
        <source>Nodes attracting a demand</source>
        <translation>Nodos que atraen demanda</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="91"/>
        <source>Add nodes</source>
        <translation>Añadir nodos</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="114"/>
        <source>Edit the OD nodes: the layer is put in edit mode, the pointer becomes a + that is highlighted over the first or last vertex of a link and over an OD node (snapping on the network and the OD nodes)</source>
        <translation>Editar los nodos OD: la capa se pone en modo edición, el puntero se convierte en una + que se resalta sobre el primer o el último vértice de un enlace y sobre un nodo OD (autoensamblado a la red y a los nodos OD)</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="124"/>
        <source>Add nodes: left click on the map adds a node (its id is the start node, incremented, if the box is ticked; else the attributes table opens)</source>
        <translation>Añadir nodos: un clic izquierdo en el mapa añade un nodo (su id es el nodo inicial, incrementado, si la casilla está marcada; si no, se abre la tabla de atributos)</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="134"/>
        <source>Save the changes and leave the edit mode of the layer (red: changes not saved)</source>
        <translation>Guardar los cambios y salir del modo edición de la capa (rojo: cambios no guardados)</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="141"/>
        <source>Increment node Ids</source>
        <translation>Incrementar los ids de nodo</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="144"/>
        <source>Ticked: a node added gets the start node id, which then increases by one. Not ticked: the attributes table opens to fill the node</source>
        <translation>Marcado: un nodo añadido recibe el id del nodo inicial, que luego aumenta en uno. Sin marcar: se abre la tabla de atributos para rellenar el nodo</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="161"/>
        <source>Start node:</source>
        <translation>Nodo inicial:</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="177"/>
        <source>OD id of the next node added</source>
        <translation>Id OD del próximo nodo añadido</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="224"/>
        <source>Demand management</source>
        <translation>Gestión de la demanda</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="234"/>
        <source>OD matrix</source>
        <translation>Matriz OD</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="241"/>
        <source>Profiles</source>
        <translation>Perfiles</translation>
    </message>
    <message>
        <location filename="../modules/demand/tab_demand.ui" line="247"/>
        <source>OD profiles</source>
        <translation>Perfiles OD</translation>
    </message>
</context>
<context>
    <name>TabDynamicBehaviour</name>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="17"/>
        <source>Flow / density curves (dynamic assignment)</source>
        <translation>Curvas caudal / densidad (asignación dinámica)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="25"/>
        <source>Default</source>
        <translation>Por defecto</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="28"/>
        <source>Replaces the curves of all the section types with the default curves of the scenario type (templates/curves)</source>
        <translation>Reemplaza las curvas de todos los tipos de tramo por las curvas por defecto del tipo de escenario (templates/curves)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="35"/>
        <source>Import...</source>
        <translation>Importar...</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="38"/>
        <source>Replaces the curves with csv files (several at once). Pedestrians: one file per section type (flow_density_type_&lt;type&gt;.csv: densities in rows, shares of the direction in columns); cars: one file, one column per road type</source>
        <translation>Reemplaza las curvas por archivos csv (varios a la vez). Peatones: un archivo por tipo de tramo (flow_density_type_&lt;type&gt;.csv: densidades en filas, proporciones del sentido en columnas); coches: un archivo, una columna por tipo de vía</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="45"/>
        <source>Export...</source>
        <translation>Exportar...</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="48"/>
        <source>Saves the curves as a csv file (pedestrians: the curve of the section type shown, shares of the direction in columns; cars: all the curves)</source>
        <translation>Guarda las curvas como archivo csv (peatones: la curva del tipo de tramo mostrado, proporciones del sentido en columnas; coches: todas las curvas)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="68"/>
        <source>Help on the flow / density curves</source>
        <translation>Ayuda sobre las curvas caudal / densidad</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_dynamic_behaviour.ui" line="92"/>
        <source>Section type:</source>
        <translation>Tipo de tramo:</translation>
    </message>
</context>
<context>
    <name>TabNetwork</name>
    <message>
        <location filename="../modules/network/tab_network.ui" line="19"/>
        <source>Shows only the network of the scenario among the networks of the project, and zooms to it</source>
        <translation>Muestra solo la red del escenario entre las redes del proyecto y hace zoom a ella</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="22"/>
        <source>Zoom to current network</source>
        <translation>Zoom a la red actual</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="42"/>
        <source>Checks the network of the scenario: errors (attributes not filled in, links connected to an OD node that are not connectors) and warnings (links split for no reason); the result is shown below</source>
        <translation>Comprueba la red del escenario: errores (atributos sin rellenar, enlaces conectados a un nodo OD que no son conectores) y advertencias (enlaces divididos sin motivo); el resultado se muestra abajo</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="51"/>
        <source>Style of the network of the scenario on the map: one attribute (classes computed from its values) or the raw style</source>
        <translation>Estilo de la red del escenario en el mapa: un atributo (clases calculadas a partir de sus valores) o el estilo básico</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="54"/>
        <source>Show network attributes</source>
        <translation>Mostrar atributos de la red</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="68"/>
        <source>Add links</source>
        <translation>Añadir enlaces</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="76"/>
        <source>Edit the network: the layer is put in edit mode, the pointer becomes a + that is highlighted over the first or last vertex of a link and over an OD node (snapping on the network and the OD nodes)</source>
        <translation>Editar la red: la capa se pone en modo edición, el puntero se convierte en una + que se resalta sobre el primer o el último vértice de un enlace y sobre un nodo OD (autoensamblado a la red y a los nodos OD)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="86"/>
        <source>Add a link: left click on the map for each vertex, right click for the last one (Escape: cancel, Backspace: remove the last vertex)</source>
        <translation>Añadir un enlace: clic izquierdo en el mapa para cada vértice, clic derecho para el último (Escape: cancelar, Retroceso: quitar el último vértice)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="96"/>
        <source>Save the changes and leave the edit mode of the layer (red: changes not saved)</source>
        <translation>Guardar los cambios y salir del modo edición de la capa (rojo: cambios no guardados)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="103"/>
        <source>Values of the links added (empty cell: field left empty)</source>
        <translation>Valores de los enlaces añadidos (celda vacía: campo vacío)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="137"/>
        <source>Set properties for selected links</source>
        <translation>Definir propiedades de los enlaces seleccionados</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="143"/>
        <source>Write these values to the links selected on the map (the layer is saved)</source>
        <translation>Escribir estos valores en los enlaces seleccionados en el mapa (la capa se guarda)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="150"/>
        <source>Values written to the links selected on the map (empty cell: field not changed)</source>
        <translation>Valores escritos en los enlaces seleccionados en el mapa (celda vacía: campo sin cambios)</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="169"/>
        <source>The links of a cars scenario are all one way: a two-way road is two links</source>
        <translation>Los enlaces de un escenario de coches son todos de sentido único: una vía de doble sentido son dos enlaces</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="172"/>
        <source>Opposite direction</source>
        <translation>Sentido opuesto</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="178"/>
        <source>Adds, for each link selected on the map, a link with the same attribute values and all its vertices reversed (its id is the next free one); the links that already have their opposite get none</source>
        <translation>Añade, para cada enlace seleccionado en el mapa, un enlace con los mismos valores de atributos y todos sus vértices invertidos (su id es el siguiente libre); los enlaces que ya tienen su opuesto no reciben ninguno</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="181"/>
        <source>Generate opposite direction for selected links</source>
        <translation>Generar el sentido opuesto de los enlaces seleccionados</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="210"/>
        <source>Set default for missing values</source>
        <translation>Poner valores por defecto en los valores faltantes</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="225"/>
        <source>Default value of each field (rows) for each link type (columns), saved with the scenario</source>
        <translation>Valor por defecto de cada campo (filas) para cada tipo de enlace (columnas), guardado con el escenario</translation>
    </message>
    <message>
        <location filename="../modules/network/tab_network.ui" line="256"/>
        <source>Set these defaults on every missing value of the network, by link type (the layer is saved)</source>
        <translation>Aplicar estos valores por defecto a cada valor faltante de la red, por tipo de enlace (la capa se guarda)</translation>
    </message>
</context>
<context>
    <name>TabProject</name>
    <message>
        <location filename="../modules/project/tab_project.ui" line="17"/>
        <source>New project</source>
        <translation>Nuevo proyecto</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="135"/>
        <source>CRS:</source>
        <translation>SRC:</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="30"/>
        <source>CRS of the project layers. Default: the CRS of the QGIS project if projected, else the official CRS of the country of the regional settings, else EPSG:3857</source>
        <translation>SRC de las capas del proyecto. Por defecto: el SRC del proyecto QGIS si es proyectado, si no el SRC oficial del país de la configuración regional, si no EPSG:3857</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="155"/>
        <source>Name:</source>
        <translation>Nombre:</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="44"/>
        <source>Folder name by default</source>
        <translation>Nombre de la carpeta por defecto</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="112"/>
        <source>Folder:</source>
        <translation>Carpeta:</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="63"/>
        <source>Empty folder</source>
        <translation>Carpeta vacía</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="70"/>
        <source>Browse...</source>
        <translation>Examinar...</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="88"/>
        <source>Create</source>
        <translation>Crear</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="95"/>
        <source>Cancel</source>
        <translation>Cancelar</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="142"/>
        <source>...</source>
        <translation>...</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="145"/>
        <source>Chosen at creation: every layer of the project must have this CRS</source>
        <translation>Elegido en la creación: todas las capas del proyecto deben tener este SRC</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="168"/>
        <source>Client:</source>
        <translation>Cliente:</translation>
    </message>
    <message>
        <location filename="../modules/project/tab_project.ui" line="181"/>
        <source>Description:</source>
        <translation>Descripción:</translation>
    </message>
</context>
<context>
    <name>TabResults</name>
    <message>
        <location filename="../modules/results/tab_results.ui" line="19"/>
        <source>Zoom to results</source>
        <translation>Zoom a los resultados</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="22"/>
        <source>Zooms to the results of the scenario (the output shown, else the whole result layer)</source>
        <translation>Hace zoom a los resultados del escenario (el resultado mostrado, si no toda la capa de resultados)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="45"/>
        <source>Static outputs</source>
        <translation>Resultados estáticos</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="48"/>
        <source>Result layers of the static assignment, shown on the map (written by Run static or Run dynamic)</source>
        <translation>Capas de resultados de la asignación estática, mostradas en el mapa (escritas por Calcular estático o Calcular dinámico)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="63"/>
        <source>People assigned to each section by the route choice, both directions</source>
        <translation>Personas asignadas a cada tramo por la elección de ruta, ambos sentidos</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="70"/>
        <source>People assigned to each section in each direction</source>
        <translation>Personas asignadas a cada tramo en cada sentido</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="77"/>
        <source>Time needed to clear the people assigned to each section at its flow rate capacity</source>
        <translation>Tiempo necesario para evacuar a las personas asignadas a cada tramo a su caudal máximo</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="84"/>
        <source>Routes of an OD pair, one at a time</source>
        <translation>Rutas de un par OD, una a una</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="106"/>
        <source>Routes</source>
        <translation>Rutas</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="109"/>
        <source>Routes of an OD pair on the map: search its origin and destination, or browse the OD pairs one by one</source>
        <translation>Rutas de un par OD en el mapa: busque su origen y destino, o recorra los pares OD uno a uno</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="120"/>
        <source>Dynamic outputs</source>
        <translation>Resultados dinámicos</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="123"/>
        <source>Result layers of the dynamic assignment, shown on the map (written by Run dynamic)</source>
        <translation>Capas de resultados de la asignación dinámica, mostradas en el mapa (escritas por Calcular dinámico)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="140"/>
        <source>Aggregated</source>
        <translation>Agregado</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="143"/>
        <source>Indicators of the whole simulation, by cell</source>
        <translation>Indicadores de toda la simulación, por celda</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="178"/>
        <source>Animated</source>
        <translation>Animado</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="184"/>
        <source>Video</source>
        <translation>Vídeo</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="194"/>
        <source>Previous time step</source>
        <translation>Paso de tiempo anterior</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="201"/>
        <source>Plays the evolution of the density with time on the map (stop: the same button)</source>
        <translation>Reproduce la evolución de la densidad en el tiempo en el mapa (parar: el mismo botón)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="208"/>
        <source>Next time step</source>
        <translation>Paso de tiempo siguiente</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="215"/>
        <source>Restarts the video from the first time step</source>
        <translation>Reinicia el vídeo desde el primer paso de tiempo</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="239"/>
        <source>Clears the time label on the map</source>
        <translation>Borra la etiqueta de tiempo del mapa</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="246"/>
        <source>Video settings</source>
        <translation>Configuración del vídeo</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="259"/>
        <source>Time step shown on the map (follows the video)</source>
        <translation>Paso de tiempo mostrado en el mapa (sigue el vídeo)</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="275"/>
        <source>00:00:00</source>
        <translation>00:00:00</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="287"/>
        <source>Time series</source>
        <translation>Series temporales</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="290"/>
        <source>Outputs of the cells selected on the map, along the simulation</source>
        <translation>Resultados de las celdas seleccionadas en el mapa, a lo largo de la simulación</translation>
    </message>
    <message>
        <location filename="../modules/results/tab_results.ui" line="302"/>
        <source>Outputs plotted (several: two Y axes by unit)</source>
        <translation>Resultados representados (varios: dos ejes Y por unidad)</translation>
    </message>
</context>
<context>
    <name>TabRoutes</name>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="29"/>
        <source>Help on the routes</source>
        <translation>Ayuda sobre las rutas</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="41"/>
        <source>Current routes</source>
        <translation>Rutas actuales</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="44"/>
        <source>The routes of the route choice: compute them, then browse the OD pairs on the map</source>
        <translation>Las rutas de la elección de ruta: calcúlelas y recorra los pares OD en el mapa</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="52"/>
        <source>Compute routes</source>
        <translation>Calcular rutas</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="55"/>
        <source>Run the route choice and show the routes on the map</source>
        <translation>Ejecutar la elección de ruta y mostrar las rutas en el mapa</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="77"/>
        <source>Paths of the route choice: select a row to show the routes of its OD pair on the map</source>
        <translation>Caminos de la elección de ruta: seleccione una fila para mostrar las rutas de su par OD en el mapa</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="96"/>
        <source>Forced routes</source>
        <translation>Rutas forzadas</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="99"/>
        <source>Paths forced through points: they replace the paths of the algorithm for their OD pair</source>
        <translation>Caminos forzados por puntos: reemplazan los caminos del algoritmo para su par OD</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="107"/>
        <source>Add a forced path (for the OD pair shown above, else for the first OD pair)</source>
        <translation>Añadir un camino forzado (para el par OD mostrado arriba, si no para el primer par OD)</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="114"/>
        <source>Remove the selected forced path</source>
        <translation>Quitar el camino forzado seleccionado</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="121"/>
        <source>Previous forced path</source>
        <translation>Camino forzado anterior</translation>
    </message>
    <message>
        <location filename="../modules/routes/tab_routes.ui" line="128"/>
        <source>Next forced path</source>
        <translation>Camino forzado siguiente</translation>
    </message>
</context>
<context>
    <name>TabRun</name>
    <message>
        <location filename="../modules/run/tab_run.ui" line="35"/>
        <source>Help on the static and dynamic parameters</source>
        <translation>Ayuda sobre los parámetros estáticos y dinámicos</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="47"/>
        <source>Static parameters</source>
        <translation>Parámetros estáticos</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="55"/>
        <source>Route choice algorithm:</source>
        <translation>Algoritmo de elección de ruta:</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="74"/>
        <source>by travel time</source>
        <translation>por tiempo de viaje</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="77"/>
        <source>Shortest path in travel time (free speeds)</source>
        <translation>Camino más corto en tiempo de viaje (velocidades libres)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="84"/>
        <source>by distance</source>
        <translation>por distancia</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="87"/>
        <source>Shortest path in length</source>
        <translation>Camino más corto en longitud</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="113"/>
        <source>Help on the route choice</source>
        <translation>Ayuda sobre la elección de ruta</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="125"/>
        <source>Save route file</source>
        <translation>Guardar archivo de rutas</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="141"/>
        <source>Max number of paths per OD:</source>
        <translation>Número máx. de caminos por OD:</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="148"/>
        <source>Maximum number of paths of an OD pair</source>
        <translation>Número máximo de caminos de un par OD</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="170"/>
        <source>Share (%) of the demand of each OD pair on its 1st, 2nd... path (sum: 100 %)</source>
        <translation>Proporción (%) de la demanda de cada par OD en su 1.er, 2.º... camino (suma: 100 %)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="177"/>
        <source>Scale the shares to sum to 100 %, keeping their proportions</source>
        <translation>Escalar las proporciones para que sumen 100 %, conservando sus relaciones</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="180"/>
        <source>100 %</source>
        <translation>100 %</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="187"/>
        <source>Help on the split of the demand between the paths</source>
        <translation>Ayuda sobre el reparto de la demanda entre los caminos</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="219"/>
        <source>Use forced routes</source>
        <translation>Usar las rutas forzadas</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="222"/>
        <source>The paths forced through points (Routes tab) replace the paths of the algorithm for their OD pair. Unticked: the algorithm only</source>
        <translation>Los caminos forzados por puntos (pestaña Rutas) reemplazan los caminos del algoritmo para su par OD. Sin marcar: solo el algoritmo</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="232"/>
        <source>Dynamic parameters</source>
        <translation>Parámetros dinámicos</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="238"/>
        <source>Use Stop &amp;&amp; Go</source>
        <translation>Usar el Stop &amp;&amp; Go</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="241"/>
        <source>The stop and go cycles defined in the Stop and go tab close and open links during the simulation. Unticked: they are ignored</source>
        <translation>Los ciclos de stop and go definidos en la pestaña Stop and go cierran y abren enlaces durante la simulación. Sin marcar: se ignoran</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="264"/>
        <source>Advanced simulation settings: max simulation time and time step (automatic or set by hand), levels of service...</source>
        <translation>Parámetros avanzados de la simulación: tiempo máximo de simulación y paso de tiempo (automáticos o manuales), niveles de servicio...</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="274"/>
        <source>Help on the simulation time step and the max simulation time (automatic: advanced settings)</source>
        <translation>Ayuda sobre el paso de tiempo y el tiempo máximo de simulación (automáticos: parámetros avanzados)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="289"/>
        <source>Run multiple scenarios?</source>
        <translation>¿Ejecutar varios escenarios?</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="292"/>
        <source>Tick the scenarios to run in the scenario list</source>
        <translation>Marque los escenarios que se van a ejecutar en la lista de escenarios</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="315"/>
        <source>Run static</source>
        <translation>Calcular estático</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="318"/>
        <source>Route choice and static assignment (static assignment layers)</source>
        <translation>Elección de ruta y asignación estática (capas de asignación estática)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="325"/>
        <source>Run dynamic</source>
        <translation>Calcular dinámico</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="328"/>
        <source>Static assignment (its layers) then dynamic assignment (dynamic layer: animation, time series)</source>
        <translation>Asignación estática (sus capas) y luego asignación dinámica (capa dinámica: animación, series temporales)</translation>
    </message>
    <message>
        <location filename="../modules/run/tab_run.ui" line="346"/>
        <source>Cancel</source>
        <translation>Cancelar</translation>
    </message>
</context>
<context>
    <name>TabScenario</name>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="17"/>
        <source>New scenario</source>
        <translation>Nuevo escenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="284"/>
        <source>Name:</source>
        <translation>Nombre:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="157"/>
        <source>Type:</source>
        <translation>Tipo:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="45"/>
        <source>Start:</source>
        <translation>Inicio:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="54"/>
        <source>Empty</source>
        <translation>Vacío</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="64"/>
        <source>Copy the inputs and settings of a scenario (not its results); its type is kept</source>
        <translation>Copiar las entradas y la configuración de un escenario (no sus resultados); se conserva su tipo</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="67"/>
        <source>Copy of</source>
        <translation>Copia de</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="88"/>
        <source>Network (lines)</source>
        <translation>Red (líneas)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="96"/>
        <source>OD nodes (points)</source>
        <translation>Nodos OD (puntos)</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="129"/>
        <source>Create</source>
        <translation>Crear</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="189"/>
        <source>Cancel</source>
        <translation>Cancelar</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="148"/>
        <source>Scenario</source>
        <translation>Escenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="182"/>
        <source>Apply</source>
        <translation>Aplicar</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="202"/>
        <source>OD nodes:</source>
        <translation>Nodos OD:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="248"/>
        <source>Change source</source>
        <translation>Cambiar la fuente</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="219"/>
        <source>Network:</source>
        <translation>Red:</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="255"/>
        <source>Change scenario name</source>
        <translation>Cambiar el nombre del escenario</translation>
    </message>
    <message>
        <location filename="../modules/scenario/tab_scenario.ui" line="294"/>
        <source>Chosen at creation: the input layers depend on it</source>
        <translation>Elegido en la creación: las capas de entrada dependen de él</translation>
    </message>
</context>
<context>
    <name>TabStaticBehaviour</name>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="17"/>
        <source>Speed / density curves (route choice)</source>
        <translation>Curvas velocidad / densidad (elección de ruta)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="25"/>
        <source>Default</source>
        <translation>Por defecto</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="28"/>
        <source>Replaces the curves with the default curves of the scenario type (templates/curves)</source>
        <translation>Reemplaza las curvas por las curvas por defecto del tipo de escenario (templates/curves)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="35"/>
        <source>Import...</source>
        <translation>Importar...</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="38"/>
        <source>Replaces the curves with those of a csv file (densities in rows, section types in columns)</source>
        <translation>Reemplaza las curvas por las de un archivo csv (densidades en filas, tipos de tramo en columnas)</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="45"/>
        <source>Export...</source>
        <translation>Exportar...</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="48"/>
        <source>Saves the curves as a csv file</source>
        <translation>Guarda las curvas como archivo csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/tab_static_behaviour.ui" line="68"/>
        <source>Help on the speed / density curves</source>
        <translation>Ayuda sobre las curvas velocidad / densidad</translation>
    </message>
</context>
<context>
    <name>TabStopAndGo</name>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="17"/>
        <source>Stop and go links</source>
        <translation>Enlaces de stop and go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="25"/>
        <source>Stop and go id: </source>
        <translation>Id de stop and go: </translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="38"/>
        <source>Value of the field stop_and_go_id (added to the network layer if it is not there): the links with the same id are closed and opened together</source>
        <translation>Valor del campo stop_and_go_id (añadido a la capa de red si no existe): los enlaces con el mismo id se cierran y se abren juntos</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="45"/>
        <source>Set id to selected links</source>
        <translation>Asignar el id a los enlaces seleccionados</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="48"/>
        <source>Sets the stop_and_go_id of the links selected in the network layer of the scenario</source>
        <translation>Asigna el stop_and_go_id de los enlaces seleccionados en la capa de red del escenario</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="55"/>
        <source>Show stop and go sections: the sections that have a stop and go id on the map, a circle at the middle of the section with its id (same colour for the ids of a cycle)</source>
        <translation>Mostrar los tramos de stop and go: los tramos que tienen un id de stop and go en el mapa, un círculo en el centro del tramo con su id (mismo color para los ids de un ciclo)</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="75"/>
        <source>Help on stop and go</source>
        <translation>Ayuda sobre el stop and go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="103"/>
        <source>Remove them</source>
        <translation>Quitarlas</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="106"/>
        <source>Removes the rules by section name of the scenario (stop_and_go.csv)</source>
        <translation>Quita las reglas por nombre de tramo del escenario (stop_and_go.csv)</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="116"/>
        <source>Cycles</source>
        <translation>Ciclos</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="195"/>
        <source>HH:mm:ss</source>
        <translation>HH:mm:ss</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="158"/>
        <source>Time of the simulation at which the cycle starts</source>
        <translation>Tiempo de la simulación en el que empieza el ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="181"/>
        <source>Duration of the cycle, in its unit: it repeats until its end time</source>
        <translation>Duración del ciclo, en su unidad: se repite hasta su hora de fin</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="198"/>
        <source>Time of the simulation at which the cycle stops repeating; not filled (00:00:00): until the end of the simulation</source>
        <translation>Tiempo de la simulación en el que el ciclo deja de repetirse; sin rellenar (00:00:00): hasta el final de la simulación</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="205"/>
        <source>Add cycle</source>
        <translation>Añadir ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="239"/>
        <source>The cycles of the scenario (double-click a cell to edit it)</source>
        <translation>Los ciclos del escenario (doble clic en una celda para editarla)</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="249"/>
        <source>Stop and go management</source>
        <translation>Gestión del stop and go</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="257"/>
        <source>Cycle: </source>
        <translation>Ciclo: </translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="264"/>
        <source>Cycle whose phasing is shown</source>
        <translation>Ciclo cuyo fasaje se muestra</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="271"/>
        <source>Link: </source>
        <translation>Enlace: </translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="278"/>
        <source>The stop_and_go_id of the network layer</source>
        <translation>El stop_and_go_id de la capa de red</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="285"/>
        <source>Add links to the cycle</source>
        <translation>Añadir enlaces al ciclo</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="333"/>
        <source>Green: the links are open (go); red: closed. Move the rectangle in the middle of a row, or drag its edges, to set when it starts and stops. Right-click a row to switch between stop / go / stop and go / stop / go.</source>
        <translation>Verde: los enlaces están abiertos (go); rojo: cerrados. Mueva el rectángulo por el centro de una fila, o arrastre sus bordes, para fijar cuándo empieza y termina. Clic derecho en una fila para alternar entre stop / go / stop y go / stop / go.</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="124"/>
        <source>Unit:</source>
        <translation>Unidad:</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="134"/>
        <source>Name:</source>
        <translation>Nombre:</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="148"/>
        <source>Start time:</source>
        <translation>Hora de inicio:</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="165"/>
        <source>Duration (seconds):</source>
        <translation>Duración (segundos):</translation>
    </message>
    <message>
        <location filename="../modules/stop_and_go/tab_stop_and_go.ui" line="188"/>
        <source>End time:</source>
        <translation>Hora de fin:</translation>
    </message>
</context>
<context>
    <name>TableEditor</name>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="41"/>
        <source>Add a row</source>
        <translation>Añadir una fila</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="48"/>
        <source>Remove the selected rows</source>
        <translation>Quitar las filas seleccionadas</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="55"/>
        <source>Add a column</source>
        <translation>Añadir una columna</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="58"/>
        <source>+ col</source>
        <translation>+ col</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="65"/>
        <source>Remove the selected columns</source>
        <translation>Quitar las columnas seleccionadas</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="68"/>
        <source>- col</source>
        <translation>- col</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="88"/>
        <source>Import a csv file</source>
        <translation>Importar un archivo csv</translation>
    </message>
    <message>
        <location filename="../modules/behaviour/table_editor.ui" line="95"/>
        <source>Export as a csv file</source>
        <translation>Exportar como archivo csv</translation>
    </message>
</context>
<context>
    <name>VideoSettings</name>
    <message>
        <location filename="../modules/results/video_settings.ui" line="14"/>
        <source>Video settings</source>
        <translation>Configuración del vídeo</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="22"/>
        <source>Video speed (time steps per second):</source>
        <translation>Velocidad del vídeo (pasos de tiempo por segundo):</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="29"/>
        <source>The map shows a new time step every 1 / video speed seconds</source>
        <translation>El mapa muestra un nuevo paso de tiempo cada 1 / velocidad del vídeo segundos</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="45"/>
        <source>Start time:</source>
        <translation>Hora de inicio:</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="52"/>
        <source>The time label of the map shows the simulation time from this time (08:00:00: 08:00:00, 08:00:01...)</source>
        <translation>La etiqueta de tiempo del mapa muestra el tiempo de simulación a partir de esta hora (08:00:00: 08:00:00, 08:00:01...)</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="55"/>
        <source>HH:mm:ss</source>
        <translation>HH:mm:ss</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="62"/>
        <source>Time label position:</source>
        <translation>Posición de la etiqueta de tiempo:</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="69"/>
        <source>Position of the time label on the map</source>
        <translation>Posición de la etiqueta de tiempo en el mapa</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="76"/>
        <source>Dots</source>
        <translation>Puntos</translation>
    </message>
    <message>
        <location filename="../modules/results/video_settings.ui" line="79"/>
        <source>Dots moving along the links, beside the density colours: the flow, faster when it is free, nearly still in a jam (schematic: not the people or the vehicles)</source>
        <translation>Puntos que se mueven a lo largo de los enlaces, junto a los colores de densidad: el flujo, más rápido cuando es libre, casi inmóvil en un atasco (esquemático: no son las personas ni los vehículos)</translation>
    </message>
</context>
</TS>

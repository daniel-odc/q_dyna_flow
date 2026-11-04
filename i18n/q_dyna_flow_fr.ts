<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1">
<context>
    <name>QDynaFlow</name>
    <message>
        <location filename="../engine/cells.py" line="62"/>
        <source>A path goes twice through the same cell (U-turn or loop).</source>
        <translation>Un chemin passe deux fois par la même cellule (demi-tour ou boucle).</translation>
    </message>
    <message>
        <location filename="../engine/demand.py" line="39"/>
        <source>Field {field} not found in the OD-node layer.</source>
        <translation>Champ {field} introuvable dans la couche des nœuds OD.</translation>
    </message>
    <message>
        <location filename="../engine/demand.py" line="70"/>
        <source>The profile interval ({interval:.0f} s) is shorter than the time step.</source>
        <translation>L'intervalle des profils ({interval:.0f} s) est plus court que le pas de temps.</translation>
    </message>
    <message>
        <location filename="../engine/errors.py" line="18"/>
        <source>No route for OD pair(s): {pairs}</source>
        <translation>Aucun itinéraire pour le(s) couple(s) OD : {pairs}</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="63"/>
        <source>The layers have different CRSs: {layers}.</source>
        <translation>Les couches ont des SCR différents : {layers}.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="67"/>
        <source>no CRS</source>
        <translation>aucun SCR</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="67"/>
        <source>The layers are in {layers_crs}, the project CRS is {crs}.</source>
        <translation>Les couches sont en {layers_crs}, le SCR du projet est {crs}.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="110"/>
        <source>Field {field} not found in the network layer.</source>
        <translation>Champ {field} introuvable dans la couche du réseau.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="113"/>
        <source>The network must contain single lines (a multi-part section was found).</source>
        <translation>Le réseau doit contenir des lignes simples (un tronçon multi-parties a été trouvé).</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="132"/>
        <source>{field} must be positive on every section (section {section}).</source>
        <translation>{field} doit être positif sur chaque tronçon (tronçon {section}).</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="85"/>
        <source>{folder} is not a Q Dyna Flow project ({file} not found).</source>
        <translation>{folder} n'est pas un projet Q Dyna Flow ({file} introuvable).</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="92"/>
        <source>Project {name}: CRS {crs}, from its layers.</source>
        <translation>Projet {name} : SCR {crs}, repris de ses couches.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="316"/>
        <source>Scenario {name}: {error}</source>
        <translation>Scénario {name} : {error}</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="264"/>
        <source>A scenario named &quot;{name}&quot; already exists.</source>
        <translation>Un scénario nommé « {name} » existe déjà.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="267"/>
        <source>&quot;{name}&quot; is not a valid scenario name: it cannot be &quot;{reserved}&quot;, contain {characters} or end with a space or a dot.</source>
        <translation>« {name} » n'est pas un nom de scénario valide : il ne peut pas être « {reserved} », contenir {characters} ni se terminer par une espace ou un point.</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="144"/>
        <source>Paths {paths} go back on the same section (check the manual paths).</source>
        <translation>Les chemins {paths} reviennent sur le même tronçon (vérifier les chemins manuels).</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="63"/>
        <source>Unknown scenario type &quot;{type}&quot; (types: {types}).</source>
        <translation>Type de scénario inconnu « {type} » (types : {types}).</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="79"/>
        <source>Scenario {name}: the network and OD-node layers are not defined.</source>
        <translation>Scénario {name} : les couches du réseau et des nœuds OD ne sont pas définies.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="186"/>
        <source>Profile {profile} is not in the profile list.</source>
        <translation>Le profil {profile} n'est pas dans la liste des profils.</translation>
    </message>
    <message>
        <location filename="../engine/scenario.py" line="194"/>
        <source>{name}: clearance time {time:.0f} s</source>
        <translation>{name} : temps d'évacuation {time:.0f} s</translation>
    </message>
    <message>
        <location filename="../engine/simulation.py" line="105"/>
        <source>{people:.0f} people are still in the network at the end of the simulation: increase the simulation time.</source>
        <translation>{people:.0f} personnes sont encore dans le réseau à la fin de la simulation : augmenter la durée de simulation.</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow.py" line="181"/>
        <source>&amp;Q Dyna Flow</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <location filename="../q_dyna_flow.py" line="147"/>
        <source>Q Dyna Flow</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="103"/>
        <source>Project</source>
        <translation>Projet</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="103"/>
        <source>New project...</source>
        <translation>Nouveau projet...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="104"/>
        <source>Open project...</source>
        <translation>Ouvrir un projet...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="105"/>
        <source>Import a SENSE project...</source>
        <translation>Importer un projet SENSE...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="106"/>
        <source>Close</source>
        <translation>Fermer</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="114"/>
        <source>Help</source>
        <translation>Aide</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="114"/>
        <source>User guide</source>
        <translation>Guide d'utilisation</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="122"/>
        <source>View</source>
        <translation>Affichage</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="123"/>
        <source>Scenario list</source>
        <translation>Liste des scénarios</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="176"/>
        <source>Project not loaded: {error}</source>
        <translation>Projet non chargé : {error}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="179"/>
        <source>Project {folder}: {count} scenario(s)</source>
        <translation>Projet {folder} : {count} scénario(s)</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="196"/>
        <source>This folder already holds a project: replace its project file?</source>
        <translation>Ce dossier contient déjà un projet : remplacer son fichier projet ?</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="203"/>
        <source>Folder of the project</source>
        <translation>Dossier du projet</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="208"/>
        <source>SENSE project folder (scenarios in sub folders)</source>
        <translation>Dossier du projet SENSE (scénarios dans des sous-dossiers)</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="209"/>
        <source>Folder of the new Q Dyna Flow project</source>
        <translation>Dossier du nouveau projet Q Dyna Flow</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="223"/>
        <source>Project not saved: {error}</source>
        <translation>Projet non enregistré : {error}</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="260"/>
        <source>No project: create or open one.</source>
        <translation>Aucun projet : en créer ou en ouvrir un.</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="59"/>
        <source>Scenario name:</source>
        <translation>Nom du scénario :</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="179"/>
        <source>{name} - copy</source>
        <translation>{name} - copie</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="78"/>
        <source>Rename scenario</source>
        <translation>Renommer le scénario</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="87"/>
        <source>Delete the scenario &quot;{name}&quot; and its results?</source>
        <translation>Supprimer le scénario « {name} » et ses résultats ?</translation>
    </message>
    <message>
        <location filename="../tab_01_project.py" line="63"/>
        <source>Folder of the new project (empty folder)</source>
        <translation>Dossier du nouveau projet (dossier vide)</translation>
    </message>
    <message>
        <location filename="../tab_01_project.py" line="70"/>
        <source>Select the CRS and the folder of the project.</source>
        <translation>Choisir le SCR et le dossier du projet.</translation>
    </message>
    <message>
        <location filename="../tab_01_project.py" line="109"/>
        <source>{count} scenario(s). Select a scenario in the list to edit it.</source>
        <translation>{count} scénario(s). Sélectionner un scénario dans la liste pour le modifier.</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="78"/>
        <source>Id</source>
        <translation>Id</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="81"/>
        <source>Name</source>
        <translation>Nom</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="114"/>
        <source>Initial population</source>
        <translation>Population initiale</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="81"/>
        <source>Network not valid: {error}</source>
        <translation>Réseau non valide : {error}</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="110"/>
        <source>Scenario {name}: layer {layer} not found.</source>
        <translation>Scénario {name} : couche {layer} introuvable.</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="35"/>
        <source>People from each origin (rows) to each destination (columns), identified by their OD id.</source>
        <translation>Personnes de chaque origine (lignes) vers chaque destination (colonnes), identifiées par leur id OD.</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="37"/>
        <source>Demand profile (row number of the Profiles table, from 0) used by each OD pair.</source>
        <translation>Profil de demande (numéro de ligne de la table Profils, à partir de 0) utilisé par chaque couple OD.</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="39"/>
        <source>One row per profile (numbered from 0), one column per interval labelled by its start time (minutes). Values: share of the OD demand entering during the interval (100 % enters at the start of the interval).</source>
        <translation>Une ligne par profil (numérotés à partir de 0), une colonne par intervalle, nommée par son heure de début (minutes). Valeurs : part de la demande OD entrant pendant l'intervalle (100 % entre au début de l'intervalle).</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="64"/>
        <source>Define the OD-node layer first (Network tab).</source>
        <translation>Définir d'abord la couche des nœuds OD (onglet Réseau).</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="80"/>
        <source>Total demand: {total:,.0f} people</source>
        <translation>Demande totale : {total:,.0f} personnes</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="83"/>
        <source>Profiles not summing to 100 %: {profiles}</source>
        <translation>Profils dont la somme ne fait pas 100 % : {profiles}</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="83"/>
        <source>Every profile sums to 100 %.</source>
        <translation>La somme de chaque profil fait 100 %.</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="87"/>
        <source>Profiles not defined: {profiles}</source>
        <translation>Profils non définis : {profiles}</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="102"/>
        <source>from \ to</source>
        <translation>de \ vers</translation>
    </message>
    <message>
        <location filename="../tab_04_demand.py" line="104"/>
        <source>profile \ min</source>
        <translation>profil \ min</translation>
    </message>
    <message>
        <location filename="../tab_05_behaviour.py" line="79"/>
        <source>density \ share</source>
        <translation>densité \ part</translation>
    </message>
    <message>
        <location filename="../tab_05_behaviour.py" line="83"/>
        <source>Flow / density curve</source>
        <translation>Courbe débit / densité</translation>
    </message>
    <message>
        <location filename="../tab_05_behaviour.py" line="83"/>
        <source>Section type (TYPE field):</source>
        <translation>Type de tronçon (champ TYPE) :</translation>
    </message>
    <message>
        <location filename="../tab_05_behaviour.py" line="94"/>
        <source>Remove the flow / density curve of the type {type}?</source>
        <translation>Supprimer la courbe débit / densité du type {type} ?</translation>
    </message>
    <message>
        <location filename="../tab_05_behaviour.py" line="115"/>
        <source>density \ type</source>
        <translation>densité \ type</translation>
    </message>
    <message>
        <location filename="../tab_06_routes.py" line="41"/>
        <source>Paths forced through points (x y; x y...) for an OD pair: they replace the computed paths of the pair.</source>
        <translation>Chemins forcés par des points (x y; x y...) pour un couple OD : ils remplacent les chemins calculés du couple.</translation>
    </message>
    <message>
        <location filename="../tab_06_routes.py" line="62"/>
        <source>Split coefficients: numbers separated by commas.</source>
        <translation>Coefficients de répartition : nombres séparés par des virgules.</translation>
    </message>
    <message>
        <location filename="../tab_07_stop_and_go.py" line="52"/>
        <source>Invalid value: {error}</source>
        <translation>Valeur non valide : {error}</translation>
    </message>
    <message>
        <location filename="../tab_06_routes.py" line="105"/>
        <source>Route choice failed: {error}</source>
        <translation>Échec du choix d'itinéraire : {error}</translation>
    </message>
    <message>
        <location filename="../tab_06_routes.py" line="108"/>
        <source>{name} - routes</source>
        <translation>{name} - itinéraires</translation>
    </message>
    <message>
        <location filename="../tab_06_routes.py" line="146"/>
        <source>{paths} paths, {people:,.0f} people</source>
        <translation>{paths} chemins, {people:,.0f} personnes</translation>
    </message>
    <message>
        <location filename="../tab_07_stop_and_go.py" line="37"/>
        <source>From start to end (minutes, end &quot;inf&quot; = until the end), the sections with this name are closed during &quot;stop&quot; minutes then open during &quot;go&quot; minutes.</source>
        <translation>Du début à la fin (minutes, fin « inf » = jusqu'à la fin), les tronçons de ce nom sont fermés pendant « stop » minutes puis ouverts pendant « go » minutes.</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="64"/>
        <source>Levels of service: the 6 upper densities of A to F, separated by commas.</source>
        <translation>Niveaux de service : les 6 densités maximales de A à F, séparées par des virgules.</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="90"/>
        <source>Check the scenarios to run.</source>
        <translation>Cocher les scénarios à calculer.</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="100"/>
        <source>Running {names}...</source>
        <translation>Calcul de {names}...</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="141"/>
        <source>{name}: failed ({error})</source>
        <translation>{name} : échec ({error})</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="145"/>
        <source>{name}: clearance time {time}</source>
        <translation>{name} : temps d'évacuation {time}</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="145"/>
        <source>{name}: static assignment, max {people:,.0f} people on a section</source>
        <translation>{name} : affectation statique, max {people:,.0f} personnes sur un tronçon</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="156"/>
        <source>Cancelled.</source>
        <translation>Annulé.</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="31"/>
        <source>static assignment</source>
        <translation>affectation statique</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="32"/>
        <source>static assignment per direction</source>
        <translation>affectation statique par sens</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="91"/>
        <source>yes</source>
        <translation>oui</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="91"/>
        <source>no</source>
        <translation>non</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="93"/>
        <source>People x time at level of service {los}</source>
        <translation>Personnes x temps au niveau de service {los}</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="95"/>
        <source>Indicator</source>
        <translation>Indicateur</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="95"/>
        <source>Value</source>
        <translation>Valeur</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="140"/>
        <source>Load the layers and select cells on the map.</source>
        <translation>Charger les couches et sélectionner des cellules sur la carte.</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="146"/>
        <source>No time series (dynamic results not written?): {error}</source>
        <translation>Aucune série temporelle (résultats dynamiques non écrits ?) : {error}</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="154"/>
        <source>cell {cell}</source>
        <translation>cellule {cell}</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="155"/>
        <source>Time (min)</source>
        <translation>Temps (min)</translation>
    </message>
    <message>
        <location filename="../table_editor.py" line="164"/>
        <source>Import a csv file</source>
        <translation>Importer un fichier csv</translation>
    </message>
    <message>
        <location filename="../table_editor.py" line="172"/>
        <source>Export as a csv file</source>
        <translation>Exporter en fichier csv</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="87"/>
        <source>Version {version}</source>
        <translation>Version {version}</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="88"/>
        <source>&lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;All&lt;/a&gt; icons by &lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Icons8&lt;/a&gt;</source>
        <translation>&lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Toutes&lt;/a&gt; les icônes par &lt;a target=&quot;_blank&quot; href=&quot;https://icons8.com&quot;&gt;Icons8&lt;/a&gt;</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="89"/>
        <source>Author: &lt;a target=&quot;_blank&quot; href=&quot;https://www.open-dc.com&quot;&gt; OpenDC &lt;/a&gt;(info@open-dc.com)</source>
        <translation>Auteur : &lt;a target=&quot;_blank&quot; href=&quot;https://www.open-dc.com&quot;&gt; OpenDC &lt;/a&gt;(info@open-dc.com)</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="95"/>
        <source>CSV files (*.csv)</source>
        <translation>Fichiers CSV (*.csv)</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="138"/>
        <source>Paths</source>
        <translation>Chemins</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="139"/>
        <source>People assigned</source>
        <translation>Personnes affectées</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="143"/>
        <source>Max static assignment on a section (ppl)</source>
        <translation>Affectation statique max sur un tronçon (pers.)</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="144"/>
        <source>Clearance time</source>
        <translation>Temps d'évacuation</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="145"/>
        <source>Opposite flows blocked</source>
        <translation>Flux opposés bloqués</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="146"/>
        <source>Peak time</source>
        <translation>Heure du pic</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="147"/>
        <source>People in the network at peak time</source>
        <translation>Personnes dans le réseau au pic</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="148"/>
        <source>Max people queuing</source>
        <translation>Personnes en file d'attente max</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="149"/>
        <source>Time with queues</source>
        <translation>Durée avec files d'attente</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="53"/>
        <source>Settings file {path} not read ({error}): default settings.</source>
        <translation>Fichier de paramètres {path} non lu ({error}) : paramètres par défaut.</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="68"/>
        <source>Settings not saved in {path}: {error}</source>
        <translation>Paramètres non enregistrés dans {path} : {error}</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="122"/>
        <source>Same as QGIS</source>
        <translation>Comme QGIS</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="120"/>
        <source>Light</source>
        <translation>Clair</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="120"/>
        <source>Dark</source>
        <translation>Sombre</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="127"/>
        <source>Saved in:</source>
        <translation>Enregistrés dans :</translation>
    </message>
    <message>
        <location filename="../plugin_settings.py" line="138"/>
        <source>The language will change at the next start of the plugin (Plugin Reloader or QGIS restart).</source>
        <translation>La langue changera au prochain démarrage de l'extension (Plugin Reloader ou redémarrage de QGIS).</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="108"/>
        <source>Settings</source>
        <translation>Paramètres</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="108"/>
        <source>Plugin settings...</source>
        <translation>Paramètres de l'extension...</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="90"/>
        <source>Width</source>
        <translation>Largeur</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="94"/>
        <source>Number of lanes</source>
        <translation>Nombre de voies</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="129"/>
        <source>Max density</source>
        <translation>Densité max</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="99"/>
        <source>Flow rate 1 way</source>
        <translation>Débit 1 sens</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="102"/>
        <source>Flow rate 2 ways</source>
        <translation>Débit 2 sens</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="108"/>
        <source>Free speed</source>
        <translation>Vitesse libre</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="111"/>
        <source>Area</source>
        <translation>Surface</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="120"/>
        <source>Z start</source>
        <translation>Z début</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="123"/>
        <source>Z end</source>
        <translation>Z fin</translation>
    </message>
    <message>
        <location filename="../tab_05_behaviour.py" line="27"/>
        <source>Share of the free speed kept as a function of the static density (rows, {unit}), one column per section type. Types without curve keep their speed.</source>
        <translation>Part de la vitesse libre conservée en fonction de la densité statique (lignes, {unit}), une colonne par type de tronçon. Les types sans courbe gardent leur vitesse.</translation>
    </message>
    <message>
        <location filename="../tab_05_behaviour.py" line="29"/>
        <source>Factor applied to the flow and the speed as a function of the density (rows, {unit}) and of the share of people walking in the direction (columns, 0 to 1). Used with &quot;Speed function of density&quot; (Run tab).</source>
        <translation>Facteur appliqué au débit et à la vitesse en fonction de la densité (lignes, {unit}) et de la part des personnes marchant dans le sens (colonnes, 0 à 1). Utilisé avec « Vitesse fonction de la densité » (onglet Calcul).</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="192"/>
        <source>Levels of service A to F ({unit}):</source>
        <translation>Niveaux de service A à F ({unit}) :</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="34"/>
        <source>Population</source>
        <translation>Population</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="34"/>
        <source>Density</source>
        <translation>Densité</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="34"/>
        <source>Queue</source>
        <translation>File d'attente</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="130"/>
        <source>Density at peak time</source>
        <translation>Densité au pic</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="131"/>
        <source>Max population</source>
        <translation>Population max</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="132"/>
        <source>Max flow rate</source>
        <translation>Débit max</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="133"/>
        <source>Max queue</source>
        <translation>File d'attente max</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="301"/>
        <source>ppl</source>
        <translation>pers.</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="301"/>
        <source>veh</source>
        <translation>véh.</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="301"/>
        <source>lane</source>
        <translation>voie</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="301"/>
        <source>ppl/m/min</source>
        <translation>pers./m/min</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="301"/>
        <source>veh/km/lane</source>
        <translation>véh./km/voie</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="301"/>
        <source>veh/h/lane</source>
        <translation>véh./h/voie</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="301"/>
        <source>ppl/sqm</source>
        <translation>pers./m2</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="134"/>
        <source>&quot;{name}&quot; is not a valid layer name.</source>
        <translation>« {name} » n'est pas un nom de couche valide.</translation>
    </message>
    <message>
        <location filename="../engine/project.py" line="136"/>
        <source>The layer {name} already exists in the project.</source>
        <translation>La couche {name} existe déjà dans le projet.</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="58"/>
        <source>Import the network layer (lines)</source>
        <translation>Importer la couche du réseau (lignes)</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="58"/>
        <source>Import the OD-node layer (points)</source>
        <translation>Importer la couche des nœuds OD (points)</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="61"/>
        <source>Standard field</source>
        <translation>Champ standard</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="61"/>
        <source>Field of the file</source>
        <translation>Champ du fichier</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="112"/>
        <source>GIS file to import</source>
        <translation>Fichier SIG à importer</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="123"/>
        <source>File not read: {error}</source>
        <translation>Fichier non lu : {error}</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="305"/>
        <source>Layer not read: {error}</source>
        <translation>Couche non lue : {error}</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="145"/>
        <source>This layer has no lines ({geometry}).</source>
        <translation>Cette couche n'a pas de lignes ({geometry}).</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="145"/>
        <source>This layer has no points ({geometry}).</source>
        <translation>Cette couche n'a pas de points ({geometry}).</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="146"/>
        <source>no geometry</source>
        <translation>pas de géométrie</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="149"/>
        <source>{count} features, no CRS: the project CRS ({crs}) is assumed.</source>
        <translation>{count} entités, sans SCR : le SCR du projet ({crs}) est supposé.</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="152"/>
        <source>{count} features in {crs}: reprojected in the project CRS ({project}).</source>
        <translation>{count} entités en {crs} : reprojetées dans le SCR du projet ({project}).</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="156"/>
        <source>{count} features in the project CRS ({crs}).</source>
        <translation>{count} entités dans le SCR du projet ({crs}).</translation>
    </message>
    <message>
        <location filename="../layer_choice.py" line="113"/>
        <source>File: {file}</source>
        <translation>Fichier : {file}</translation>
    </message>
    <message>
        <location filename="../layer_choice.py" line="121"/>
        <source>The project has no layer of this kind: import or create one.</source>
        <translation>Le projet n'a pas de couche de ce genre : en importer ou en créer une.</translation>
    </message>
    <message>
        <location filename="../layer_choice.py" line="125"/>
        <source>Select the file to import (&quot;Browse...&quot;).</source>
        <translation>Choisir le fichier à importer (« Parcourir... »).</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="31"/>
        <source>Pedestrians</source>
        <translation>Piétons</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="31"/>
        <source>Cars</source>
        <translation>Voitures</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="31"/>
        <source>Abstracts</source>
        <translation>Abstraits</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="166"/>
        <source>scenario</source>
        <translation>scenario</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="223"/>
        <source>The network and OD-node layers must have different names.</source>
        <translation>Les couches du réseau et des nœuds OD doivent avoir des noms différents.</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="358"/>
        <source>No project: create or open one (menu Project).</source>
        <translation>Aucun projet : en créer ou en ouvrir un (menu Projet).</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="358"/>
        <source>No scenario: click + in the scenario list to create one.</source>
        <translation>Aucun scénario : cliquer sur + dans la liste des scénarios pour en créer un.</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="96"/>
        <source>GIS layers (*.gpkg *.shp *.dbf *.geojson *.json *.parquet *.fgb *.gml *.kml *.sqlite);;All files (*)</source>
        <translation>Couches SIG (*.gpkg *.shp *.dbf *.geojson *.json *.parquet *.fgb *.gml *.kml *.sqlite);;Tous les fichiers (*)</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="61"/>
        <source>Default value</source>
        <translation>Valeur par défaut</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="78"/>
        <source>Value of the field when not given by a field of the file</source>
        <translation>Valeur du champ quand aucun champ du fichier ne la donne</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="197"/>
        <source>Required fields without field of the file nor default value: {fields}.</source>
        <translation>Champs obligatoires sans champ du fichier ni valeur par défaut : {fields}.</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="200"/>
        <source>Every required field has a field of the file or a default value.</source>
        <translation>Chaque champ obligatoire a un champ du fichier ou une valeur par défaut.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="155"/>
        <source>{count} OD nodes are closer than the node tolerance ({tolerance:g} m), OD ids: {ids}.</source>
        <translation>{count} nœuds OD sont plus proches que la tolérance des nœuds ({tolerance:g} m), ids OD : {ids}.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="31"/>
        <source>The layer is in {layer_crs}, the project CRS is {crs}.</source>
        <translation>La couche est en {layer_crs}, le SCR du projet est {crs}.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="45"/>
        <source>The layer has no section.</source>
        <translation>La couche n'a aucun tronçon.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="54"/>
        <source>{count} features are not lines (ids: {ids}).</source>
        <translation>{count} entités ne sont pas des lignes (ids : {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="59"/>
        <source>{count} sections have several parts (ids: {ids}).</source>
        <translation>{count} tronçons ont plusieurs parties (ids : {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="64"/>
        <source>Required field {field} not found.</source>
        <translation>Champ obligatoire {field} introuvable.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="77"/>
        <source>{field}: {count} sections without a positive value (ids: {ids}).</source>
        <translation>{field} : {count} tronçons sans valeur positive (ids : {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="84"/>
        <source>Every section has a status ({field}): they are all ignored.</source>
        <translation>Chaque tronçon a un statut ({field}) : ils sont tous ignorés.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="87"/>
        <source>{count} sections have a status ({field}): they are ignored.</source>
        <translation>{count} tronçons ont un statut ({field}) : ils sont ignorés.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="92"/>
        <source>{count} sections share their id with another one (ids: {ids}).</source>
        <translation>{count} tronçons partagent leur id avec un autre (ids : {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="110"/>
        <source>The layer has no OD node.</source>
        <translation>La couche n'a aucun nœud OD.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="114"/>
        <source>{count} features are not points.</source>
        <translation>{count} entités ne sont pas des points.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="117"/>
        <source>Field {field} (OD ids) not found.</source>
        <translation>Champ {field} (ids OD) introuvable.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="122"/>
        <source>{count} OD nodes without OD id.</source>
        <translation>{count} nœuds OD sans id OD.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="132"/>
        <source>{count} OD nodes are closer than the node tolerance ({tolerance:g} m) (OD ids: {ids}).</source>
        <translation>{count} nœuds OD sont plus proches que la tolérance des nœuds ({tolerance:g} m) (ids OD : {ids}).</translation>
    </message>
    <message>
        <location filename="../scenario_list.py" line="83"/>
        <source>Scenario not renamed: {error}</source>
        <translation>Scénario non renommé : {error}</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="77"/>
        <source>Checks: {errors} error(s), {warnings} warning(s)</source>
        <translation>Contrôles : {errors} erreur(s), {warnings} avertissement(s)</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="78"/>
        <source>Checks: no issue found</source>
        <translation>Contrôles : aucun problème</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="80"/>
        <source>Error: {message}</source>
        <translation>Erreur : {message}</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="80"/>
        <source>Warning: {message}</source>
        <translation>Avertissement : {message}</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="124"/>
        <source>Apply</source>
        <translation>Appliquer</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="101"/>
        <source>Cancel</source>
        <translation>Annuler</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="292"/>
        <source>No layer.</source>
        <translation>Aucune couche.</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="295"/>
        <source>File {file} not found in the layers folder of the project.</source>
        <translation>Fichier {file} introuvable dans le dossier layers du projet.</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="125"/>
        <source>{count} duplicated node IDs: {ids}.</source>
        <translation>{count} ID de nœuds en double : {ids}.</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="136"/>
        <source>Drop duplicates</source>
        <translation>Supprimer les doublons</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="325"/>
        <source>Drop {count} duplicated OD nodes from {file}? The first node of each ID is kept; the layer is modified for every scenario using it.</source>
        <translation>Supprimer {count} nœuds OD en double de {file} ? Le premier nœud de chaque ID est conservé ; la couche est modifiée pour tous les scénarios qui l'utilisent.</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="331"/>
        <source>Nodes {nodes} have duplicates in their ID but have different locations. If you press &quot;Yes&quot;, you will lose the duplicated nodes.
If you press &quot;No&quot;, please rename the IDs before going further.</source>
        <translation>Les nœuds {nodes} ont des ID en double mais des positions différentes. Si vous cliquez sur « Oui », vous perdrez les nœuds en double.
Si vous cliquez sur « Non », renommez les ID avant d'aller plus loin.</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="341"/>
        <source>Duplicates not dropped: {error}</source>
        <translation>Doublons non supprimés : {error}</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="343"/>
        <source>{count} duplicated OD nodes dropped from {file}.</source>
        <translation>{count} nœuds OD en double supprimés de {file}.</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="61"/>
        <source>Keep field</source>
        <translation>Garder le champ</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="87"/>
        <source>Required field: always kept</source>
        <translation>Champ obligatoire : toujours gardé</translation>
    </message>
    <message>
        <location filename="../import_layer_dialog.py" line="87"/>
        <source>Untick to leave the field out of the imported layer</source>
        <translation>Décocher pour ne pas importer le champ dans la couche</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="172"/>
        <source>Loading the project...</source>
        <translation>Chargement du projet...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="199"/>
        <source>Creating the project...</source>
        <translation>Création du projet...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="211"/>
        <source>Importing the SENSE project...</source>
        <translation>Import du projet SENSE...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="237"/>
        <source>Renaming the scenario...</source>
        <translation>Renommage du scénario...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="246"/>
        <source>Loading the scenario...</source>
        <translation>Chargement du scénario...</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="214"/>
        <source>Creating the scenario...</source>
        <translation>Création du scénario...</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="266"/>
        <source>Updating the scenario...</source>
        <translation>Mise à jour du scénario...</translation>
    </message>
    <message>
        <location filename="../tab_02_scenario.py" line="336"/>
        <source>Dropping the duplicates...</source>
        <translation>Suppression des doublons...</translation>
    </message>
    <message>
        <location filename="../tab_06_routes.py" line="102"/>
        <source>Computing the routes...</source>
        <translation>Calcul des itinéraires...</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="114"/>
        <source>Running {name} ({index}/{count})...</source>
        <translation>Calcul de {name} ({index}/{count})...</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="121"/>
        <source>Stopping after the scenario running...</source>
        <translation>Arrêt après le scénario en cours...</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="97"/>
        <source>Loading the results...</source>
        <translation>Chargement des résultats...</translation>
    </message>
    <message>
        <location filename="../tab_09_results.py" line="135"/>
        <source>Reading the time series...</source>
        <translation>Lecture des séries temporelles...</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="82"/>
        <source>{count} OD pairs without route, {people:,.0f} people not assigned: {pairs}</source>
        <translation>{count} couples OD sans itinéraire, {people:,.0f} personnes non affectées : {pairs}</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="140"/>
        <source>OD pairs without route</source>
        <translation>Couples OD sans itinéraire</translation>
    </message>
    <message>
        <location filename="../engine/routes.py" line="85"/>
        <source>{count} OD pairs with the same origin and destination, {people:,.0f} people not assigned: {pairs}</source>
        <translation>{count} couples OD avec la même origine et destination, {people:,.0f} personnes non affectées : {pairs}</translation>
    </message>
    <message>
        <location filename="../tab_06_routes.py" line="112"/>
        <source>{people:,.0f} people are not assigned: {no_route} OD pairs without route, {same_od} with the same origin and destination (OD pairs listed in the log).</source>
        <translation>{people:,.0f} personnes ne sont pas affectées : {no_route} couples OD sans itinéraire, {same_od} avec la même origine et destination (couples OD listés dans le journal).</translation>
    </message>
    <message>
        <location filename="../tab_08_run.py" line="152"/>
        <source>{name}: {people:,.0f} people not assigned: {no_route} OD pairs without route, {same_od} with the same origin and destination (see the log)</source>
        <translation>{name} : {people:,.0f} personnes non affectées : {no_route} couples OD sans itinéraire, {same_od} avec la même origine et destination (voir le journal)</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="141"/>
        <source>OD pairs with the same origin and destination</source>
        <translation>Couples OD avec la même origine et destination</translation>
    </message>
    <message>
        <location filename="../zDeclarations.py" line="142"/>
        <source>People not assigned</source>
        <translation>Personnes non affectées</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="70"/>
        <source>{field}: {count} sections without a type (integer, {connector} = connector) (ids: {ids}).</source>
        <translation>{field} : {count} tronçons sans type (entier, {connector} = connecteur) (ids : {ids}).</translation>
    </message>
    <message>
        <location filename="../engine/checks.py" line="96"/>
        <source>No connector section (type {type}): the OD nodes are not connected.</source>
        <translation>Aucun tronçon connecteur (type {type}) : les nœuds OD ne sont pas reliés.</translation>
    </message>
    <message>
        <location filename="../engine/network.py" line="125"/>
        <source>{field} must be an integer, {connector} or more, on every section (section {section}).</source>
        <translation>{field} doit être un entier, {connector} ou plus, sur chaque tronçon (tronçon {section}).</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="79"/>
        <source>Identifier of the section</source>
        <translation>Identifiant du tronçon</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="82"/>
        <source>Name of the section (used by the stop and go rules)</source>
        <translation>Nom du tronçon (utilisé par les règles stop and go)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="84"/>
        <source>Status</source>
        <translation>Statut</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="85"/>
        <source>Status: the section is ignored when it is set</source>
        <translation>Statut : le tronçon est ignoré quand il est renseigné</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="87"/>
        <source>Type</source>
        <translation>Type</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="88"/>
        <source>Type of link (0: connector between an OD node and the network)</source>
        <translation>Type de lien (0 : connecteur entre un nœud OD et le réseau)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="91"/>
        <source>Width of the section</source>
        <translation>Largeur du tronçon</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="93"/>
        <source>Lanes</source>
        <translation>Voies</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="97"/>
        <source>Maximum density</source>
        <translation>Densité maximale</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="100"/>
        <source>Maximum flow rate, flows in one direction</source>
        <translation>Débit maximal, flux dans un sens</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="103"/>
        <source>Maximum flow rate, flows in both directions</source>
        <translation>Débit maximal, flux dans les deux sens</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="105"/>
        <source>Throughput</source>
        <translation>Débit</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="106"/>
        <source>Maximum throughput per lane</source>
        <translation>Débit maximal par voie</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="109"/>
        <source>Free speed (without congestion)</source>
        <translation>Vitesse libre (sans congestion)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="112"/>
        <source>Area of the section (default: length x width)</source>
        <translation>Surface du tronçon (par défaut : longueur x largeur)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="115"/>
        <source>People or vehicles in the section at time 0</source>
        <translation>Personnes ou véhicules sur le tronçon à l'instant 0</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="117"/>
        <source>One way</source>
        <translation>Sens unique</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="118"/>
        <source>One way: drawing direction only when it is set</source>
        <translation>Sens unique : sens de saisie seulement quand il est renseigné</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="121"/>
        <source>Altitude of the start of the section</source>
        <translation>Altitude du début du tronçon</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="124"/>
        <source>Altitude of the end of the section</source>
        <translation>Altitude de la fin du tronçon</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="126"/>
        <source>Static</source>
        <translation>Statique</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="127"/>
        <source>Static assignment, both directions</source>
        <translation>Affectation statique, deux sens</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="129"/>
        <source>Static 1</source>
        <translation>Statique 1</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="130"/>
        <source>Static assignment, drawing direction</source>
        <translation>Affectation statique, sens de saisie</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="132"/>
        <source>Static 2</source>
        <translation>Statique 2</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="133"/>
        <source>Static assignment, opposite direction</source>
        <translation>Affectation statique, sens opposé</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="135"/>
        <source>OD id</source>
        <translation>Id OD</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="136"/>
        <source>Id of the OD node (ids of the OD matrix)</source>
        <translation>Id du nœud OD (ids de la matrice OD)</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="315"/>
        <source>Connector</source>
        <translation>Connecteur</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="308"/>
        <source>Flat ground</source>
        <translation>Plat</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="309"/>
        <source>Ramp</source>
        <translation>Rampe</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="310"/>
        <source>Stairs</source>
        <translation>Escalier</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="311"/>
        <source>Escalator</source>
        <translation>Escalator</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="312"/>
        <source>Lift</source>
        <translation>Ascenseur</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="316"/>
        <source>Local road</source>
        <translation>Route locale</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="317"/>
        <source>Urban road</source>
        <translation>Route urbaine</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="318"/>
        <source>Main road</source>
        <translation>Route principale</translation>
    </message>
    <message>
        <location filename="../engine/config.py" line="319"/>
        <source>Highway</source>
        <translation>Autoroute</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="110"/>
        <source>Simulation settings...</source>
        <translation>Paramètres de simulation...</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="281"/>
        <source>Select a scenario first.</source>
        <translation>Sélectionner d'abord un scénario.</translation>
    </message>
    <message>
        <location filename="../qgis_layers.py" line="153"/>
        <source>{layer} not saved: {errors}</source>
        <translation>{layer} non enregistrée : {errors}</translation>
    </message>
    <message>
        <location filename="../simulation_settings.py" line="35"/>
        <source>Scenario: {name}</source>
        <translation>Scénario : {name}</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="346"/>
        <source>The network layer of the scenario is not found.</source>
        <translation>La couche réseau du scénario est introuvable.</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="174"/>
        <source>Load the network of the scenario (&quot;Zoom to current network&quot;) and select links on the map.</source>
        <translation>Charger le réseau du scénario (« Zoomer sur le réseau courant ») et sélectionner des liens sur la carte.</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="184"/>
        <source>The selection is on another layer ({layer}): select links of the network of the scenario ({network}).</source>
        <translation>La sélection est sur une autre couche ({layer}) : sélectionner des liens du réseau du scénario ({network}).</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="187"/>
        <source>No link selected in the network of the scenario ({network}).</source>
        <translation>Aucun lien sélectionné dans le réseau du scénario ({network}).</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="221"/>
        <source>Writing the properties...</source>
        <translation>Écriture des propriétés...</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="226"/>
        <source>{count} links updated.</source>
        <translation>{count} liens mis à jour.</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="240"/>
        <source>Link type {code}</source>
        <translation>Type de lien {code}</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="301"/>
        <source>Setting the missing values...</source>
        <translation>Remplissage des valeurs manquantes...</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="305"/>
        <source>Load the network of the scenario (&quot;Zoom to current network&quot;).</source>
        <translation>Charger le réseau du scénario (« Zoomer sur le réseau courant »).</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="315"/>
        <source>{count} missing values set.</source>
        <translation>{count} valeurs manquantes renseignées.</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="317"/>
        <source>{count} links without a known type: not changed.</source>
        <translation>{count} liens sans type connu : non modifiés.</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="331"/>
        <source>Raw style</source>
        <translation>Style brut</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="332"/>
        <source>Base style of the network</source>
        <translation>Style de base du réseau</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="360"/>
        <source>No value of {field} in the network.</source>
        <translation>Aucune valeur de {field} dans le réseau.</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_code.py" line="112"/>
        <source>Symbology settings...</source>
        <translation>Paramètres de symbologie...</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="211"/>
        <source>No value to write: fill at least one cell.</source>
        <translation>Aucune valeur à écrire : remplir au moins une cellule.</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="215"/>
        <source>Update {count} selected links of {network} with these values?</source>
        <translation>Mettre à jour les {count} liens sélectionnés de {network} avec ces valeurs ?</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="296"/>
        <source>({count} links with missing values on mandatory fields)</source>
        <translation>({count} liens avec des valeurs manquantes dans les champs obligatoires)</translation>
    </message>
    <message>
        <location filename="../tab_03_network.py" line="298"/>
        <source>Mandatory fields: {fields} (links ignored by their status left out)</source>
        <translation>Champs obligatoires : {fields} (liens ignorés par leur statut non comptés)</translation>
    </message>
</context>
<context>
    <name>ImportLayer</name>
    <message>
        <location filename="../ui/import_layer.ui" line="14"/>
        <source>Import a layer</source>
        <translation>Importer une couche</translation>
    </message>
    <message>
        <location filename="../ui/import_layer.ui" line="22"/>
        <source>File:</source>
        <translation>Fichier :</translation>
    </message>
    <message>
        <location filename="../ui/import_layer.ui" line="38"/>
        <source>Browse...</source>
        <translation>Parcourir...</translation>
    </message>
    <message>
        <location filename="../ui/import_layer.ui" line="47"/>
        <source>Layer:</source>
        <translation>Couche :</translation>
    </message>
    <message>
        <location filename="../ui/import_layer.ui" line="54"/>
        <source>Layer of the file to import (files holding several layers)</source>
        <translation>Couche du fichier à importer (fichiers contenant plusieurs couches)</translation>
    </message>
    <message>
        <location filename="../ui/import_layer.ui" line="73"/>
        <source>Field of the file giving each standard field, else its default value (required fields in bold); the other fields of the file are kept.</source>
        <translation>Champ du fichier donnant chaque champ standard, sinon sa valeur par défaut (champs obligatoires en gras) ; les autres champs du fichier sont conservés.</translation>
    </message>
</context>
<context>
    <name>LayerChoice</name>
    <message>
        <location filename="../ui/layer_choice.ui" line="29"/>
        <source>Layer of the project</source>
        <translation>Couche du projet</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="32"/>
        <source>Use a layer of the layers folder of the project (shared with the scenarios using it)</source>
        <translation>Utiliser une couche du dossier layers du projet (partagée avec les scénarios qui l'utilisent)</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="42"/>
        <source>Copy of a project layer</source>
        <translation>Copie d'une couche du projet</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="45"/>
        <source>Copy a layer of the project as a new layer of this scenario</source>
        <translation>Copier une couche du projet comme nouvelle couche de ce scénario</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="55"/>
        <source>as</source>
        <translation>nommée</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="65"/>
        <source>Import from a file</source>
        <translation>Import d'un fichier</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="68"/>
        <source>Copy a GIS file in the layers folder, with its fields matched to the standard fields</source>
        <translation>Copier un fichier SIG dans le dossier layers, avec ses champs associés aux champs standards</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="75"/>
        <source>Browse...</source>
        <translation>Parcourir...</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="85"/>
        <source>New empty layer</source>
        <translation>Nouvelle couche vide</translation>
    </message>
    <message>
        <location filename="../ui/layer_choice.ui" line="88"/>
        <source>New layer with the standard fields of the scenario type, in the project CRS</source>
        <translation>Nouvelle couche avec les champs standards du type de scénario, dans le SCR du projet</translation>
    </message>
</context>
<context>
    <name>PluginSettings</name>
    <message>
        <location filename="../ui/plugin_settings.ui" line="14"/>
        <source>Plugin settings</source>
        <translation>Paramètres de l'extension</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="22"/>
        <source>Mode:</source>
        <translation>Mode :</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="29"/>
        <source>Colours of the Q Dyna Flow panel (QGIS keeps its own theme)</source>
        <translation>Couleurs du panneau Q Dyna Flow (QGIS garde son propre thème)</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="36"/>
        <source>Language:</source>
        <translation>Langue :</translation>
    </message>
    <message>
        <location filename="../ui/plugin_settings.ui" line="43"/>
        <source>Language of the Q Dyna Flow panel, applied at the next start of the plugin</source>
        <translation>Langue du panneau Q Dyna Flow, appliquée au prochain démarrage de l'extension</translation>
    </message>
</context>
<context>
    <name>QDynaFlowDialogBase</name>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="14"/>
        <source>Q Dyna Flow</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="26"/>
        <source>No project: create or open one (menu Project)</source>
        <translation>Aucun projet : en créer ou en ouvrir un (menu Projet)</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="69"/>
        <source>Project</source>
        <translation>Projet</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="81"/>
        <source>Network</source>
        <translation>Réseau</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="87"/>
        <source>Demand</source>
        <translation>Demande</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="93"/>
        <source>Behaviour</source>
        <translation>Comportement</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="99"/>
        <source>Routes</source>
        <translation>Itinéraires</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="105"/>
        <source>Stop and go</source>
        <translation>Stop and go</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="111"/>
        <source>Run</source>
        <translation>Calcul</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="117"/>
        <source>Results</source>
        <translation>Résultats</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="128"/>
        <source>Messages</source>
        <translation>Messages</translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="138"/>
        <source>footerVersion</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="158"/>
        <source>footerAuthor</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <location filename="../q_dyna_flow_dialog_base.ui" line="75"/>
        <source>Scenario</source>
        <translation>Scénario</translation>
    </message>
</context>
<context>
    <name>ScenarioList</name>
    <message>
        <location filename="../ui/scenario_list.ui" line="34"/>
        <source>Scenarios</source>
        <translation>Scénarios</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="54"/>
        <source>New scenario</source>
        <translation>Nouveau scénario</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="61"/>
        <source>New scenario copied from the selected one</source>
        <translation>Nouveau scénario copié du scénario sélectionné</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="68"/>
        <source>Rename the selected scenario</source>
        <translation>Renommer le scénario sélectionné</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="75"/>
        <source>Delete the selected scenario</source>
        <translation>Supprimer le scénario sélectionné</translation>
    </message>
    <message>
        <location filename="../ui/scenario_list.ui" line="84"/>
        <source>Scenarios of the project: the tabs show the selected one</source>
        <translation>Scénarios du projet : les onglets affichent le scénario sélectionné</translation>
    </message>
</context>
<context>
    <name>SimulationSettings</name>
    <message>
        <location filename="../ui/simulation_settings.ui" line="14"/>
        <source>Simulation settings</source>
        <translation>Paramètres de simulation</translation>
    </message>
    <message>
        <location filename="../ui/simulation_settings.ui" line="29"/>
        <source>Node tolerance (m):</source>
        <translation>Tolérance des nœuds (m) :</translation>
    </message>
    <message>
        <location filename="../ui/simulation_settings.ui" line="36"/>
        <source>Section ends closer than this distance are the same node</source>
        <translation>Les extrémités de tronçons plus proches que cette distance forment un même nœud</translation>
    </message>
</context>
<context>
    <name>SymbologySettings</name>
    <message>
        <location filename="../ui/symbology_settings.ui" line="14"/>
        <source>Symbology settings</source>
        <translation>Paramètres de symbologie</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="22"/>
        <source>Labels shown below the scale 1:</source>
        <translation>Étiquettes affichées sous l'échelle 1:</translation>
    </message>
    <message>
        <location filename="../ui/symbology_settings.ui" line="29"/>
        <source>Labels of the network attributes shown on the map only when zoomed in beyond this scale</source>
        <translation>Étiquettes des attributs du réseau affichées sur la carte seulement quand le zoom dépasse cette échelle</translation>
    </message>
</context>
<context>
    <name>TabBehaviour</name>
    <message>
        <location filename="../ui/tab_05_behaviour.ui" line="17"/>
        <source>Speed / density curves (route choice)</source>
        <translation>Courbes vitesse / densité (choix d'itinéraire)</translation>
    </message>
    <message>
        <location filename="../ui/tab_05_behaviour.ui" line="25"/>
        <source>Flow / density curves (dynamic assignment)</source>
        <translation>Courbes débit / densité (affectation dynamique)</translation>
    </message>
    <message>
        <location filename="../ui/tab_05_behaviour.ui" line="33"/>
        <source>Section type:</source>
        <translation>Type de tronçon :</translation>
    </message>
    <message>
        <location filename="../ui/tab_05_behaviour.ui" line="40"/>
        <source>Section type (TYPE field) of the curve</source>
        <translation>Type de tronçon (champ TYPE) de la courbe</translation>
    </message>
    <message>
        <location filename="../ui/tab_05_behaviour.ui" line="47"/>
        <source>Add a curve for a section type</source>
        <translation>Ajouter une courbe pour un type de tronçon</translation>
    </message>
    <message>
        <location filename="../ui/tab_05_behaviour.ui" line="54"/>
        <source>Remove the curve of this section type</source>
        <translation>Supprimer la courbe de ce type de tronçon</translation>
    </message>
</context>
<context>
    <name>TabDemand</name>
    <message>
        <location filename="../ui/tab_04_demand.ui" line="19"/>
        <source>Tables from OD nodes</source>
        <translation>Tables depuis les nœuds OD</translation>
    </message>
    <message>
        <location filename="../ui/tab_04_demand.ui" line="22"/>
        <source>Create the OD matrix and OD profiles with one row and one column per OD node (existing values are kept)</source>
        <translation>Créer la matrice OD et les profils OD avec une ligne et une colonne par nœud OD (les valeurs existantes sont conservées)</translation>
    </message>
    <message>
        <location filename="../ui/tab_04_demand.ui" line="55"/>
        <source>OD matrix</source>
        <translation>Matrice OD</translation>
    </message>
    <message>
        <location filename="../ui/tab_04_demand.ui" line="61"/>
        <source>OD profiles</source>
        <translation>Profils OD</translation>
    </message>
    <message>
        <location filename="../ui/tab_04_demand.ui" line="67"/>
        <source>Profiles</source>
        <translation>Profils</translation>
    </message>
</context>
<context>
    <name>TabNetwork</name>
    <message>
        <location filename="../ui/tab_03_network.ui" line="19"/>
        <source>Zoom to current network</source>
        <translation>Zoomer sur le réseau courant</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="22"/>
        <source>Shows only the network of the scenario among the networks of the project, and zooms to it</source>
        <translation>Affiche seulement le réseau du scénario parmi les réseaux du projet, et zoome dessus</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="44"/>
        <source>Set properties for selected links</source>
        <translation>Propriétés des liens sélectionnés</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="167"/>
        <source>Apply</source>
        <translation>Appliquer</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="78"/>
        <source>Write these values to the links selected on the map (the layer is saved)</source>
        <translation>Écrire ces valeurs sur les liens sélectionnés sur la carte (la couche est enregistrée)</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="92"/>
        <source>Set default for missing values</source>
        <translation>Valeurs par défaut des valeurs manquantes</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="142"/>
        <source>Default value of each field (rows) for each link type (columns), saved with the scenario</source>
        <translation>Valeur par défaut de chaque champ (lignes) pour chaque type de lien (colonnes), enregistrée avec le scénario</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="170"/>
        <source>Set these defaults on every missing value of the network, by link type (the layer is saved)</source>
        <translation>Appliquer ces valeurs par défaut à toutes les valeurs manquantes du réseau, par type de lien (la couche est enregistrée)</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="182"/>
        <source>Show network attributes</source>
        <translation>Afficher les attributs du réseau</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="185"/>
        <source>Style of the network of the scenario on the map: one attribute (classes computed from its values) or the raw style</source>
        <translation>Style du réseau du scénario sur la carte : un attribut (classes calculées à partir de ses valeurs) ou le style brut</translation>
    </message>
    <message>
        <location filename="../ui/tab_03_network.ui" line="50"/>
        <source>Values written to the links selected on the map (empty cell: field not changed)</source>
        <translation>Valeurs écrites sur les liens sélectionnés sur la carte (cellule vide : champ non modifié)</translation>
    </message>
</context>
<context>
    <name>TabProject</name>
    <message>
        <location filename="../ui/tab_01_project.ui" line="17"/>
        <source>New project</source>
        <translation>Nouveau projet</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="135"/>
        <source>CRS:</source>
        <translation>SCR :</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="30"/>
        <source>CRS of the project layers. Default: the CRS of the QGIS project if projected, else the official CRS of the country of the regional settings, else EPSG:3857</source>
        <translation>SCR des couches du projet. Par défaut : le SCR du projet QGIS s'il est projeté, sinon le SCR officiel du pays des paramètres régionaux, sinon EPSG:3857</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="155"/>
        <source>Name:</source>
        <translation>Nom :</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="44"/>
        <source>Folder name by default</source>
        <translation>Nom du dossier par défaut</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="112"/>
        <source>Folder:</source>
        <translation>Dossier :</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="63"/>
        <source>Empty folder</source>
        <translation>Dossier vide</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="70"/>
        <source>Browse...</source>
        <translation>Parcourir...</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="88"/>
        <source>Create</source>
        <translation>Créer</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="95"/>
        <source>Cancel</source>
        <translation>Annuler</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="142"/>
        <source>...</source>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="145"/>
        <source>Chosen at creation: every layer of the project must have this CRS</source>
        <translation>Choisi à la création : toutes les couches du projet doivent avoir ce SCR</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="168"/>
        <source>Client:</source>
        <translation>Client :</translation>
    </message>
    <message>
        <location filename="../ui/tab_01_project.ui" line="181"/>
        <source>Description:</source>
        <translation>Description :</translation>
    </message>
</context>
<context>
    <name>TabResults</name>
    <message>
        <location filename="../ui/tab_09_results.ui" line="19"/>
        <source>Scenario:</source>
        <translation>Scénario :</translation>
    </message>
    <message>
        <location filename="../ui/tab_09_results.ui" line="28"/>
        <source>Scenarios with results (results folder of the project)</source>
        <translation>Scénarios avec résultats (dossier results du projet)</translation>
    </message>
    <message>
        <location filename="../ui/tab_09_results.ui" line="41"/>
        <source>Load layers</source>
        <translation>Charger les couches</translation>
    </message>
    <message>
        <location filename="../ui/tab_09_results.ui" line="44"/>
        <source>Load the static assignment layers and, after a dynamic assignment, the cells layer (indicators) and the dynamic layer (animated with the QGIS temporal controller)</source>
        <translation>Charger les couches de l'affectation statique et, après une affectation dynamique, la couche des cellules (indicateurs) et la couche dynamique (animée avec le contrôleur temporel de QGIS)</translation>
    </message>
    <message>
        <location filename="../ui/tab_09_results.ui" line="53"/>
        <source>Cells indicator:</source>
        <translation>Indicateur des cellules :</translation>
    </message>
    <message>
        <location filename="../ui/tab_09_results.ui" line="60"/>
        <source>Indicator shown by the cells layer (densities with the levels of service colours)</source>
        <translation>Indicateur affiché par la couche des cellules (densités aux couleurs des niveaux de service)</translation>
    </message>
    <message>
        <location filename="../ui/tab_09_results.ui" line="69"/>
        <source>Network indicators (boundary sections excluded)</source>
        <translation>Indicateurs du réseau (tronçons limites exclus)</translation>
    </message>
    <message>
        <location filename="../ui/tab_09_results.ui" line="76"/>
        <source>Time series of the cells selected on the map</source>
        <translation>Séries temporelles des cellules sélectionnées sur la carte</translation>
    </message>
    <message>
        <location filename="../ui/tab_09_results.ui" line="87"/>
        <source>Plot selected cells</source>
        <translation>Tracer les cellules sélectionnées</translation>
    </message>
</context>
<context>
    <name>TabRoutes</name>
    <message>
        <location filename="../ui/tab_06_routes.ui" line="19"/>
        <source>Split coefficients:</source>
        <translation>Coefficients de répartition :</translation>
    </message>
    <message>
        <location filename="../ui/tab_06_routes.ui" line="26"/>
        <source>Shares of the demand assigned at each iteration, e.g. &quot;0.5, 0.3, 0.2&quot; for up to 3 paths per OD pair (speeds are reduced with the speed / density curves between iterations). &quot;1&quot; = shortest path only.</source>
        <translation>Parts de la demande affectées à chaque itération, par ex. « 0.5, 0.3, 0.2 » pour 3 chemins au plus par couple OD (les vitesses sont réduites par les courbes vitesse / densité entre les itérations). « 1 » = plus court chemin seulement.</translation>
    </message>
    <message>
        <location filename="../ui/tab_06_routes.ui" line="35"/>
        <source>Manual paths</source>
        <translation>Chemins manuels</translation>
    </message>
    <message>
        <location filename="../ui/tab_06_routes.ui" line="43"/>
        <source>Pick via points on the map</source>
        <translation>Choisir des points de passage sur la carte</translation>
    </message>
    <message>
        <location filename="../ui/tab_06_routes.ui" line="49"/>
        <source>Click on the map to add points the selected manual path goes through</source>
        <translation>Cliquer sur la carte pour ajouter des points de passage au chemin manuel sélectionné</translation>
    </message>
    <message>
        <location filename="../ui/tab_06_routes.ui" line="76"/>
        <source>Compute routes</source>
        <translation>Calculer les itinéraires</translation>
    </message>
    <message>
        <location filename="../ui/tab_06_routes.ui" line="79"/>
        <source>Run the route choice and show the routes on the map</source>
        <translation>Lancer le choix d'itinéraire et afficher les itinéraires sur la carte</translation>
    </message>
    <message>
        <location filename="../ui/tab_06_routes.ui" line="98"/>
        <source>Paths of the route choice: select rows to select the routes on the map</source>
        <translation>Chemins du choix d'itinéraire : sélectionner des lignes pour sélectionner les itinéraires sur la carte</translation>
    </message>
</context>
<context>
    <name>TabRun</name>
    <message>
        <location filename="../ui/tab_08_run.ui" line="17"/>
        <source>Dynamic assignment settings (current scenario)</source>
        <translation>Paramètres de l'affectation dynamique (scénario courant)</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="23"/>
        <source>Time step (s):</source>
        <translation>Pas de temps (s) :</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="30"/>
        <source>Time resolution: cells are &quot;free speed x time step&quot; long</source>
        <translation>Résolution temporelle : les cellules mesurent « vitesse libre x pas de temps »</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="46"/>
        <source>Maximum simulation time (min):</source>
        <translation>Durée maximale de simulation (min) :</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="73"/>
        <source>Upper densities of the levels of service A to F, separated by commas (beyond F: Q)</source>
        <translation>Densités maximales des niveaux de service A à F, séparées par des virgules (au-delà de F : Q)</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="80"/>
        <source>Blocked after (steps):</source>
        <translation>Bloqué après (pas) :</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="87"/>
        <source>Number of steps without any movement after which the network is considered blocked</source>
        <translation>Nombre de pas sans aucun mouvement au-delà duquel le réseau est considéré comme bloqué</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="100"/>
        <source>Speeds and flow rates depending on the density (flow / density curves)</source>
        <translation>Vitesses et débits fonction de la densité (courbes débit / densité)</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="107"/>
        <source>Smooth the demand profiles (linear within the intervals)</source>
        <translation>Lisser les profils de demande (linéaires dans les intervalles)</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="114"/>
        <source>Profiles given as arrivals (departures offset by the walk time)</source>
        <translation>Profils donnés en arrivées (départs décalés du temps de marche)</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="147"/>
        <source>Runs</source>
        <translation>Calculs</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="153"/>
        <source>Scenarios run by &quot;Run checked scenarios&quot;</source>
        <translation>Scénarios calculés par « Calculer les scénarios cochés »</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="160"/>
        <source>Static assignment only (route choice, no dynamic assignment)</source>
        <translation>Affectation statique seule (choix d'itinéraire, sans affectation dynamique)</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="167"/>
        <source>Write the dynamic layer (animation, time series: can be large)</source>
        <translation>Écrire la couche dynamique (animation, séries temporelles : peut être volumineuse)</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="179"/>
        <source>Run current scenario</source>
        <translation>Calculer le scénario courant</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="186"/>
        <source>Run checked scenarios</source>
        <translation>Calculer les scénarios cochés</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="193"/>
        <source>Cancel</source>
        <translation>Annuler</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="121"/>
        <source>Vehicle length (m):</source>
        <translation>Longueur des véhicules (m) :</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="128"/>
        <source>Average length of a vehicle in a queue, gap included: one vehicle per lane every this length at the max density</source>
        <translation>Longueur moyenne d'un véhicule dans une file, espace compris : à la densité max, un véhicule par voie sur cette longueur</translation>
    </message>
    <message>
        <location filename="../ui/tab_08_run.ui" line="66"/>
        <source>Levels of service A to F:</source>
        <translation>Niveaux de service A à F :</translation>
    </message>
</context>
<context>
    <name>TabScenario</name>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="17"/>
        <source>New scenario</source>
        <translation>Nouveau scénario</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="284"/>
        <source>Name:</source>
        <translation>Nom :</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="157"/>
        <source>Type:</source>
        <translation>Type :</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="45"/>
        <source>Start:</source>
        <translation>Départ :</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="54"/>
        <source>Empty</source>
        <translation>Vide</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="67"/>
        <source>Copy of</source>
        <translation>Copie de</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="64"/>
        <source>Copy the inputs and settings of a scenario (not its results); its type is kept</source>
        <translation>Copier les données et paramètres d'un scénario (pas ses résultats) ; son type est conservé</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="88"/>
        <source>Network (lines)</source>
        <translation>Réseau (lignes)</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="96"/>
        <source>OD nodes (points)</source>
        <translation>Nœuds OD (points)</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="129"/>
        <source>Create</source>
        <translation>Créer</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="189"/>
        <source>Cancel</source>
        <translation>Annuler</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="148"/>
        <source>Scenario</source>
        <translation>Scénario</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="294"/>
        <source>Chosen at creation: the input layers depend on it</source>
        <translation>Choisi à la création : les couches en dépendent</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="219"/>
        <source>Network:</source>
        <translation>Réseau :</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="202"/>
        <source>OD nodes:</source>
        <translation>Nœuds OD :</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="182"/>
        <source>Apply</source>
        <translation>Appliquer</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="255"/>
        <source>Change scenario name</source>
        <translation>Changer le nom du scénario</translation>
    </message>
    <message>
        <location filename="../ui/tab_02_scenario.ui" line="248"/>
        <source>Change source</source>
        <translation>Changer la source</translation>
    </message>
</context>
<context>
    <name>TabStopAndGo</name>
    <message>
        <location filename="../ui/tab_07_stop_and_go.ui" line="19"/>
        <source>Section names:</source>
        <translation>Noms des tronçons :</translation>
    </message>
    <message>
        <location filename="../ui/tab_07_stop_and_go.ui" line="26"/>
        <source>Names of the sections of the network (NAME field): a rule applies to every section with its name</source>
        <translation>Noms des tronçons du réseau (champ NAME) : une règle s'applique à chaque tronçon portant son nom</translation>
    </message>
    <message>
        <location filename="../ui/tab_07_stop_and_go.ui" line="33"/>
        <source>Add rule</source>
        <translation>Ajouter une règle</translation>
    </message>
</context>
<context>
    <name>TableEditor</name>
    <message>
        <location filename="../ui/table_editor.ui" line="41"/>
        <source>Add a row</source>
        <translation>Ajouter une ligne</translation>
    </message>
    <message>
        <location filename="../ui/table_editor.ui" line="48"/>
        <source>Remove the selected rows</source>
        <translation>Supprimer les lignes sélectionnées</translation>
    </message>
    <message>
        <location filename="../ui/table_editor.ui" line="55"/>
        <source>Add a column</source>
        <translation>Ajouter une colonne</translation>
    </message>
    <message>
        <location filename="../ui/table_editor.ui" line="58"/>
        <source>+ col</source>
        <translation>+ col</translation>
    </message>
    <message>
        <location filename="../ui/table_editor.ui" line="65"/>
        <source>Remove the selected columns</source>
        <translation>Supprimer les colonnes sélectionnées</translation>
    </message>
    <message>
        <location filename="../ui/table_editor.ui" line="68"/>
        <source>- col</source>
        <translation>- col</translation>
    </message>
    <message>
        <location filename="../ui/table_editor.ui" line="88"/>
        <source>Import a csv file</source>
        <translation>Importer un fichier csv</translation>
    </message>
    <message>
        <location filename="../ui/table_editor.ui" line="95"/>
        <source>Export as a csv file</source>
        <translation>Exporter en fichier csv</translation>
    </message>
</context>
</TS>

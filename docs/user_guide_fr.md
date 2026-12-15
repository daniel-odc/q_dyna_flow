# Guide d'utilisation de QDynaFlow

*[English](user_guide.md) · [Español](user_guide_es.md) · [Italiano](user_guide_it.md) ·
[Português (Brasil)](user_guide_pt.md)*

# Introduction

`QDynaFlow` est un outil de simulation statique et dynamique de **flux de piétons et de voitures**.

C'est une alternative libre et open source aux logiciels commerciaux tels que
[PTV Visum](https://www.ptvgroup.com/en/products/ptv-visum), [Aimsun](https://www.aimsun.com/),
[Legion](https://www.bentley.com/software/legion/) ou [Pathfinder](https://www.thunderheadeng.com/pathfinder). Il ne
cherche pas à remplacer ces outils complets et reconnus : c'est une option plus simple pour qui veut des modèles légers
et peu coûteux, dont les hypothèses et les résultats se partagent facilement.

`QDynaFlow` est conçu avant tout pour les piétons, pour modéliser les mouvements de foule :

* en milieu fermé : bâtiments, stades, gares...
* en milieu ouvert : parcs d'attractions, quartiers, zones touristiques...

Il n'est pas optimisé pour les très grands modèles comme les modèles stratégiques régionaux. Il peut aussi modéliser
les voitures, avec quelques différences dans la saisie du réseau par rapport aux modèles piétons.

Les données d'entrée sont celles des outils classiques de modélisation statique :

* une couche **réseau**
* une couche de **nœuds OD** (les origines et destinations)
* une **matrice OD**, qui donne la demande entre chaque couple de nœuds OD.

La dimension dynamique vient des **profils de demande** : les départs (ou les arrivées) de chaque couple OD au cours du
temps.

L'outil fonctionne dans QGIS pour tirer parti de ses capacités d'édition et de cartographie. Le moteur peut aussi
s'utiliser sans QGIS, avec une autre interface ou en ligne de commande (voir le [guide du moteur](engine_guide.md), en
anglais).

Ce guide contient :

* une [prise en main rapide](#prise-en-main-rapide) : une vidéo montrant comment créer un projet de zéro, construire
  un modèle piéton et analyser ses résultats
* les [fonctions principales](#fonctions-principales) et les [modules avancés](#modules-avancés) de l'extension
* [comment l'outil fonctionne](#comment-loutil-fonctionne)
* les [paramètres](#paramètres).

# Prise en main rapide

Regardez la vidéo de prise en main sur YouTube (13 min, sous-titrée en français) :

[![Vidéo de prise en main de QDynaFlow](https://img.youtube.com/vi/Psk9GFKJVvI/maxresdefault.jpg)](https://www.youtube.com/watch?v=Psk9GFKJVvI&cc_load_policy=1&cc_lang_pref=fr)

En bref, un modèle se construit en six étapes, une par onglet :

1. **Projet** : *Projet > Nouveau projet...*, choisir un SCR[^scr] et un dossier vide.
2. **Scénario** : ajouter un scénario (piétons ou voitures) avec une couche réseau et une couche de nœuds OD.
3. **Réseau** : dessiner ou importer les liens, renseigner leurs attributs, puis lancer le contrôle.
4. **Demande** : remplir la matrice OD et, pour un calcul dynamique, les profils.
5. **Calcul** : choisir l'algorithme de choix d'itinéraire, puis *Lancer statique* ou *Lancer dynamique*.
6. **Résultats** : afficher sur la carte l'affectation statique, les itinéraires, les indicateurs dynamiques et
   l'animation.

# Fonctions principales

*Extensions > QDynaFlow* ouvre la fenêtre de l'extension :

* les menus en haut
* la **liste des scénarios** à gauche
* **un onglet par étape** à droite
* les **messages** en bas.

Chaque modification est enregistrée aussitôt dans le dossier du projet : il n'y a pas de bouton *Enregistrer*.

![La fenêtre de l'extension](images/fr/02_scenario.png)

Le panneau des messages (et l'onglet *QDynaFlow* du panneau *Journal des messages* de QGIS) montre ce que font
l'extension et le moteur : couches lues, cellules collées, liens modifiés, calculs lancés... Les avertissements sont en
orange et les erreurs en rouge. Le bouton balai en haut à droite le vide.

Les opérations longues affichent une fenêtre d'attente ; les calculs, une barre de progression avec un bouton
*Annuler*.

## Création d'un projet

**Projet > Nouveau projet...** ouvre dans l'onglet Projet un cadre pour choisir :

* le **SCR** : choisissez un SCR projeté (en mètres). Il ne peut plus être changé ensuite. Par défaut, c'est le SCR du
  projet QGIS s'il est projeté, sinon le SCR officiel du pays des paramètres régionaux de Windows, sinon EPSG:3857
* le **nom** (par défaut, celui du dossier)
* un **dossier vide**.

**Projet > Ouvrir un projet...** ouvre un dossier contenant un `project.json`.

L'onglet **Projet** montre :

* le nom, le client et la description de l'étude (modifiables)
* le dossier et le SCR (en lecture seule).

![Onglet Projet](images/fr/01_project.png)

Un projet est un dossier autonome, qui peut être déplacé ou partagé. Les noms entre [crochets] sont libres :

```
[projet]/
    project.json                    nom, SCR, client, description, types de liens
    layers/
        [réseau].gpkg               couches SIG du projet, une couche par GeoPackage
        [nœuds_od].gpkg
    scenarios/
        [scénario]/
            scenario.json           type, paramètres et couches du scénario
            od_matrix.csv           matrice OD (.parquet pour les grandes matrices), profils, courbes, itinéraires forcés...
            results/
                [scénario]_sections.parquet   affectation statique par lien
                [scénario]_routes.parquet     itinéraires
                [scénario]_cells.parquet      indicateurs dynamiques par cellule
                [scénario]_dynamic.parquet    chaque cellule à chaque pas de temps
                [scénario]_summary.json       indicateurs du réseau
```

Le dossier d'un scénario contient ses données et ses résultats : il peut être copié d'un bloc.

## Scénarios

Un scénario est un jeu de données (réseau, nœuds OD, demande, paramètres) avec ses résultats.

La **liste des scénarios**, à gauche, choisit le scénario que les onglets modifient. Ses boutons :

* **ajoutent** un scénario
* **copient** un scénario : ses données, pas ses résultats
* **renomment** un scénario
* **suppriment** un scénario : son dossier est effacé, résultats compris.

Les scénarios sont triés par nom jusqu'à ce que vous en déplaciez un par un clic droit (*Monter*, *Descendre*). Faites
glisser le séparateur pour redimensionner la liste, ou masquez-la avec *Affichage > Liste des scénarios*.

Sélectionner un scénario ajoute ses couches réseau et nœuds OD à la carte, dans le groupe `QDynaFlow > inputs` du
panneau des couches. Elles gardent leur propre style s'il existe, sinon elles prennent celui de l'extension.

Chaque scénario a un **type**, choisi à la création et non modifiable ensuite :

| | Piétons | Voitures |
|---|---|---|
| Liens | double sens (ou sens unique) | sens unique : saisir les deux sens |
| Capacité | largeur (m), densité max (pers/m²), débits sens unique et double sens (pers/m/min) | nombre de voies, débit (véh/h/voie) |
| Vitesse libre | m/s | km/h |
| Densités des résultats | pers/m² | véh/km/voie |

**Nouveau scénario** (*Ajouter* ou *Copier* dans la liste) demande :

* un nom
* le type
* le point de départ : un scénario vide, ou la copie d'un autre scénario.

La couche réseau (lignes) et la couche de nœuds OD (points) peuvent chacune être :

* une **couche du projet** (dossier `layers`), partagée avec les autres scénarios qui l'utilisent
* une **copie** d'une couche du projet
* **importée d'un fichier** (shapefile, GeoPackage, GeoJSON, GeoParquet...) : le fichier est reprojeté dans le SCR du
  projet et ses champs sont associés aux champs standards (les obligatoires en gras). Un champ standard absent du
  fichier prend une valeur par défaut
* une **nouvelle couche vide** avec les champs standards.

L'onglet **Scénario** montre le type, le nom et les couches du scénario :

* le bouton à côté du nom renomme le scénario
* le bouton à côté d'une couche la remplace
* sous chaque couche, **Contrôles** liste les erreurs qui empêchent un calcul (champ obligatoire manquant, valeurs non
  positives, lignes en plusieurs parties, ids OD en double, nœuds OD trop proches, SCR incorrect...) et les
  avertissements
* les ids OD en double peuvent être supprimés avec le bouton clé (*Supprimer les doublons*).

Les noms de scénarios sont des noms de dossiers : ils ne peuvent pas être `results`, contenir `< > : " / \ | ? *` ni se
terminer par une espace ou un point.

## Édition du réseau

Le réseau est fait de **liens** (lignes) :

* les **connecteurs** (type 0) relient les nœuds OD au réseau : tout lien qui touche un nœud OD doit être un
  connecteur
* les autres types sont
    * **plat**, **rampe**, **escalier**, **escalator** et **ascenseur** pour les *piétons*, et
    * **route locale**, **route urbaine**, **route principale** et **autoroute** pour les *voitures*.

Ils se gèrent dans

> *Paramètres > Paramètres du réseau*.

Les champs standards sont :

| Champ         | Type    | Type de scénario | Description                                                                                                     | Obligatoire |
|---------------|---------|------------------|-----------------------------------------------------------------------------------------------------------------|-------------|
| `type`        | `int`   | tous             | Code du type de lien : `0` connecteur, `1` plat, `2` rampe, `3` escalier, `4` escalator, `5` ascenseur (voitures : `1` route locale, `2` route urbaine, `3` route principale, `4` autoroute) | oui         |
| `speed`       | `float` | tous             | Vitesse libre : `m/s` pour les piétons, `km/h` pour les voitures                                                | oui         |
| `width`       | `float` | piétons          | Largeur du lien, en `m`                                                                                         | oui         |
| `max_density` | `float` | piétons          | Densité maximale, en `pers/m²` : quand elle est atteinte, plus personne n'entre sur le lien et la file d'attente remonte sur les liens précédents | oui         |
| `fr_1w`       | `int`   | piétons          | Débit maximal quand tout le monde marche dans le même sens, en `pers/m/min`                                     | oui         |
| `fr_2w`       | `int`   | piétons          | Débit maximal quand on marche dans les deux sens, en `pers/m/min` (par défaut : `fr_1w`)                        | non         |
| `nb_lanes`    | `int`   | voitures         | Nombre de voies                                                                                                 | oui         |
| `throughput`  | `int`   | voitures         | Débit maximal, en `véh/h/voie`                                                                                  | oui         |
| `id`          | `int`   | tous             | Identifiant libre. Les messages désignent les liens par leur `fid`, que QGIS attribue et garde unique           | non         |
| `name`        | `str`   | tous             | Nom du lien                                                                                                     | non         |
| `status`      | `str`   | tous             | Vide : le lien est disponible. Toute valeur : le lien est ignoré et aucun itinéraire ne peut l'emprunter       | non         |
| `pop_init`    | `int`   | tous             | Personnes (véhicules) sur le lien au début de la simulation                                                     | non         |
| `z_start`     | `float` | tous             | Altitude du début du lien, en `m` (avec `z_end`, sert à la longueur du lien)                                    | non         |
| `z_end`       | `float` | tous             | Altitude de la fin du lien, en `m`                                                                              | non         |
| `area`        | `float` | piétons          | Surface du lien, en `m²` (par défaut : largeur x longueur)                                                      | non         |
| `one_way`     | `str`   | piétons          | Toute valeur : le lien ne se parcourt que dans son sens de dessin. Vide : dans les deux sens                    | non         |

Dans tous les messages, les liens sont désignés par leur `fid` (dans QGIS : *Sélectionner par expression* `$id`).

![Onglet Réseau](images/fr/03_network.png)

L'onglet **Réseau** modifie la couche réseau du scénario ; les modifications sont enregistrées aussitôt dans la couche.

**Zoomer sur le réseau courant** n'affiche que le réseau de ce scénario et zoome dessus.

Le **contrôle** (bouton loupe) liste les problèmes de la couche enregistrée :

* **erreurs** (rouge) : un attribut obligatoire est vide, ou un lien qui touche un nœud OD n'est pas un connecteur
* **avertissements** (orange) :
  * liens coupés sans raison : un lien ne devrait finir qu'à un carrefour, à un nœud OD ou là où ses attributs
    changent
  * liens dont le débit est inatteignable par l'affectation dynamique (voir
    [bonnes pratiques de modélisation](#bonnes-pratiques-de-modélisation)).

La vue *Liens à vérifier* montre alors les liens avec erreurs en rouge et ceux avec avertissements en orange.

**Afficher les attributs du réseau** représente le réseau selon un attribut (largeur, vitesse, type, débit...), avec
des étiquettes en zoomant, ou dans son *Style brut* :

* piétons : un point à chaque extrémité des liens à double sens, une flèche au bout des liens à sens unique
  (`one_way` renseigné), les connecteurs en tirets gris
* voitures : une demi-flèche sur le côté droit de chaque lien.

![Attributs du réseau sur la carte](images/fr/03_network_map.png)

**Ajouter des liens** :

* *Éditer* (crayon) passe en édition, avec l'accrochage sur les extrémités des liens et les nœuds OD
* *Ajouter* (+) numérise un lien : clic gauche pour chaque sommet, clic droit pour finir, Échap pour annuler, Retour
  arrière pour enlever le dernier sommet. Le lien reçoit les valeurs du tableau
* *Enregistrer* (disquette, rouge tant que des modifications sont en attente) enregistre et quitte l'édition.

**Propriétés des liens sélectionnés** écrit les valeurs du tableau sur les liens sélectionnés sur la carte (cellules
vides : inchangées). Choisir un type remplit ses valeurs par défaut.

**Définir les valeurs par défaut des valeurs manquantes** contient la valeur par défaut de chaque champ par type de
lien. *Appliquer* remplit toutes les valeurs manquantes. Son titre donne le nombre de liens avec des valeurs manquantes.

**Sens opposé** (voitures) crée le lien inverse de chaque lien sélectionné, avec les mêmes attributs.

## Gestion de la demande

L'onglet **Demande** a trois sous-onglets :

* la **Matrice OD**, utilisée par les affectations statique et dynamique
* les **Profils** et les **Profils OD**, qui ajoutent la dimension temporelle de l'affectation dynamique.

### Matrice OD

Les personnes (ou véhicules) de chaque origine (lignes) vers chaque destination (colonnes).

![Matrice OD](images/fr/04_demand_od_matrix.png)

* Une **cellule vide** est un couple OD sans demande ; **0** est une demande nulle enregistrée. Chaque modification est
  enregistrée aussitôt.
* *Tables depuis les nœuds OD* crée une matrice vide avec une ligne et une colonne par nœud OD.
* *Importer un fichier de matrice* lit un fichier csv, xls, xlsx ou dbf, organisé en **colonnes** (origine,
  destination, volume) ou en tableau **carré**.
* La première ligne et la première colonne, en bleu, sont les **totaux** : en modifier un met à l'échelle sa ligne ou
  sa colonne.
* *Ctrl+C* / *Ctrl+V* copient et collent avec un tableur ; *Suppr* met les cellules à 0.
* *Restaurer la matrice précédente* annule les dernières modifications (10 par session).
* Clic droit sur un id OD pour zoomer sur son nœud, ou pour ajouter ou supprimer une ligne ou une colonne.
* Les grandes matrices s'affichent par fenêtres d'ids OD : saisir des ids ou des plages (`12, 20-35`) dans *Origines* et
  *Destinations*.
* *Afficher les attributs des nœuds* cartographie les émissions et attractions des nœuds OD.
* *Ajouter des nœuds* numérise de nouveaux nœuds OD.
* Des cadres orange listent les ids OD absents de la couche des nœuds OD ou non reliés au réseau.

### Profils

Affectation dynamique seulement : comment la demande d'un couple OD se répartit dans le temps.

* Les profils donnent les **départs**, ou les **arrivées** à destination (chaque chemin part alors plus tôt de son
  temps de marche).
* Réglez la durée et le pas de temps des intervalles.
* *Ajouter un profil* d'un type : ASAP, uniforme, exponentiel ou gaussien.
* Les parts se saisissent en % et doivent faire 100 % (vert).
* Le profil 0 (ASAP : tout le monde au début) n'est pas modifiable.

![Profils](images/fr/06_demand_profiles.png)

### Profils OD

Affectation dynamique seulement : le profil suivi par chaque couple OD, présenté comme la matrice OD. Les couples sans
valeur suivent le profil 0.

![Profils OD](images/fr/05_demand_od_profiles.png)

## Calculs

L'onglet **Calcul** règle les paramètres du scénario courant et le lance.

![Onglet Calcul](images/fr/11_run.png)

**Paramètres statiques**

* **Algorithme de choix d'itinéraire** :
  * *Plus court chemin*, par temps de parcours ou par distance
  * *Multi-chemins* : la demande répartie entre plusieurs chemins (voir
    [Multi-chemins](#multi-chemins---comportement-statique))
  * *Équilibre* : pas encore implémenté.
* **Enregistrer le fichier des itinéraires** : écrit les itinéraires pour l'onglet Résultats. Au-delà de 10 000
  itinéraires, le fichier est sans géométrie (beaucoup plus léger) et les itinéraires ne peuvent pas être affichés sur
  la carte.
* **Utiliser les itinéraires forcés** : affiché quand il y en a (voir
  [Sélection des itinéraires](#sélection-des-itinéraires)).

**Paramètres dynamiques**

* **Utiliser le Stop & Go** : affiché quand un stop and go est défini (voir
  [Gestion du stop and go](#gestion-du-stop-and-go)).
* Le bouton engrenage ouvre les **paramètres avancés de simulation** :
  * **pas de temps de la simulation** et **temps de simulation max**, automatiques par défaut (voir
    [bonnes pratiques de modélisation](#bonnes-pratiques-de-modélisation))
  * les densités des **niveaux de service** A à F
  * *Bloqué après (pas)* : la simulation s'arrête quand personne n'a bougé pendant ce nombre de pas
  * *Vitesses et débits dépendant de la densité* : les
    [courbes débit / densité](#relations-débit-densité---comportement-dynamique)
  * *Lisser les profils de demande* et *Profils donnés en arrivées*
  * la *longueur des véhicules* (voitures).

**Lancement**

* *Lancer statique* calcule les itinéraires et l'affectation statique.
* *Lancer dynamique* y ajoute l'affectation dynamique. Elle est limitée pour l'instant à 1 000 couples OD avec une
  demande.
* Cochez *Calculer plusieurs scénarios ?* pour lancer les scénarios cochés dans la liste, chacun avec ses propres
  paramètres.

Les calculs tournent en arrière-plan ; *Annuler* arrête après le scénario en cours. Les résultats remplacent ceux du
calcul précédent.

## Résultats

L'onglet **Résultats** montre les résultats du scénario sélectionné. Chaque sortie :

* charge sa couche dans le groupe `QDynaFlow > results`
* la met en forme et l'affiche seule parmi les couches de résultats
* étiquette ses valeurs en zoomant.

### Sorties statiques

* *Affectation statique* : personnes par lien.
* *Statique par sens* : une ligne de chaque côté du lien.
* *Temps d'évacuation statique* : temps pour écouler les personnes affectées à un lien à sa capacité.

![Sorties statiques](images/fr/12_results_static.png)

![Affectation statique sur la carte](images/fr/12_results_static_map.png)

**Itinéraires** : les chemins d'un couple OD, étiquetés avec leurs personnes. Cherchez l'origine et la destination, ou
parcourez les couples avec précédent / suivant. La carte ne bouge que si les itinéraires ne sont pas tous visibles.

![Itinéraires d'un couple OD](images/fr/13_results_routes_map.png)

### Sorties dynamiques

Onglet **Agrégé**, par cellule :

* *Densité max* et *Densité au pic*, aux couleurs des niveaux de service
* *File d'attente max*
* *Débit max*
* *Temps d'évacuation*.

![Densité max](images/fr/14_results_dynamic_map.png)

Onglet **Animé** :

* **Vidéo** : la densité de chaque cellule au fil de la simulation, avec lecture, précédent / suivant et un curseur de
  temps.
  * Le bouton engrenage règle la vitesse de la vidéo, l'heure de départ de l'horloge affichée sur la carte et les
    **points** optionnels qui se déplacent le long des liens (rapides en circulation libre, presque immobiles dans un
    bouchon ; cochés pour un nouveau scénario).
  * Les liens fermés par le stop and go portent un panneau stop.
* **Séries temporelles** : la densité, la file d'attente, la population, le débit et la vitesse des cellules
  sélectionnées sur la carte, au fil du temps.

![Résultats animés](images/fr/15_results_animated.png)

![Une image de la vidéo](images/fr/15_results_animated_map.png)

### Avertissements

Un avertissement s'affiche quand :

* les données ont changé après le calcul (les résultats peuvent ne plus être à jour)
* des couples OD n'avaient pas d'itinéraire
* le réseau s'est bloqué
* le dernier calcul a échoué.

Chaque cadre a un bouton d'aide (?) qui décrit ses sorties.

# Modules avancés

Le menu *Modules avancés* affiche ou masque quatre onglets destinés aux utilisateurs expérimentés. Ils sont masqués par
défaut ; le choix est conservé.

## Sélection des itinéraires

L'onglet **Itinéraires** montre l'algorithme de choix d'itinéraire du scénario et deux cadres.

**Itinéraires courants**

* *Calculer les itinéraires* lance le choix d'itinéraire et liste les chemins : origine, destination, personnes, part,
  profil, longueur, temps de parcours.
* Choisissez un couple OD, ou parcourez-les avec précédent / suivant, pour dessiner ses itinéraires sur la carte.

**Itinéraires forcés** : des chemins imposés par des **points intermédiaires**, qui remplacent les chemins de
l'algorithme pour leur couple OD.

* Choisissez l'origine, la destination et les points intermédiaires sur la carte (clic droit sur une cellule,
  *Choisir sur la carte*).
* Donnez à chaque chemin une part et un profil.
* Un avertissement signale les couples OD dont les parts ne font pas 100 % : *Compléter la part sur le plus court
  chemin* donne la part manquante à l'algorithme.

![Onglet Itinéraires](images/fr/09_routes.png)

![Itinéraires sur la carte](images/fr/09_routes_map.png)

## Multi-chemins - Comportement statique

Avec l'algorithme *Multi-chemins* (onglet Calcul), la demande de chaque couple OD est répartie entre plusieurs chemins,
par exemple 60 % / 30 % / 10 % :

1. la première part prend le plus court chemin
2. les liens qu'elle charge sont ralentis
3. la part suivante prend le nouveau plus court chemin, et ainsi de suite.

Les chemins identiques sont fusionnés.

L'onglet **Comportement statique** contient les **courbes vitesse / densité** qui ralentissent les liens chargés : la
part de la vitesse libre conservée, par type de lien, en fonction de la densité statique. La densité statique est le
nombre de personnes affectées à un lien par m² (ou de véhicules par km et par voie), comme si toute la demande était
dans le réseau en même temps. Sans courbes, toutes les parts prennent le même chemin.

* *Défaut* charge les courbes du type de scénario (courbes BPR pour les voitures).
* *Importer...* et *Exporter...* lisent et écrivent des fichiers csv.

![Comportement statique](images/fr/07_static_behaviour.png)

## Relations débit densité - Comportement dynamique

L'onglet **Comportement dynamique** contient les **courbes débit / densité** de l'affectation dynamique. Elles sont
utilisées quand *Vitesses et débits dépendant de la densité* est coché dans les paramètres avancés de simulation.

Pour chaque type de lien, un facteur multiplie la vitesse et le débit d'une cellule, en fonction de :

* sa densité
* pour les piétons, la part des personnes qui marchent en sens opposé.

Les voitures ont une courbe par type de route : diagramme triangulaire par défaut, Greenshields en alternative (voir le
[modèle](model.md), en anglais).

![Comportement dynamique](images/fr/08_dynamic_behaviour.png)

## Gestion du stop and go

L'onglet **Stop and go** ferme et ouvre des liens par cycles, pour modéliser des feux ou des portes qui laissent passer
les personnes par vagues.

1. Sélectionnez des liens sur la carte, saisissez un identifiant et cliquez sur *Affecter l'id aux liens
   sélectionnés* : les liens de même identifiant s'ouvrent et se ferment ensemble.
2. Ajoutez un **cycle** : nom, début, durée et fin (vide : jusqu'à la fin de la simulation).
3. Ajoutez un identifiant à un cycle. Dans le chronogramme, la partie **verte** est le temps de passage et la partie
   **rouge** le temps d'arrêt : faites glisser le rectangle vert ou ses bords pour les régler.

Un avertissement signale un identifiant présent dans deux cycles actifs en même temps, ou un identifiant du plan
qu'aucun lien ne porte.

Cochez *Utiliser le Stop & Go* dans l'onglet Calcul pour appliquer le plan.

![Stop and go](images/fr/10_stop_and_go.png)

# Comment l'outil fonctionne

Les formules et les références sont dans la page [modèle](model.md) (en anglais).

## Affectation statique

Chaque couple OD prend son **plus court chemin**, en temps de parcours à vitesse libre (longueur / vitesse, pente
comprise) ou en distance.

* En *Multi-chemins*, l'affectation est répétée pour chaque part, les liens chargés par les parts précédentes étant
  ralentis par les courbes vitesse / densité.
* Les itinéraires forcés remplacent les chemins de leur couple OD.

Toute la demande est placée sur les chemins en une fois, sans notion de temps : l'affectation statique montre **où**
vont les personnes, pas quand.

Le **temps d'évacuation statique** d'un lien est le temps pour faire passer ses personnes affectées à sa capacité :
`personnes / (débit × largeur)`. Il ignore les files d'attente et les interactions : c'est une borne inférieure.

## Affectation dynamique

L'affectation dynamique est un **modèle de transmission cellulaire**. Chaque lien est découpé en **cellules** de
longueur `vitesse libre × pas de temps` : une personne qui marche à vitesse libre traverse une cellule par pas de
temps. Une cellule :

* contient au plus `densité max × largeur × longueur` personnes (connecteurs : sans limite)
* en laisse sortir au plus `débit × largeur × pas de temps` par pas.

À chaque pas de temps :

1. les personnes entrent dans le réseau selon leur profil
2. chaque cellule envoie ses personnes vers la cellule suivante de leur chemin, dans la limite de sa capacité et de la
   place restante dans la cellule suivante
3. des files d'attente se forment là où une cellule ne peut pas tout envoyer.

Quand des personnes marchent dans les deux sens sur un lien (plus de 2 % dans le sens minoritaire), le débit double
sens s'applique. Les courbes débit / densité et les cycles de stop and go multiplient ces capacités.

La simulation s'arrête quand tout le monde est arrivé, ou quand personne n'a bougé pendant un certain nombre de pas
(le réseau est bloqué, par exemple par des flux opposés).

Les résultats donnent, par cellule, la densité, la file d'attente et le débit maximaux, le temps d'évacuation et le
temps passé à chaque niveau de service (Fruin pour les piétons, HCM pour les voitures).

## Bonnes pratiques de modélisation

**Longueur des liens et pas de temps.** Un lien contient un nombre entier de cellules : son temps de traversée est donc
arrondi au pas de temps, avec jusqu'à un demi-pas d'erreur par lien.

* Évitez de couper les liens sans raison (le contrôle du réseau les signale).
* Gardez le pas de temps automatique, sauf besoin d'un pas plus fin : un pas plus petit est plus précis, mais le temps
  de calcul et la taille des fichiers de résultats croissent comme 1 / pas².

**Pas de temps automatique.** Le plus grand pas « rond » (1 s, 2 s, 5 s, 10 s, 15 s, 30 s, 1 min...) qui :

* divise les intervalles des profils
* ne dépasse pas le temps de traversée des liens courts (5e centile)
* garde l'erreur d'arrondi moyenne sous 5 %.

Le journal explique la valeur retenue.

**Temps de simulation max automatique.** (plus grand temps d'évacuation statique + plus long temps de parcours + fin
des profils) × 1,5. S'il reste des personnes dans le réseau à la fin, la simulation est relancée avec 50 % de temps en
plus (4 fois au plus).

**Capacité et stockage.** Un lien n'écoule son débit que si `densité max × vitesse libre ≥ 2 × débit` (voitures :
`1 / longueur des véhicules` par voie pour la densité max).

* Sinon il écoule au plus `densité max × vitesse libre / 2`, et ses densités alternent d'un pas de temps au suivant.
* Exemple : un escalier à 0,5 m/s et 3 pers/m² écoule au plus 45 pers/m/min, quel que soit le débit saisi.
* Le contrôle du réseau signale ces liens : augmentez la densité max ou baissez le débit.

**Flux opposés.** Des liens étroits à double sens avec de forts flux dans les deux sens peuvent se bloquer. Le calcul
s'arrête alors et liste les liens bloqués et les couples OD concernés.

**Connecteurs.** Ils ne doivent servir qu'à relier les nœuds OD au réseau. Un connecteur est une seule cellule sans
limite de stockage (il représente l'extérieur), et sa longueur n'est pas comptée dans les longueurs et temps de
parcours des chemins.

**Demande non affectée.** Les couples OD sans itinéraire et la demande d'un nœud vers lui-même ne sont pas affectés :
les résultats en donnent le nombre.

# Paramètres

## Paramètres de l'extension

*Paramètres > Paramètres de l'extension...* s'applique à tous les projets :

* **Mode** : *Comme QGIS*, *Clair* ou *Sombre*, les couleurs de la fenêtre de l'extension
* **Langue** : *Comme QGIS*, *English*, *Français*, *Español*, *Italiano* ou *Português (Brasil)*, appliquée au
  prochain démarrage de l'extension
* **Groupe de couches** : le groupe du panneau des couches où l'extension charge ses couches (`QDynaFlow` par défaut).

Ils sont enregistrés dans le dossier du profil QGIS : ils sont conservés lors des mises à jour de l'extension.

![Paramètres de l'extension](images/fr/20_plugin_settings.png)

## Paramètres de simulation

*Paramètres > Paramètres de simulation...* règle la **tolérance des nœuds** du scénario : des extrémités de liens plus
proches que cette distance (5 mm par défaut) forment le même nœud.

Les paramètres de l'affectation dynamique sont dans l'onglet Calcul (bouton engrenage).

![Paramètres de simulation](images/fr/21_simulation_settings.png)

## Paramètres du réseau

*Paramètres > Paramètres du réseau...* gère les **types de liens**, avec un onglet pour les voitures et un pour les
piétons.

* **+** ajoute un type :
  * *Nouveau type vierge* : les valeurs par défaut de l'extension, sans effet de la densité
  * *Copier du type* : les valeurs par défaut et les courbes d'un type existant.
* La colonne *Valeurs par défaut* règle les valeurs données aux nouveaux liens du type.
* La dernière colonne supprime un type (sauf le connecteur).
* *Appliquer* enregistre les types dans les paramètres de l'extension (pour les nouveaux projets) et dans le projet, et
  met à jour ses scénarios.

![Paramètres du réseau](images/fr/22_network_settings.png)

## Paramètres des matrices

*Paramètres > Paramètres des matrices...* règle le format des fichiers de la matrice OD et des profils OD :

* csv en dessous d'un nombre de couples OD (1 000 par défaut)
* Parquet au-delà.

Un scénario est converti à sa prochaine ouverture.

![Paramètres des matrices](images/fr/23_matrix_settings.png)

## Paramètres de symbologie

*Paramètres > Paramètres de symbologie...* règle :

* l'échelle en dessous de laquelle les liens et les résultats sont étiquetés (1:10 000 par défaut)
* si l'affichage d'une couche décoche les autres couches QDynaFlow de même géométrie.

![Paramètres de symbologie](images/fr/24_symbology_settings.png)

[^scr]: **SCR** (système de coordonnées de référence, en anglais *CRS*) : le système qui relie les coordonnées d'une
    couche à des positions sur la Terre. Il associe un modèle de la Terre (le système géodésique) et, pour un SCR
    projeté, une projection sur un plan (voir
    [Système de coordonnées (cartographie)](https://fr.wikipedia.org/wiki/Syst%C3%A8me_de_coordonn%C3%A9es_%28cartographie%29)
    sur Wikipédia). QDynaFlow mesure les longueurs des liens dans les unités du SCR du projet : choisissez donc un SCR
    *projeté* en mètres, comme le SCR officiel de votre pays. Par exemple, EPSG:2154 (RGF93 / Lambert-93) en France et
    EPSG:27700 (OSGB36 / British National Grid) au Royaume-Uni. Évitez les SCR géographiques en degrés, comme EPSG:4326
    (WGS 84).

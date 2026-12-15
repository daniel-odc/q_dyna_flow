# Sorties dynamiques

L'affectation dynamique simule le déplacement des personnes (ou des véhicules) le long de leurs chemins au cours du
temps, par cellule (un tronçon est découpé en cellules longues de « vitesse libre x pas de temps »). Ses résultats
sont écrits par *Lancer dynamique* (onglet Calcul). Chaque bouton radio charge la couche des cellules du scénario
sélectionné dans la liste des scénarios (si elle n'est pas encore sur la carte), la style et l'affiche seule parmi
les couches de résultats ; les cellules sont étiquetées avec leur valeur en dessous de l'échelle définie dans les
paramètres de symbologie (la même que celle des étiquettes de l'onglet Réseau).

## Agrégé

Une valeur par cellule pour toute la simulation, étiquetée **par tronçon** : l'étiquette d'un tronçon est la plus
grande valeur de ses cellules (elle s'affiche donc même si les cellules sont trop petites pour porter une étiquette).
Les densités sont étiquetées à 0,1 près, les autres indicateurs à l'unité :

- **Densité max** : la plus grande densité atteinte par la cellule. Colorée par niveau de service (A à F, puis Q) ;
  les densités supérieures des niveaux sont réglées dans les paramètres dynamiques de l'onglet Calcul.
- **File d'attente max** : le plus grand nombre de personnes (véhicules) qui n'ont pas pu quitter la cellule en un pas.
- **Densité au pic** : la densité de la cellule quand le réseau contient le plus de personnes, mêmes couleurs que la
  densité max.
- **Débit max** (scénario voitures : débit) : le plus grand flux sortant de la cellule, deux sens.
- **Temps d'évacuation** : l'instant du dernier pas avec des personnes dans la cellule.

## Animé

**Vidéo** : la densité des cellules à chaque pas de temps sur la carte (couleurs des niveaux de service, connecteurs
exclus). Les commandes sont centrées ; le curseur en dessous suit les pas de temps et peut être déplacé pour en
choisir un (son heure s'affiche à sa droite).

- **Lecture** : la carte montre l'évolution de la densité dans le temps, un nouveau pas de temps toutes les
  1 / *vitesse de la vidéo* secondes (les pas de temps par seconde réglés dans les paramètres de la vidéo, le bouton
  engrenage à droite), et le temps de simulation (HH:MM:SS) en haut à droite de la carte. Le bouton devient
  **Arrêt**, qui arrête la vidéo là où elle est ; la vidéo repart du début si elle était arrivée à la fin. Sur un
  gros modèle, la lecture attend que la carte soit dessinée avant le pas suivant.
- **Points** (une case des paramètres de la vidéo, enregistrée dans le scénario, cochée pour un nouveau scénario) : des points se déplacent le long des liens, à côté des
  couleurs de densité, à droite du sens du flux (une seconde ligne de l'autre côté là où des piétons vont aussi dans
  l'autre sens). Les points vont vite là où le flux est libre (niveau de service A) et s'arrêtent presque dans un
  embouteillage (F, Q). Ils sont schématiques : ce ne sont pas les personnes ou les véhicules, et leur vitesse est à
  l'écran (la même à toute échelle), pas en mètres par seconde. Sur un grand modèle, le dessin est plus lent avec les
  points (environ 0,1 s de plus pour 20 000 cellules visibles : zoomez pour une lecture plus rapide).
- **Précédent** / **suivant** : la densité au pas de temps précédent / suivant. **Recommencer** : le premier pas de
  temps.
- **Paramètres** (engrenage), enregistrés dans le scénario : la *vitesse de la vidéo*, l'*heure de début* (l'étiquette de temps affiche le temps de
  simulation à partir de cette heure : avec une heure de début 08:00:00 et un pas de temps de 1 s, l'étiquette affiche
  08:00:00, 08:00:01...) et la *position* de l'étiquette de temps sur la carte (haut-droite, droite, bas-droite, bas,
  bas-gauche, gauche, haut-gauche, haut). **Effacer** (pinceau) : retire de la carte l'étiquette de temps et les panneaux stop (retirés aussi à la fermeture du
  plugin).
- Les cellules sans personne (population ou densité sous la précision de la simulation) n'ont pas de couleur : seul
  le trait fin du réseau est dessiné.
- Choisir une sortie de l'onglet *Agrégé*, ou des sorties statiques, remplace la vidéo sur la carte.

**Séries temporelles** : les sorties des cellules **sélectionnées sur la carte** (les sélectionner dans la couche de
la vidéo ou dans une sortie agrégée) tout au long de la simulation. Cocher les sorties à gauche (densité, population
dans chaque sens, file d'attente, débit, vitesse) ; avec des sorties d'unités différentes il y a deux axes Y (la
première unité à gauche, les autres à droite). L'axe du temps affiche MM:SS, ou HH:MM:SS si la simulation dure plus
d'une heure. Une cellule est nommée dans la légende par son nom (le nom de son tronçon), sinon par son id. Au plus 12
cellules sont tracées.

## Avertissements

- *Les entrées ont changé après ce calcul* : un fichier du scénario ou l'une de ses couches a été modifié après
  l'écriture des résultats. Ils sont toujours affichés, mais peuvent ne pas correspondre aux entrées actuelles :
  relancer le scénario.
- *Le réseau est bloqué par des flux opposés* : plus personne ne pouvait avancer (des personnes se croisant en sens
  opposés sur un tronçon se sont bloquées mutuellement) : la simulation s'est arrêtée, les temps d'évacuation ne sont
  pas valables. Le message (boîte de message, console, avertissements de l'onglet Résultats) donne le temps d'arrêt,
  les **tronçons bloqués** (leur `fid` dans la couche du réseau : les cellules où les deux sens sont occupés à l'arrêt)
  et les **couples OD** des personnes qui y sont bloquées, avec leur nombre. Le `fid` n'est pas modifiable dans la
  couche du réseau chargée par le plugin. Dans un scénario voitures les liens sont à sens unique, il n'y a donc pas
  de flux opposés : le message indique *Le réseau est en situation de blocage total* (véhicules qui se bloquent
  mutuellement), les tronçons bloqués sont les cellules pleines de véhicules (90 % ou plus de leur population max)
  et les couples OD sont ceux des véhicules bloqués.
- *Le dernier calcul a échoué* : par exemple le temps de simulation était trop court (des personnes étaient encore
  dans le réseau au temps de simulation max : l'augmenter, onglet Calcul). Les résultats affichés sont ceux du
  calcul précédent.

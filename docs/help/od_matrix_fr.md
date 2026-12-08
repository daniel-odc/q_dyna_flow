# Matrice OD

La demande de chaque **origine** (lignes) vers chaque **destination** (colonnes), identifiées par leur id OD
(champ `od_id` de la couche des nœuds OD). Chaque nœud OD est une origine et une destination. Une **cellule vide**
est une paire OD sans enregistrement (pas de demande) ; **0** est un enregistrement d'une demande nulle. Saisir une
valeur dans une cellule vide crée l'enregistrement ; vider une cellule (texte vide ou *Suppr*) le supprime.

Seuls les enregistrements sont sauvegardés, aussitôt après chaque modification, dans `od_matrix` (colonnes `origin`,
`destination`, `volume`) et `od_profiles` (colonnes `origin`, `destination`, `profile_id`, les paires qui ne suivent
pas le profil 0). Les fichiers sont des fichiers CSV en dessous d'un nombre de paires OD et des fichiers Parquet à
partir de ce nombre (*Paramètres > Paramètres des matrices*, 1000 par défaut) ; un scénario ouvert avec des fichiers
dans l'autre format est converti.

## Créer la matrice

- **Tables depuis les nœuds OD** (affiché tant que la matrice est vide ou sans volume) : une matrice vide, avec
  une ligne et une colonne par nœud de la couche des nœuds OD.
- **Importer un fichier de matrice** : fichier csv, xls, xlsx ou dbf, soit
  - **en colonnes** : une ligne par paire OD, avec un champ des origines, un champ des destinations et un champ
    des volumes, choisis dans la boîte de dialogue (autres champs ignorés ; une paire donnée deux fois est
    additionnée) ;
  - **carrée** : première colonne = origines, première ligne = destinations, cellules = volumes.

  Les ids OD sont des entiers, les volumes des nombres positifs (cellules vides : 0, virgule décimale acceptée).
  La matrice importée remplace la matrice actuelle.

## Modifier

- **Restaurer la matrice précédente** : la matrice (et les profils OD) telle qu'enregistrée avant la dernière
  modification ; chaque clic revient d'une modification en arrière (les 10 dernières modifications de la session,
  par scénario).
- **Cellules** : saisir une valeur (vide : 0).
- **Totaux** (en bleu, première ligne et première colonne) : le total attiré par chaque destination et émis par
  chaque origine. Modifier un total met à l'échelle les cellules de sa ligne ou de sa colonne pour l'atteindre
  (une ligne de zéros le reçoit également réparti, hors paire du nœud vers lui-même). Le total passe en **vert**
  s'il a été diminué, en **rouge** s'il a été augmenté.
- **Clic droit sur un id OD** : *Zoomer sur le centroïde* (la carte centrée sur le nœud OD), *Ajouter une ligne*
  / *Ajouter une colonne* (nouvel id OD, de zéros), *Supprimer la ligne* / *Supprimer la colonne* (après
  confirmation).
- **Copier / coller** : sélectionner des cellules et appuyer sur *Ctrl+C* pour les coller dans un tableur ;
  sélectionner une cellule et appuyer sur *Ctrl+V* pour coller à partir de celle-ci un bloc copié d'un tableur
  (les cellules des totaux ne sont pas collées) ; *Suppr* met les cellules sélectionnées à 0.

## Vérifications

L'encadré orange (cliquer pour le déplier) liste les origines et destinations absentes de la couche des nœuds OD,
et celles non reliées au réseau : aucune extrémité de tronçon connecteur (type 0) à moins de la tolérance des
nœuds.

## Grandes matrices

Au-delà de 1000 origines ou 10 000 cellules, une fenêtre des 100 premières origines x 100 premières destinations (par
id OD croissant) est affichée, aussi juste après l'import d'un fichier de matrice : saisir un id OD (affiché à partir
de celui-ci) ou des ids et plages d'ids OD (`12, 20-35`) dans *Origines* et *Destinations*, puis *Afficher*. Les
totaux sont ceux de toute la matrice. L'onglet Profils OD a ses propres champs de recherche *Origines* et
*Destinations*.

## Afficher les attributs des nœuds

Style de la couche des nœuds OD sur la carte :

- *Style brut* : le style de base des nœuds OD ;
- *Émissions/Attractions* : cercles proportionnels au total émis + attiré par chaque nœud, camembert des parts
  émise et attirée ;
- *Origines* : les nœuds émettant une demande, cercles proportionnels au total émis ;
- *Destinations* : les nœuds attirant une demande, cercles proportionnels au total attiré.

Les trois styles partagent la même échelle (surface proportionnelle à la valeur, 15 mm pour le plus grand total
émis + attiré). Les styles sont les fichiers `styles/od_nodes_*.qml` ; les totaux viennent de la matrice (champs
`qdf_emitted`, `qdf_attracted` et `qdf_total` joints à la couche, sans y être écrits ; plus grands totaux dans les
variables de couche `qdf_max_emitted`, `qdf_max_attracted`, `qdf_max_total`). Quand aucun nœud ne peut être
affiché, la ligne d'état en donne la raison (aucun volume, ou aucun id OD de la couche dans la matrice).

La sélection d'un scénario coche ses couches du réseau et des nœuds OD dans le panneau des couches et décoche
celles des autres scénarios.

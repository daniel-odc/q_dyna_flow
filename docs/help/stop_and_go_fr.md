# Stop and go

Le Stop and go ferme et ouvre des liens par cycles, par exemple pour simuler des feux ou des portes qui laissent passer les
personnes à tour de rôle.

## 1. Identifiant stop and go

Sélectionnez des liens dans la couche réseau du scénario sur la carte, saisissez un identifiant et cliquez sur **Affecter
l'id aux liens sélectionnés**. L'identifiant est écrit dans le champ `stop_and_go_id` de la couche réseau (le champ est
ajouté s'il n'existe pas). Les liens ayant le même identifiant sont fermés et ouverts ensemble. Cochez la case œil (*Show stop and go sections*) pour les voir sur
la carte : un cercle au milieu de chaque section avec son identifiant (`styles/stop_and_go.qml`). Les cercles et
identifiants des liens d'un cycle ont la même couleur, indiquée à côté du nom du cycle dans le tableau.

## 2. Cycles

Un cycle a une **unité** (secondes par défaut, ou minutes : l'affichage de ses durées), un **nom**, une **heure de
début**, une **durée** (dans l'unité) et une **heure de fin** (non renseignée : jusqu'à la fin de la simulation). Il se
répète à chaque durée, de son début à sa fin. Le bouton **+** l'ajoute. Le tableau des cycles est modifiable (double-clic sur
une cellule ; l'unité est une liste) et un clic droit sur une ligne propose *Supprimer le cycle* (avec son phasage).

## 3. Gestion du stop and go

Choisissez un cycle et un identifiant stop and go (*Lien*), puis cliquez sur le bouton **+** (*Ajouter les liens au cycle*) : une ligne apparaît dans le
tableau de phasage, avec un axe de temps dans l'unité du cycle (graduations principales tous les 10). Dans chaque ligne, le
rectangle **vert** est le temps de passage (liens ouverts) et la partie **rouge** le temps d'arrêt (fermés). Déplacez le
rectangle vert à la souris, ou tirez ses bords, pour définir quand le passage commence et finit. Clic droit sur une ligne
pour basculer son motif entre **arrêt / passage / arrêt** (vert au milieu) et **passage / arrêt / passage** (rouge au
milieu), ou pour la retirer du cycle.

Un **avertissement** s'affiche quand le plan n'est pas cohérent : les liens d'un identifiant sont dans plusieurs cycles
actifs en même temps, ou aucun lien du réseau n'a un identifiant du plan.

## Calcul et animation

Dans l'onglet Calcul, *Paramètres dynamiques*, la case **Use Stop & Go** (affichée dès que le stop and go est défini) applique
les cycles au calcul dynamique ; décochée, ils sont ignorés. Dans l'animation des résultats (onglet *Animé*), un
**panneau stop** est affiché au milieu de chaque section fermée et retiré pendant son temps de passage.

Les anciennes règles par nom de section (versions précédentes) sont toujours appliquées ; l'onglet les signale et peut les supprimer.

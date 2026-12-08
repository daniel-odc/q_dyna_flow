# Calcul

Un scénario se calcule en deux étapes : l'**affectation statique** (choix d'itinéraire : les chemins des couples OD
et la demande sur chaque tronçon, sur toute la demande) et, en option, l'**affectation dynamique** (la simulation des
personnes ou véhicules se déplaçant le long de ces chemins au cours du temps, avec les profils de demande). Les
paramètres de chaque étape se règlent dans son propre cadre, pour le scénario courant.

## Paramètres statiques

**Algorithme de choix d'itinéraire**

- **Plus court chemin** : toute la demande d'un couple OD prend son plus court chemin, **par temps de parcours**
  (par défaut, aux vitesses libres) ou **par distance**.
- **Multi-chemins** : la demande d'un couple OD est répartie entre plusieurs chemins, selon les parts du tableau
  (voir le bouton d'aide à côté) : la première part sur le plus court chemin, la deuxième sur le suivant, et ainsi de
  suite. *Nombre max de chemins par OD* fixe le nombre de parts (le tableau suit pendant la saisie) ; la colonne
  *Somme* est verte à 100 %, rouge sinon, et le bouton *100 %* met les parts à l'échelle pour totaliser 100 % en
  gardant leurs proportions.
- **Équilibre** : la demande répartie entre les chemins de sorte qu'aucun ne soit plus rapide que les autres (*nombre
  max de chemins par OD*). **Pas encore implémenté** : grisé, il ne peut pas être sélectionné.

Le bouton d'aide de la ligne explique le choix d'itinéraire.

**Enregistrer le fichier des itinéraires** : coché (par défaut), le calcul écrit les itinéraires des couples OD (une
ligne par chemin), que la sortie *Itinéraires* de l'onglet Résultats montre sur la carte. Au-delà de 10 000 itinéraires
le fichier est une table sans géométrie (beaucoup plus léger : un grand modèle a des millions d'itinéraires) et les
itinéraires ne peuvent pas être montrés sur la carte. Décoché, aucun fichier d'itinéraires n'est écrit et la sortie
*Itinéraires* est désactivée.

Les chemins forcés par des points dans le module *Itinéraires* (avancé) remplacent les chemins de leur couple OD,
quel que soit l'algorithme.

## Paramètres dynamiques

- **Pas de temps de la simulation** et **Temps de simulation max** : voir le bouton d'aide du cadre.
- **Paramètres...** : paramètres avancés de l'affectation dynamique :
  - *Niveaux de service A à F* : les densités supérieures des niveaux de service (au-delà de F : Q), utilisées pour
    colorer les résultats ;
  - *Bloqué après (pas)* : la simulation s'arrête, le réseau étant considéré comme bloqué, après ce nombre de pas
    sans aucun mouvement ;
  - *Vitesses et débits dépendant de la densité* : applique les courbes débit / densité (module *Comportement
    dynamique*) au lieu de vitesses et débits constants ;
  - *Lisser les profils de demande* : la demande varie linéairement dans chaque intervalle des profils au lieu
    d'être constante ;
  - *Profils donnés en arrivées* : les profils donnent les arrivées aux destinations : chaque chemin part plus tôt de
    son temps de marche (aussi réglé dans l'onglet *Profils*) ;
  - *Longueur des véhicules* (voitures) : longueur moyenne d'un véhicule dans une file, qui donne la densité max des
    tronçons.

Les profils de demande ne sont utilisés que par l'affectation dynamique (onglets *Profils* et *Profils OD*).

## Lancer

- **Calculer plusieurs scénarios ?** coché : la liste des scénarios reçoit une case par scénario, et les boutons
  calculent les scénarios cochés l'un après l'autre (sinon le scénario courant).
- **Lancer statique** : le choix d'itinéraire et l'affectation statique ; les résultats sont les couches de
  l'affectation statique (total et par sens) et les itinéraires.
- **Lancer dynamique** : l'affectation statique puis l'affectation dynamique (il n'y a pas de résultats dynamiques
  sans résultats statiques) ; les résultats sont les couches de l'affectation statique, la couche des cellules, la
  vidéo et les séries temporelles. Non disponible (grisé) pour un scénario de plus de 1000 paires OD avec une demande
  (`DYNAMIC_MAX_OD`) : cette limite est provisoire.

Chaque scénario se calcule avec **ses propres paramètres** (ceux enregistrés dans son `scenario.json`), pas avec ceux
affichés pour le scénario courant. La barre de progression suit les scénarios ; **Annuler** arrête après le scénario
en cours. Les paramètres de chaque calcul, ses temps d'exécution par étape et ses messages sont écrits dans la console
du journal (bouton pour l'effacer) ; l'onglet Calcul reste affiché : ouvrir l'onglet *Résultats* pour voir les
résultats.

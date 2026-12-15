# Itinéraires

L'onglet affiche l'**algorithme de choix d'itinéraire** du scénario (réglé dans l'onglet Calcul) et comporte deux cadres :
les itinéraires trouvés par l'algorithme (*Itinéraires courants*) et les chemins que vous forcez par des points
(*Itinéraires forcés*).

## Itinéraires courants

**Calculer les itinéraires** lance le choix d'itinéraire (le même que la première étape d'un calcul) et liste les chemins :
origine, destination, personnes, part, profil, longueur et temps de parcours. Chercher l'**origine** et la
**destination** d'un couple OD (saisir pour chercher), parcourir les couples OD un par un avec les boutons
**précédent / suivant**, ou sélectionner une ligne du tableau : les itinéraires du couple sont dessinés sur la carte
(lignes rouges avec une pointe de flèche à la destination, étiquetées avec les personnes qui prennent chaque chemin ; le
zoom est conservé s'ils sont tous visibles, sinon la carte se déplace vers eux). Les boutons précédent / suivant sont grisés
tant que les itinéraires ne sont pas calculés.
C'est le même outil que la sortie *Itinéraires* de l'onglet Résultats.

## Itinéraires forcés

Un chemin forcé va d'une origine à une destination **en passant par des points intermédiaires** (chacun ramené au nœud
le plus proche du réseau, les tronçons entre eux étant des plus courts chemins à vitesse libre). Les chemins forcés d'un
couple OD **remplacent** les chemins de l'algorithme pour ce couple.

- **Ajouter** / **supprimer** un chemin ; **précédent** / **suivant** affichent les chemins forcés un par un sur la
  carte : le nœud d'origine (vert), le nœud de destination (rouge), les points intermédiaires (bleu) avec leur ordre
  comme étiquette, et l'itinéraire suivi par le chemin (ligne orange en tirets). Les styles sont
  `styles/manual_path.qml` (points) et `styles/manual_route.qml` (itinéraire) : ils peuvent être modifiés.
- La première colonne du tableau est le **numéro du chemin** : cliquer dessus sélectionne la ligne et affiche le chemin
  sur la carte, avec les autres itinéraires forcés de son couple OD (transparents à 50 %), le plus court chemin pour la
  part manquante quand le couple est complété (voir les avertissements) et la part de chaque itinéraire en étiquette.
- **Origine** et **destination** : ids OD. **Demande** : la demande complète du couple OD (100 %) de la matrice OD, non
  modifiable ; clic droit dessus puis *Mettre à jour la demande* pour la modifier une fois, ce qui met à jour la matrice OD.
  **Part** : la part de la demande du couple OD qui prend ce chemin (`70%`). **Profil** : le profil de demande, choisi
  parmi les profils du scénario. **Points intermédiaires** : `lat, lng; lat, lng` (WGS84, les points sont conservés dans
  le SCR du réseau).
- **Clic droit** sur la cellule origine ou destination, puis *Choisir sur la carte* : cliquer le nœud OD sur la carte.
  Clic droit sur la cellule des points intermédiaires, puis :
  - *Choisir sur la carte* : cliquer les points intermédiaires sur la carte, l'un après l'autre (clic droit : terminé,
    Échap : arrêter) ;
  - *Supprimer les points intermédiaires* ;
  - *Réordonner les points intermédiaires* : le chemin est affiché, puis cliquer ses points intermédiaires sur la carte
    dans leur nouvel ordre (clic droit : appliquer, les points non cliqués venant après les autres, Échap : annuler).

### Avertissements

- Quand les parts des chemins forcés d'un couple OD **ne totalisent pas 100 %**, un cadre d'avertissement le signale. Si
  la somme est inférieure à 100 %, cocher **Compléter la part sur le plus court chemin** : la part manquante prend alors
  le ou les itinéraires renvoyés par l'algorithme pour ce couple (dans les proportions de leurs propres parts). Sinon la
  demande du couple n'est pas entièrement affectée.
- Quand aucun itinéraire n'existe avec les points intermédiaires d'un chemin (ou qu'un id OD n'est pas un nœud OD), un
  cadre d'avertissement nomme le chemin.
- Quand les points intermédiaires font repasser un chemin par un tronçon (un demi-tour : la simulation n'autorise pas
  qu'un chemin passe deux fois par le même tronçon), un cadre d'avertissement nomme le chemin et le ou les tronçons par leur fid, et une boîte de message
  apparaît quand un point intermédiaire choisi sur la carte en est la cause.

L'onglet Calcul, *Paramètres statiques*, a une case **Utiliser les itinéraires forcés** quand il y a des chemins forcés :
cochée (par défaut), l'affectation les utilise ; décochée, seul l'algorithme est utilisé.

Les chemins forcés sont enregistrés avec le scénario (`manual_paths.csv`, avec la colonne `complete`).

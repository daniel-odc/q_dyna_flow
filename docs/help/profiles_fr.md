# Profils

> **Affectation dynamique seulement.** Les profils disent *quand* la demande entre dans le réseau : ils sont
> utilisés par l'affectation dynamique, pas par l'affectation statique (choix d'itinéraire et volumes statiques).
> Si vous ne faites que des affectations statiques, vous pouvez ignorer cet onglet et l'onglet *Profils OD*.

Un profil répartit la demande d'une paire OD dans le temps : une colonne par intervalle de temps, la part de la
demande entrant pendant l'intervalle, en %. Chaque paire OD suit un profil, choisi dans l'onglet *Profils OD*.

## Options (première ligne)

- **Départs / Arrivées** : les profils donnent les départs des origines, ou les arrivées aux destinations. Avec
  *Arrivées*, chaque chemin part plus tôt de son temps de marche pour que sa demande arrive comme indiqué (option
  *Profils donnés en arrivées* de l'onglet Calcul, cochée avec elle).
- **Départs sur** (ou *Arrivées sur*) : durée des profils, en heures, minutes ou secondes.
- **Pas de temps** : durée de chaque intervalle (une colonne chacun), dans l'unité de la durée ou une unité plus
  petite. Il ne doit pas être plus court que le pas de temps de la simulation (onglet Calcul).

Changer la durée ou le pas de temps rééchantillonne les profils : chaque part est répartie également sur son
intervalle. Avec une durée plus courte, la demande au-delà est perdue (son profil fait alors moins de 100 %).

## Profils

- Le **profil 0** est toujours **ASAP** : toute la demande au début. C'est le profil des paires OD par défaut ;
  il n'est pas modifiable.
- **Ajouter un profil** ajoute un profil du **Type de profil** choisi :
  - *ASAP* : 100 % dans le premier intervalle ;
  - *Uniforme* : la même part dans chaque intervalle ;
  - *Exponentiel* : décroissant, l'essentiel de la demande au début ;
  - *Gaussien* : une cloche centrée sur le milieu de la durée.
- Les valeurs peuvent ensuite être modifiées : ce sont des **pourcentages** (saisir `20` pour 20 %, `0.5` pour
  0,5 %). La colonne **Somme** est verte à 100 %, rouge sinon.
- **Copier / coller** : sélectionner des cellules et appuyer sur *Ctrl+C* pour les coller dans un tableur (en
  pourcentages, sans la colonne Somme) ; sélectionner une cellule et appuyer sur *Ctrl+V* pour coller à partir de
  celle-ci un bloc de pourcentages (le profil 0 et les sommes ne sont pas collés) ; *Suppr* met les cellules
  sélectionnées à 0 %.
- **Clic droit sur un id de profil** :
  - *Ramener à 100 %* : les valeurs mises à l'échelle pour faire 100 %, en gardant leur répartition ;
  - *Monter* / *Descendre* : le profil renuméroté (le profil 0 reste le premier) ;
  - *Supprimer le profil* : les paires OD qui le suivent suivent le profil 0, les profils suivants remontent d'un
    rang.

  Les profils OD suivent les nouveaux numéros.

## Graphique et avertissements

Le graphique montre les profils (sauf le profil 0) en fonction du temps ; le séparateur entre le tableau et le
graphique peut être déplacé. En dessous, les avertissements : profils utilisés dans les *Profils OD* mais non
définis ici (en rouge), profils définis ici mais suivis par aucune paire OD (en orange).

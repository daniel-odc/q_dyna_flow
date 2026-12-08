# Profils OD

> **Affectation dynamique seulement.** Les profils OD sont utilisés par l'affectation dynamique, pas par
> l'affectation statique (choix d'itinéraire et volumes statiques). Si vous ne faites que des affectations
> statiques, vous pouvez ignorer cet onglet et l'onglet *Profils*.

Chaque cellule donne le **profil de départ** suivi par la demande d'une paire OD (origine en lignes, destination en
colonnes) : l'id d'un profil de l'onglet *Profils*, c'est-à-dire la façon dont la demande de la paire est répartie
dans le temps.

- **0** (par défaut) : le profil ASAP, toute la demande de la paire part dès qu'elle le peut (au début).
- **1, 2...** : les profils ajoutés dans l'onglet *Profils*. Un id qui n'y est pas défini s'affiche en rouge.

Sous le tableau, les avertissements : profils utilisés ici mais non définis dans l'onglet *Profils* (en rouge),
profils définis là-bas mais suivis par aucune paire OD (en orange).

Le tableau a toujours la forme de la matrice OD : les lignes et colonnes sont ajoutées ou supprimées avec celles de
la matrice (nouvelles paires OD : profil 0). Quand des profils sont déplacés ou supprimés dans l'onglet *Profils*,
les ids des cellules suivent.

## Modifier

- Saisir un id de profil dans une cellule (vide : 0).
- *Ctrl+C* copie les cellules sélectionnées (pour les coller dans un tableur) ; *Ctrl+V* colle à partir de la
  cellule courante un bloc copié d'un tableur ; *Suppr* met les cellules sélectionnées à 0.
- **Restaurer les profils OD précédents** : les profils OD tels qu'enregistrés avant la dernière modification, une
  modification en arrière par clic (les 10 dernières modifications de la session).

Pour une grande matrice, le tableau montre une fenêtre des 100 premières origines x 100 premières destinations (ids OD
croissants) ; les champs de recherche *Origines* et *Destinations* fonctionnent comme dans l'onglet *Matrice OD* (un id
OD, ou des ids et plages d'ids, puis *Afficher*).

Le profil des itinéraires imposés (onglet Itinéraires) d'un couple OD suit son profil OD : changer le profil OD d'un
couple change le profil de ses itinéraires imposés.

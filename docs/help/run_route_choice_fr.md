# Choix d'itinéraire

Le choix d'itinéraire décide quels **chemins** la demande de chaque couple OD emprunte dans le réseau. C'est la
première étape de chaque calcul, et son résultat est l'**affectation statique** : la demande sur chaque tronçon,
quel que soit le temps. L'affectation dynamique déplace ensuite les personnes ou véhicules le long de ces chemins au
cours du temps.

## Algorithmes

- **Plus court chemin** : toute la demande d'un couple OD prend son plus court chemin.
  - *par temps de parcours* (par défaut) : le chemin le plus rapide, avec les vitesses libres des tronçons ;
  - *par distance* : le plus court chemin en longueur, quelles que soient les vitesses.

  Simple et rapide : un bon début, et suffisant quand le réseau n'a pas de vrais itinéraires alternatifs.
- **Multi-chemins** : la demande d'un couple OD est répartie entre plusieurs chemins. La première part va sur le plus
  court chemin, la deuxième sur le suivant, et ainsi de suite (voir le bouton d'aide à côté du tableau). Les chemins
  évitent les tronçons déjà chargés quand des courbes vitesse / densité du *Comportement statique* sont définies.
- **Équilibre** (grisé : pas encore implémenté) : la demande répartie entre les chemins d'un couple OD de sorte
  qu'aucun ne soit plus rapide que les autres, compte tenu de la congestion que la demande crée elle-même.

## Bon à savoir

- Les couples OD **sans itinéraire** (nœuds OD non reliés au réseau) et la demande d'un nœud **vers lui-même** ne sont
  pas affectés : un avertissement dans la console du journal donne leur nombre et les personnes non affectées, et le
  calcul continue avec les autres couples.
- Les **chemins manuels** (module avancé *Itinéraires*) remplacent les chemins de leur couple OD, quel que soit
  l'algorithme.
- Les paramètres sont enregistrés avec chaque scénario : quand plusieurs scénarios sont calculés, chacun utilise les
  siens.

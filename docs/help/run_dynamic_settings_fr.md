# Paramètres avancés de l'affectation dynamique

Les valeurs usuelles conviennent à la plupart des scénarios : ne les modifier que pour une étude particulière.

- **Niveaux de service A à F** : les densités supérieures des niveaux de service A à F, séparées par des virgules
  (au-delà de F : Q), dans l'unité de densité du type de scénario. Elles servent seulement à colorer les résultats
  (onglet *Résultats*) et à donner les parts de personnes x temps par niveau dans le résumé.
- **Bloqué après (pas)** : nombre de pas sans aucun mouvement après lequel le réseau est considéré comme bloqué (par
  exemple deux flux opposés coincés dans un tronçon) : le calcul s'arrête, réseau bloqué. Le message donne les
  tronçons bloqués et les couples OD concernés.
- **Vitesses et débits dépendant de la densité** : la vitesse et le débit des tronçons dépendent de la densité, avec
  les courbes débit / densité du module *Comportement dynamique*. Décoché : vitesse et débit constants. Demande au
  moins une courbe.
- **Lisser les profils de demande** : la demande varie linéairement dans chaque intervalle des profils. Décoché : elle
  est constante dans chaque intervalle.
- **Profils donnés en arrivées** : les profils donnent les arrivées aux destinations : chaque chemin part plus tôt de
  son temps de marche. La même option que *Arrivées* dans l'onglet *Profils*.
- **Longueur des véhicules** (scénarios voitures) : longueur moyenne d'un véhicule dans une file, intervalle compris :
  la densité max d'un tronçon est d'un véhicule par voie sur cette longueur.

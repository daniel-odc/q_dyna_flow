# Comportement statique : courbes vitesse / densité

Le choix d'itinéraire ralentit les tronçons que la demande affectée charge : la vitesse d'un tronçon chargé devient
`vitesse libre x facteur`, le facteur étant lu dans ces courbes à la **densité statique** du tronçon (les personnes ou
véhicules qui lui sont affectés par m² pour les piétons, par km et par voie pour les voitures, comme si toute la demande
était dans le réseau en même temps). Les chemins suivants (algorithme multi-chemins) peuvent alors éviter les tronçons
chargés. Un type de tronçon sans courbe garde sa vitesse.

## Boutons

- **Défaut** : remplace les courbes par celles du modèle du type de scénario (`templates/curves/<type>/static`).
- **Importer...** : remplace les courbes par celles d'un fichier csv : les densités dans la première colonne, une
  colonne par type de tronçon (le format `speed_curves.csv` du dossier d'un scénario).
- **Exporter...** : enregistre les courbes dans un fichier csv.

Un avertissement indique les types de tronçon du réseau (connecteurs et liens ignorés exclus) qui n'ont pas de colonne.

## Graphique et tableau

Le graphique trace une courbe par type de tronçon : la part de la vitesse libre conservée (Y) en fonction de la
densité (X). Le tableau contient les valeurs, dans l'unité de densité du type de scénario ; les courbes sont linéaires
entre ses lignes et constantes au-delà. Les valeurs sont modifiables, et peuvent être copiées (Ctrl+C) et collées (Ctrl+V)
depuis ou vers un tableur ; les étiquettes et le nombre de lignes et de colonnes ne peuvent pas être changés (pas de
bouton pour en ajouter ou en supprimer) : les courbes se chargent avec *Défaut* et *Importer...*. Un clic sur la
première cellule sélectionne tout le tableau.

## Voitures

Les modèles pour les voitures sont des courbes BPR (Bureau of Public Roads, 1964) des types de route 1 à 4 ; leurs
formules et leurs sources sont dans `docs/model.md` (*Cars: density curves*).

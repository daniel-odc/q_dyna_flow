# Comportement dynamique : courbes débit / densité

Avec *Vitesses et débits dépendant de la densité* coché (onglet Calcul, paramètres dynamiques), la vitesse et le débit
de chaque cellule de l'affectation dynamique sont multipliés à chaque pas de temps par un **facteur** lu dans ces
courbes, une par type de tronçon. Le facteur dépend

- de la **densité** de la cellule (lignes, dans l'unité de densité du type de scénario), et
- de la part de **flux opposé** dans la cellule (colonnes) : les personnes (véhicules) de la cellule qui vont dans
  l'autre sens, en %. 0 % signifie que tout le monde va dans le même sens ; 50 % autant de personnes dans chaque sens
  (les deux flux se gênent le plus) ; 100 % une cellule où personne ne va dans le sens considéré. Derrière cet
  affichage, les fichiers contiennent la part du sens (0 à 1) : la part de flux opposé est `100 x (1 - part)`.

Sans courbe, un type de tronçon garde une vitesse et un débit constants.

**Voitures** : les liens sont à sens unique, il n'y a donc pas de flux opposé entre voitures et le facteur ne dépend
que de la densité. L'onglet ressemble alors à l'onglet statique : une courbe et une colonne par type de route
(`flow_density.csv` du dossier du scénario), et pas de boutons radio.

## Boutons

- **Défaut** : remplace les courbes de tous les types de tronçon par celles du modèle du type de scénario
  (`templates/curves/<type>/dynamic`).
- **Importer...** : remplace les courbes par des fichiers csv (plusieurs à la fois) : le format
  `flow_density_type_<type>.csv`, les densités dans la première colonne et les parts du sens dans la première ligne ;
  le type de tronçon est le nombre après `type_` dans le nom du fichier, sinon le type affiché.
- **Exporter...** : enregistre la courbe du type de tronçon affiché dans un fichier csv.
- **Type de tronçon** : un bouton radio par type de tronçon du réseau ou des courbes ; la courbe affichée est celle
  sélectionnée (un type sans courbe est grisé : la charger avec *Défaut* ou *Importer*). Les courbes se chargent avec
  ces boutons seulement : le tableau n'a pas de bouton pour ajouter ou supprimer une courbe, une ligne ou une colonne.

Un avertissement indique les types de tronçon du réseau qui n'ont pas de courbe.

## Graphique et tableau

Le graphique trace, pour le type de tronçon affiché, une courbe par part de flux opposé, colorée du jaune (0 %, un seul
sens) au violet foncé (le plus de flux opposé) : le facteur (Y) en fonction de la densité (X). Le tableau contient les
valeurs ; elles sont modifiables, et peuvent être copiées (Ctrl+C) et collées (Ctrl+V) depuis ou vers un tableur (les
étiquettes et le nombre de lignes et de colonnes ne peuvent pas être changés). Un clic sur la première cellule
sélectionne tout le tableau. Les courbes sont linéaires entre les lignes et les colonnes, et constantes au-delà.

## Voitures

Les modèles pour les voitures sont le diagramme triangulaire de Newell et Daganzo (variante : Greenshields) ; leurs
formules et leurs sources sont dans `docs/model.md` (*Cars: density curves*).

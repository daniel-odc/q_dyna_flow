# Sorties statiques

L'affectation statique (choix d'itinéraire) met toute la demande de chaque couple OD sur son ou ses chemins, sans
temps : elle montre **où vont les personnes**, pas quand. Ses résultats sont écrits par *Lancer statique* ou *Lancer
dynamique* (onglet Calcul). Chaque bouton radio charge la couche du scénario sélectionné dans la liste des scénarios
(si elle n'est pas encore sur la carte), la style et l'affiche seule parmi les couches de résultats ; les tronçons
sont étiquetés avec leur valeur en dessous de l'échelle définie dans les paramètres de symbologie (la même que celle
des étiquettes de l'onglet Réseau).

## Sorties

- **Affectation statique** : les personnes affectées à chaque tronçon par le choix d'itinéraire, deux sens ensemble
  (champ `static`).
- **Statique par sens** : les personnes affectées à chaque tronçon dans chaque sens, dessinées de part et d'autre du
  tronçon (champs `static_d1`, dans le sens de saisie du tronçon, et `static_d2`, le sens opposé). Un sens que
  personne n'emprunte n'est pas dessiné.
- **Temps d'évacuation statique** : le temps nécessaire pour évacuer les personnes affectées à un tronçon à son
  débit de capacité (champ `static_clearance_time`, en secondes) : `personnes / (débit x largeur)`. Le débit deux sens
  est utilisé quand le sens minoritaire porte plus de 2 % des personnes. Les connecteurs n'en ont pas. C'est un
  minorant du temps que le tronçon prend dans la simulation (pas de file, pas d'interaction entre les tronçons).

## Itinéraires

Disponible si le calcul a enregistré les itinéraires (*Enregistrer le fichier des itinéraires* coché dans l'onglet
Exécution) et s'il y en a au plus 10 000 (au-delà, le fichier des itinéraires n'a pas de géométrie).

Le bouton radio **Itinéraires** affiche le cadre ci-dessous et remplace les autres sorties sur la carte (choisir une
autre sortie masque les itinéraires). Il montre les chemins d'un couple OD, sans changer le zoom de la carte s'ils sont tous visibles (sinon la carte se déplace vers eux) : des
lignes rouges avec une pointe de flèche à leur extrémité (la destination), chacune étiquetée avec les personnes qui
la prennent (la demande du couple OD multipliée par la part du chemin).

- Saisir dans les cases **Origine** et **Destination** pour les chercher (choisir une origine liste ses destinations
  et affiche la première).
- Les boutons **précédent** et **suivant** parcourent les couples OD un par un (le premier suit le dernier).

Le texte sous les cases donne la position du couple dans la liste, ses personnes et son nombre de chemins.

## Avertissements

- *Les entrées ont changé après ce calcul* : un fichier du scénario (matrice OD, profils, courbes, paramètres...) ou
  l'une de ses couches a été modifié après l'écriture des résultats. Ils sont toujours affichés, mais peuvent ne pas
  correspondre aux entrées actuelles : relancer le scénario.
- Couples OD sans itinéraire, ou d'un nœud vers lui-même : leurs personnes ne sont **pas affectées**, les couples
  sont listés.
- *Le dernier calcul a échoué* : les résultats affichés sont ceux du calcul précédent.

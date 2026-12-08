# Pas de temps et temps de simulation max

Ils sont en haut des *Paramètres avancés de la simulation* (bouton *Paramètres* du cadre *Paramètres dynamiques*). Chacun est
calculé à chaque calcul dynamique (*Automatique*, coché par défaut) ou réglé à la main (décochez *Automatique*) ; le bouton
*Défaut* à côté de chacun (flèches circulaires) calcule le défaut maintenant, d'après les itinéraires et les profils, et
recoche *Automatique*. Les valeurs affichées sont celles du dernier calcul, ou celles qui viennent d'être calculées. Elles
s'écrivent `H:mm:ss` (`H:mm:ss.zzz` pour le pas de temps), les heures sans limite.

**Temps de simulation max** (automatique)

Les itinéraires sont calculés d'abord, puis

> temps de simulation max = (**évacuation** + **trajet** + **entrées**) x **ratio**

* *évacuation* : le plus grand temps d'évacuation statique des tronçons (personnes affectées à un tronçon / capacité de
  son débit) ;
* *trajet* : le plus long temps de parcours d'un chemin à vitesse libre, connecteurs exclus ;
* *entrées* : la fin du dernier intervalle des profils de demande utilisés par les chemins qui ont de la demande (si les
  profils sont des arrivées, plus la différence entre le plus long et le plus court temps de marche) ;
* *ratio* : 1,5 par défaut (paramètres avancés), de la marge pour la congestion que les trois temps ne voient pas.

La simulation s'arrête dès que le réseau est vide (le *temps d'évacuation* des résultats). S'il reste des personnes dans
le réseau à la fin d'un temps de simulation max automatique, la simulation est relancée avec un temps plus long de 50 %
(4 fois au plus). Un temps de simulation max réglé à la main est conservé : le calcul signale alors une erreur et le
temps doit être augmenté. Une valeur trop grande ne ralentit pas un calcul qui se termine plus tôt.

**Pas de temps de la simulation** (automatique)

La résolution temporelle de l'affectation dynamique : les cellules du réseau sont **longues de « vitesse libre x pas de
temps »**, un tronçon comptant autant de cellules qu'il en tient dans sa longueur (une au moins). Le temps de traversée d'un
tronçon est donc arrondi à un multiple du pas : une erreur d'au plus un demi-pas par tronçon. Un pas plus petit est plus
précis, mais le calcul, la mémoire et les fichiers de résultats croissent comme 1 / pas² (cellules x pas). Le pas
automatique est le plus grand pas « rond » qui

1. vaut au moins 1 s (un pas plus court, c'est à vous de le demander, à la main, 0,1 s au moins) et n'a pas de limite
   supérieure : les pas considérés vont de 1 s à un jour (1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30 secondes, minutes et heures) :
   un pas de 30 minutes convient à des trains à travers un continent ;
2. divise l'intervalle des profils de demande (la demande entre en pas entiers),
3. n'est pas plus long que le temps de traversée des tronçons courts (5e centile des tronçons utilisés ; le plus court est
   donné dans le journal),
4. garde l'erreur d'arrondi moyenne des tronçons (pondérée par leur temps de traversée) sous 5 %.

Si cela fait plus de 20 millions de cellules x pas, il prend les pas plus grands suivants tant qu'ils restent adaptés aux
tronçons courts (l'erreur est alors plus grande : le journal la donne, avec le nombre de cellules et de pas). Les 5 %, les
20 millions et les autres paramètres sont en haut de `engine/time_settings.py`.

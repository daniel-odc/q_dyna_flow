# Répartition de la demande entre les chemins

Avec l'algorithme **Multi-chemins**, la demande de chaque couple OD est répartie entre plusieurs chemins. Le tableau
donne la part (en %) de la demande sur chaque chemin ; les parts doivent totaliser **100 %**.

- Les **x % premiers** de la demande sont affectés au **plus court chemin** du couple OD.
- Les **y % suivants** sont affectés au **2e plus court chemin**, et ainsi de suite.

La colonne *Somme* vérifie le total (verte à 100 %, rouge sinon) ; le bouton **100 %** met les parts à l'échelle
pour totaliser 100 % en gardant leurs proportions. Un calcul demande une somme de 100 %.

Les chemins sont trouvés l'un après l'autre : après l'affectation de chaque part, les tronçons qu'elle charge sont
ralentis avec les courbes vitesse / densité (module *Comportement statique*), si bien que le chemin suivant peut les
éviter. Sans courbes vitesse / densité les vitesses ne changent pas et chaque part prend le même chemin.

*Exemple* : avec 3 chemins, `60 % / 30 % / 10 %` envoie 60 % de la demande sur le plus court chemin, 30 % sur le
suivant et 10 % sur le troisième. Si deux parts finissent sur le même chemin, elles s'additionnent.

*Nombre max de chemins par OD* fixe le nombre de parts (chaque nouveau nombre les remet à parts égales). Les valeurs
se saisissent en pourcentages (`30` est 30 %).

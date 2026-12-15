# Ripartizione della domanda tra i percorsi

Con l'algoritmo **Multi-percorso**, la domanda di ogni coppia OD è ripartita tra più percorsi. La tabella dà la quota
(in %) della domanda su ogni percorso; le quote devono sommare **100 %**.

- Il **primo x %** della domanda è assegnato al **percorso minimo** della coppia OD.
- Il **secondo y %** è assegnato al **2° percorso minimo**, e così via.

La colonna *Somma* controlla il totale (verde al 100 %, rossa altrimenti); il pulsante **100 %** scala le quote a 100 %
mantenendone le proporzioni. Un calcolo richiede una somma di 100 %.

I percorsi sono cercati uno dopo l'altro: dopo l'assegnazione di ogni quota, le tratte che carica sono rallentate con
le curve velocità / densità (modulo *Comportamento statico*), così il percorso minimo successivo può evitarle. Senza
curve velocità / densità le velocità non cambiano e tutte le quote prendono lo stesso percorso.

*Esempio*: con 3 percorsi, `60 % / 30 % / 10 %` manda il 60 % della domanda sul percorso minimo, il 30 % sul successivo
e il 10 % sul terzo. Se due quote finiscono sullo stesso percorso, vengono sommate.

*Numero max di percorsi per OD* imposta il numero di quote (ogni nuovo numero le riporta a quote uguali). I valori si
digitano in percentuale (`30` è 30 %).

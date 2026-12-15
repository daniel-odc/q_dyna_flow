# Scelta del percorso

La scelta del percorso decide quali **percorsi** prende nella rete la domanda di ogni coppia OD. È il primo passo di
ogni calcolo, e il suo risultato è l'**assegnazione statica**: la domanda su ogni tratta, indipendentemente dal
momento. L'assegnazione dinamica muove poi le persone o i veicoli lungo questi percorsi nel tempo.

## Algoritmi

- **Percorso minimo**: tutta la domanda di una coppia OD prende il suo percorso minimo.
  - *per tempo di viaggio* (predefinito): il percorso più veloce, con le velocità libere delle tratte;
  - *per distanza*: il percorso più corto in lunghezza, qualunque siano le velocità.

  Semplice e veloce: un buon punto di partenza, e sufficiente quando la rete non ha veri percorsi alternativi.
- **Multi-percorso**: la domanda di una coppia OD è ripartita tra più percorsi. La prima quota va sul percorso minimo,
  la seconda sul successivo più breve, e così via (vedere il pulsante di guida accanto alla tabella). I percorsi evitano
  le tratte già caricate quando sono definite curve velocità / densità di *Comportamento statico*.
- **Equilibrio** (in grigio: non ancora implementato): la domanda ripartita tra i percorsi di una coppia OD in modo che
  nessuno sia più veloce degli altri, tenendo conto della congestione creata dalla domanda stessa.

## Da sapere

- Le coppie OD **senza percorso** (nodi OD non collegati alla rete) e la domanda da un nodo **verso se stesso** non sono
  assegnate: un avviso nella console dei messaggi ne dà il numero e le persone non assegnate, e il calcolo continua con
  le altre coppie.
- I **percorsi manuali** (modulo avanzato *Percorsi*) sostituiscono i percorsi della loro coppia OD, qualunque sia
  l'algoritmo.
- I parametri sono salvati con ogni scenario: quando si eseguono più scenari, ognuno usa i propri.

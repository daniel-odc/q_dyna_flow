# Profili OD

> **Solo assegnazione dinamica.** I profili OD sono usati dall'assegnazione dinamica, non dall'assegnazione statica
> (scelta del percorso e volumi statici). Se si eseguono solo assegnazioni statiche, si possono ignorare questa scheda
> e la scheda *Profili*.

Ogni cella dà il **profilo di partenza** seguito dalla domanda di una coppia OD (origine nelle righe, destinazione
nelle colonne): l'ID di un profilo della scheda *Profili*, cioè come la domanda della coppia è distribuita nel tempo.

- **0** (predefinito): il profilo al più presto, tutta la domanda della coppia parte appena può (all'inizio).
- **1, 2...**: i profili aggiunti nella scheda *Profili*. Un ID non definito lì è mostrato in rosso.

Sotto la tabella, gli avvisi: profili usati qui ma non definiti nella scheda *Profili* (rosso), profili definiti lì ma
non seguiti da nessuna coppia OD (arancione).

La tabella ha sempre la forma della matrice OD: righe e colonne sono aggiunte o rimosse con quelle della matrice
(nuove coppie OD: profilo 0). Quando i profili sono spostati o eliminati nella scheda *Profili*, gli ID delle celle li
seguono.

## Modifica

- Digitare un ID di profilo in una cella (vuoto: 0).
- *Ctrl+C* copia le celle selezionate (per incollarle in un foglio di calcolo); *Ctrl+V* incolla dalla cella attuale un
  blocco copiato da un foglio di calcolo; *Canc* porta a 0 le celle selezionate.
- **Clic destro sull'intestazione di un'origine (riga) o di una destinazione (colonna)** > *Applica profilo a tutte le
  destinazioni...* (origini per una colonna): scegliere un profilo nell'elenco, viene impostato su tutta la riga
  (colonna), anche sulle coppie OD non mostrate quando la tabella è una parte di una matrice grande.
- **Ripristina i profili OD precedenti**: i profili OD come salvati prima dell'ultima modifica, una modifica indietro
  per clic (le ultime 10 modifiche della sessione).

Per una matrice grande, la tabella mostra una finestra delle prime 100 origini x 100 destinazioni (id OD crescenti); le
caselle di ricerca *Origini* e *Destinazioni* funzionano come nella scheda *Matrice OD* (un id OD, o id e intervalli,
poi *Mostra*).

Il profilo dei percorsi forzati (scheda Percorsi) di una coppia OD segue il suo profilo OD: cambiare il profilo OD di
una coppia cambia il profilo dei suoi percorsi forzati.

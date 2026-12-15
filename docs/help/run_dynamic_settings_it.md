# Impostazioni avanzate dell'assegnazione dinamica

I valori abituali vanno bene per la maggior parte degli scenari: modificarli solo per uno studio particolare.

- **Livelli di servizio da A a F**: le densità superiori dei livelli di servizio da A a F, separate da virgole (oltre
  F: Q), nell'unità di densità del tipo di scenario. Servono solo a colorare i risultati (scheda *Risultati*) e a dare
  le quote di persone x tempo per livello nel riepilogo.
- **Bloccata dopo (passi)**: numero di passi senza alcun movimento dopo il quale la rete è considerata bloccata (per
  esempio due flussi opposti bloccati in una tratta): il calcolo si ferma con la rete bloccata.
- **Velocità e flussi in funzione della densità**: la velocità e il flusso delle tratte dipendono dalla densità, con le
  curve flusso / densità del modulo *Comportamento dinamico*. Non spuntato: velocità e flusso costanti. Richiede almeno
  una curva.
- **Leviga i profili di domanda**: la domanda varia linearmente all'interno di ogni intervallo dei profili. Non
  spuntato: è costante all'interno di ogni intervallo.
- **Profili dati come arrivi**: i profili danno gli arrivi alle destinazioni: ogni percorso parte prima del suo tempo
  di percorrenza. È la stessa opzione di *Arrivi* nella scheda *Profili*.
- **Lunghezza del veicolo** (scenari auto): lunghezza media di un veicolo in coda, distanza inclusa: la densità massima
  di una tratta è un veicolo per corsia ogni questa lunghezza.

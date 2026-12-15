# Comportamento dinamico: curve flusso / densità

Con *Velocità e flussi in funzione della densità* spuntato (scheda Calcolo, parametri dinamici), la velocità e il
flusso di ogni cella dell'assegnazione dinamica sono moltiplicati a ogni passo temporale per un **fattore** letto in
queste curve, una per tipo di tratta. Il fattore dipende da

- la **densità** della cella (righe, nell'unità di densità del tipo di scenario), e
- la quota di **flusso opposto** nella cella (colonne): le persone (veicoli) della cella che vanno nel senso opposto,
  in %. 0 % significa che tutti vanno nello stesso senso; 50 % significa tante persone in ogni senso (i due flussi si
  rallentano al massimo); 100 % è una cella in cui nessuno va nel senso considerato. Internamente, i file contengono la
  quota del senso (da 0 a 1): la quota di flusso opposto è `100 x (1 - quota)`.

Senza curva, un tipo di tratta mantiene velocità e flusso costanti.

**Auto**: gli archi sono a senso unico, quindi non c'è flusso opposto tra auto e il fattore dipende solo dalla
densità. La scheda somiglia allora a quella statica: una curva e una colonna per tipo di strada (`flow_density.csv`
della cartella dello scenario), senza pulsanti di opzione.

## Pulsanti

- **Predefinite**: sostituisce le curve di tutti i tipi di tratta con quelle del modello del tipo di scenario
  (`templates/curves/<type>/dynamic`).
- **Importa...**: sostituisce le curve con file csv (più file insieme): il formato `flow_density_type_<type>.csv`, le
  densità nella prima colonna e le quote del senso nella prima riga; il tipo di tratta è il numero che segue `type_`
  nel nome del file, altrimenti il tipo mostrato.
- **Esporta...**: salva la curva del tipo di tratta mostrato come file csv.
- **Tipo di tratta**: un pulsante di opzione per tipo di tratta della rete o delle curve; la curva mostrata è quella
  selezionata (un tipo senza curva è in grigio: caricarla con *Predefinite* o *Importa*). Le curve si caricano solo con
  questi pulsanti: la tabella non ha pulsanti per aggiungere o rimuovere una curva, una riga o una colonna.

Un avviso mostra i tipi di tratta della rete che non hanno curva.

## Grafico e tabella

Il grafico disegna, per il tipo di tratta mostrato, una curva per quota di flusso opposto, colorata dal giallo (0 %,
un solo senso) al viola scuro (il flusso opposto maggiore): il fattore (Y) in funzione della densità (X). La tabella
contiene i valori; si possono modificare, e copiare (Ctrl+C) e incollare (Ctrl+V) da o verso un foglio di calcolo (le
etichette e il numero di righe e colonne non si possono cambiare). Un clic sulla prima cella seleziona tutta la
tabella. Le curve sono lineari tra le righe e le colonne, e costanti oltre.

## Auto

I modelli per le auto sono il diagramma triangolare di Newell e Daganzo (alternativa: Greenshields); le formule e le
fonti sono in `docs/model.md` (*Cars: density curves*, in inglese).

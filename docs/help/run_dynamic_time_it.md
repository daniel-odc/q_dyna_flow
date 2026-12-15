# Passo temporale della simulazione e tempo massimo di simulazione

Si trovano in cima alle *Impostazioni avanzate dell'assegnazione dinamica* (pulsante *Impostazioni* del riquadro *Parametri
dinamici*). Ciascuno è calcolato a ogni calcolo dinamico (*Automatico*, spuntato per impostazione predefinita) o
impostato a mano (togliere la spunta ad *Automatico*); il pulsante *Predefinito* accanto a ciascuno (frecce circolari)
calcola subito il valore predefinito, a partire dai percorsi e dai profili, e rimette la spunta ad *Automatico*. I valori
mostrati sono quelli dell'ultimo calcolo, o quelli appena calcolati. Sono scritti `H:mm:ss` (`H:mm:ss.zzz` per il passo
temporale), le ore senza limite.

**Tempo massimo di simulazione** (automatico)

Prima sono calcolati i percorsi, poi

> tempo massimo di simulazione = (**sgombero** + **percorrenza** + **ingressi**) x **coefficiente**

* *sgombero*: il tempo di sgombero statico più lungo delle tratte (persone assegnate a una tratta / il suo flusso
  massimo);
* *percorrenza*: il tempo di percorrenza più lungo di un percorso a velocità libera, connettori esclusi;
* *ingressi*: la fine dell'ultimo intervallo dei profili di domanda usati dai percorsi con domanda (quando i profili
  sono arrivi, più la differenza tra il tempo di percorrenza più lungo e quello più corto);
* *coefficiente*: 1,5 per impostazione predefinita (impostazioni avanzate), margine per la congestione che i tre tempi
  non vedono.

La simulazione si ferma appena la rete è vuota (il *tempo di sgombero* dei risultati). Se ci sono ancora persone nella
rete alla fine di un tempo massimo di simulazione automatico, la simulazione viene rieseguita con un tempo più lungo del
50 % (al massimo 4 volte). Un tempo massimo di simulazione impostato a mano viene mantenuto: il calcolo segnala allora
un errore e occorre aumentare il tempo. Un valore troppo grande non rallenta un calcolo che termina prima.

**Passo temporale della simulazione** (automatico)

La risoluzione temporale dell'assegnazione dinamica: le celle della rete sono lunghe **"velocità libera x passo
temporale"**, e una tratta contiene tante celle quante ne entrano nella sua lunghezza (almeno una). Il tempo per
percorrere una tratta è quindi arrotondato a un multiplo del passo: un errore fino a mezzo passo per tratta. Un passo
più piccolo è più preciso, ma il calcolo, la memoria e i file dei risultati crescono come 1 / passo² (celle x passi).
Il passo automatico è il passo "tondo" più grande che

1. è di almeno 1 s (un passo più corto va chiesto a mano, almeno 0,1 s) e non ha limite superiore: i passi considerati
   vanno da 1 s a un giorno (1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30 secondi, minuti e ore): un passo temporale di 30
   minuti va bene per treni che attraversano un continente;
2. divide l'intervallo dei profili di domanda (la domanda entra a passi interi),
3. non è più lungo del tempo per percorrere le tratte corte (il 5° percentile delle tratte usate; la più corta è
   indicata nel registro),
4. mantiene l'errore medio di arrotondamento delle tratte (pesato sul loro tempo di percorrenza) sotto il 5 %;

se questo dà più di 20 milioni di celle x passi, prende i passi successivi più grandi finché vanno ancora bene per le
tratte corte (l'errore è allora maggiore: il registro lo indica, con il numero di celle e di passi). Il 5 %, i 20
milioni e gli altri parametri sono all'inizio di `engine/time_settings.py`.

# Paso de tiempo de la simulación y tiempo máximo de simulación

Están arriba de los *Parámetros avanzados de la asignación dinámica* (botón *Configuración* del recuadro *Parámetros
dinámicos*). Cada uno se calcula en cada cálculo dinámico (*Automático*, marcado por defecto) o se fija a mano (desmarque
*Automático*); el botón *Por defecto* junto a cada uno (flechas circulares) calcula ahora el valor por defecto, a partir
de las rutas y los perfiles, y vuelve a marcar *Automático*. Los valores mostrados son los del último cálculo, o los
recién calculados. Se escriben `H:mm:ss` (`H:mm:ss.zzz` para el paso de tiempo), las horas sin límite.

**Tiempo máximo de simulación** (automático)

Primero se calculan las rutas, luego

> tiempo máximo de simulación = (**evacuación** + **recorrido** + **entradas**) x **coeficiente**

* *evacuación*: el mayor tiempo de evacuación estático de los tramos (personas asignadas a un tramo / su caudal
  máximo);
* *recorrido*: el mayor tiempo de recorrido de un camino a velocidad libre, sin los conectores;
* *entradas*: el final del último intervalo de los perfiles de demanda usados por los caminos con demanda (cuando los
  perfiles son llegadas, más la diferencia entre el mayor y el menor tiempo de recorrido);
* *coeficiente*: 1,5 por defecto (parámetros avanzados), margen para la congestión que los tres tiempos no ven.

La simulación se detiene en cuanto la red está vacía (el *tiempo de evacuación* de los resultados). Si aún hay personas
en la red al final de un tiempo máximo de simulación automático, la simulación se vuelve a ejecutar con un tiempo un
50 % más largo (4 veces como máximo). Un tiempo máximo de simulación fijado a mano se conserva: el cálculo indica
entonces un error y hay que aumentar el tiempo. Un valor demasiado grande no ralentiza un cálculo que termina antes.

**Paso de tiempo de la simulación** (automático)

La resolución temporal de la asignación dinámica: las celdas de la red miden **"velocidad libre x paso de tiempo"**, y
un tramo contiene tantas celdas como caben en su longitud (al menos una). El tiempo para recorrer un tramo se redondea
por tanto a un múltiplo del paso: un error de hasta medio paso por tramo. Un paso menor es más preciso, pero el
cálculo, la memoria y los archivos de resultados crecen como 1 / paso² (celdas x pasos). El paso automático es el mayor
paso "redondo" que

1. es de al menos 1 s (un paso más corto lo pide usted, a mano, 0,1 s como mínimo) y no tiene límite superior: los
   pasos considerados van de 1 s a un día (1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30 segundos, minutos y horas): un paso de
   tiempo de 30 minutos sirve para trenes a través de un continente;
2. divide el intervalo de los perfiles de demanda (la demanda entra en pasos enteros),
3. no es más largo que el tiempo para recorrer los tramos cortos (el percentil 5 de los tramos usados; el más corto se
   muestra en el registro),
4. mantiene el error medio de redondeo de los tramos (ponderado por su tiempo de recorrido) por debajo del 5 %;

si eso da más de 20 millones de celdas x pasos, toma los pasos mayores siguientes mientras sigan sirviendo para los
tramos cortos (el error es entonces mayor: el registro lo indica, con el número de celdas y de pasos). El 5 %, los
20 millones y los demás parámetros están al principio de `engine/time_settings.py`.

# Resultados dinámicos

La asignación dinámica simula las personas (o vehículos) que avanzan por sus caminos a lo largo del tiempo, por celda
(un tramo se corta en celdas de longitud "velocidad libre x paso de tiempo"). Sus resultados los escribe *Calcular
dinámico* (pestaña Cálculo). Cada botón de opción carga la capa de celdas del escenario seleccionado en la lista de
escenarios (si aún no está en el mapa), le aplica su estilo y la muestra sola entre las capas de resultados; las
celdas se etiquetan con su valor por debajo de la escala fijada en la configuración de la simbología (la misma escala
que las etiquetas de la pestaña Red).

## Agregado

Un valor por celda para toda la simulación, etiquetado **por tramo**: la etiqueta de un tramo es el mayor valor de sus
celdas (así se muestra aunque las celdas sean demasiado pequeñas para llevar una etiqueta). Las densidades se
etiquetan con un decimal, los demás indicadores con unidades:

- **Densidad máx.**: la mayor densidad que alcanzó la celda. Coloreada por nivel de servicio (A a F, luego Q); las
  densidades superiores de los niveles se fijan en los parámetros dinámicos de la pestaña Cálculo.
- **Cola máx.**: el mayor número de personas (vehículos) que no pudieron salir de la celda en un paso.
- **Densidad en hora punta**: la densidad de la celda cuando la red contiene el mayor número de personas, mismos
  colores que la densidad máxima.
- **Caudal máx.** (**Capacidad máx.** para un escenario de coches): el mayor flujo que sale de la celda, ambos
  sentidos.
- **Tiempo de evacuación**: el tiempo del último paso con personas en la celda.

## Animado

**Vídeo**: la densidad de las celdas en cada paso de tiempo en el mapa (colores de nivel de servicio, sin los
conectores). Los controles están centrados; el cursor que hay debajo sigue los pasos de tiempo y se puede mover para
elegir uno (su hora se muestra a su derecha).

- **Reproducir**: el mapa muestra la evolución de la densidad en el tiempo, un nuevo paso de tiempo cada 1 /
  *velocidad del vídeo* segundos (los pasos de tiempo por segundo fijados en la configuración del vídeo, el botón de
  engranaje a la derecha), y el tiempo de simulación (HH:MM:SS) arriba a la derecha del mapa. El botón se convierte en
  **Parar**, que detiene el vídeo donde está; el vídeo vuelve a empezar desde el principio si había llegado al final.
- **Anterior** / **siguiente**: la densidad en el paso de tiempo anterior / siguiente. **Reiniciar**: el primer paso
  de tiempo.
- **Puntos** (una casilla de la configuración del vídeo, guardada en el escenario, marcada para un nuevo escenario):
  puntos que se mueven a lo largo de los enlaces, junto a los colores de densidad, a la derecha del sentido del flujo
  (una segunda línea del otro lado donde también hay personas en sentido contrario, peatones). Los puntos van rápido
  donde el flujo es libre (nivel de servicio A) y casi se detienen en un atasco (F, Q). Son esquemáticos: no son las
  personas ni los vehículos, y su velocidad es en pantalla (la misma a cualquier escala), no en metros por segundo.
  Puntos y colores no necesitan más que la tabla dinámica; con puntos, un modelo grande se dibuja más despacio
  (unos 0,1 s más por cada 20 000 celdas visibles: haga zoom para reproducirlo más rápido).
- **Configuración** (engranaje), guardada en el escenario: la *velocidad del vídeo*, la *hora de inicio* (la etiqueta
  de tiempo muestra el tiempo de simulación a partir de ella: con una hora de inicio 08:00:00 y un paso de tiempo de
  1 s, la etiqueta muestra 08:00:00, 08:00:01...), la *posición* de la etiqueta de tiempo en el mapa (arriba a la
  derecha, derecha, abajo a la derecha, abajo, abajo a la izquierda, izquierda, arriba a la izquierda, arriba) y los
  *Puntos* (arriba). **Borrar** (pincel): quita del mapa la etiqueta de tiempo y las señales de stop (también se
  quitan al cerrar el complemento).
- Elegir un resultado de la pestaña *Agregado*, o de los resultados estáticos, reemplaza el vídeo en el mapa.

**Series temporales**: los resultados de las celdas **seleccionadas en el mapa** (selecciónelas en la capa del vídeo o
en un resultado agregado) a lo largo de la simulación. Marque los resultados a la izquierda (densidad, población en
cada sentido, cola, caudal, velocidad); con resultados de unidades diferentes hay dos ejes Y (la primera unidad a la
izquierda, las demás a la derecha). El eje del tiempo muestra MM:SS, o HH:MM:SS si la simulación dura más de una
hora. Una celda se nombra en la leyenda por su nombre (el nombre de su tramo), si no por su id. Se representan como
máximo 12 celdas.

## Advertencias

- *Las entradas cambiaron después de este cálculo*: un archivo del escenario o una de sus capas se modificó después de
  escribir los resultados. Se siguen mostrando, pero puede que no correspondan a las entradas actuales: vuelva a
  ejecutar el escenario.
- *La red está bloqueada por flujos opuestos*: nadie podía moverse ya (personas que se cruzaban en sentidos opuestos
  en un tramo se bloquearon entre sí): la simulación se detuvo, los tiempos de evacuación no son válidos. El mensaje
  (cuadro de mensaje, consola, advertencias de la pestaña Resultados) da la hora de parada, los **tramos bloqueados**
  (su `fid` en la capa de red: las celdas donde ambos sentidos están ocupados cuando la simulación se detiene) y los
  **pares OD** de las personas atascadas allí, con su número. El `fid` no se puede editar en la capa de red cargada
  por el complemento. En un escenario de coches los enlaces son de sentido único, así que no hay flujos opuestos: el
  mensaje dice *La red está bloqueada* (vehículos que se bloquean entre sí), los tramos bloqueados son las celdas
  llenas de vehículos (90 % de su población máxima o más) y los pares OD son los de los vehículos atascados allí.
- *Falló el último cálculo*: por ejemplo, el tiempo de simulación era demasiado corto (aún había personas en la red al
  llegar al tiempo máximo de simulación: auméntelo, pestaña Cálculo). Los resultados mostrados son los del cálculo
  anterior.

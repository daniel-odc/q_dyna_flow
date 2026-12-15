# Cálculo

Un escenario se ejecuta en dos pasos: la **asignación estática** (elección de ruta: los caminos de los pares OD y la
demanda en cada tramo, sobre toda la demanda) y, opcionalmente, la **asignación dinámica** (la simulación de las
personas o vehículos que avanzan por esos caminos a lo largo del tiempo, con los perfiles de demanda). Los parámetros
de cada paso se fijan en su propio recuadro, para el escenario actual.

## Parámetros estáticos

**Algoritmo de elección de ruta**

- **Camino más corto**: toda la demanda de un par OD toma su camino más corto, **por tiempo de viaje** (por defecto, a
  velocidades libres) o **por distancia**.
- **Multicamino**: la demanda de un par OD se reparte entre varios caminos, en las proporciones dadas en la tabla (ver
  el botón de ayuda junto a ella): la primera proporción en el camino más corto, la segunda en el siguiente, y así
  sucesivamente. *Número máx. de caminos por OD* fija el número de proporciones (la tabla sigue lo que escribe); la
  columna *Suma* está en verde al 100 %, en rojo si no, y el botón *100 %* escala las proporciones a 100 % conservando
  sus relaciones.
- **Equilibrio**: la demanda repartida entre los caminos de modo que ninguno sea más rápido que los demás (*número
  máx. de caminos por OD*). **Aún no implementado**: en gris, no se puede seleccionar.

El botón de ayuda de la fila explica la elección de ruta.

**Guardar archivo de rutas**: marcado (por defecto), el cálculo escribe las rutas de los pares OD (una línea por
camino), que el resultado *Rutas* de la pestaña Resultados muestra en el mapa. Por encima de 10 000 rutas el archivo es
una tabla sin geometría (mucho más ligera: un modelo grande tiene millones de rutas), y las rutas no se pueden mostrar
en el mapa. Sin marcar, no se escribe ningún archivo de rutas y el resultado *Rutas* queda desactivado.

Los caminos forzados por puntos en el módulo *Rutas* (avanzado) reemplazan los caminos de su par OD, sea cual sea el
algoritmo.

## Parámetros dinámicos

- **Paso de tiempo de la simulación** y **Tiempo máximo de simulación**: ver el botón de ayuda del recuadro.
- **Configuración...**: parámetros avanzados de la asignación dinámica:
  - *Niveles de servicio A a F*: las densidades superiores de los niveles de servicio (más allá de F: Q), usadas para
    colorear los resultados;
  - *Bloqueado tras (pasos)*: la simulación se detiene, considerando la red bloqueada, tras este número de pasos sin
    ningún movimiento;
  - *Velocidades y caudales según la densidad*: aplica las curvas caudal / densidad (módulo *Comportamiento dinámico*)
    en lugar de velocidades y caudales constantes;
  - *Suavizar los perfiles de demanda*: la demanda varía de forma lineal dentro de cada intervalo de los perfiles en
    lugar de ser constante;
  - *Perfiles dados como llegadas*: los perfiles dan las llegadas a los destinos: cada camino sale antes según su
    tiempo de recorrido (también se fija en la pestaña *Perfiles*);
  - *Longitud del vehículo* (coches): longitud media de un vehículo en una cola, que da la densidad máxima de los
    tramos.

Los perfiles de demanda solo los usa la asignación dinámica (pestañas *Perfiles* y *Perfiles OD*).

## Ejecución

- **¿Ejecutar varios escenarios?** marcado: la lista de escenarios muestra una casilla por escenario, y los botones
  ejecutan los escenarios marcados uno tras otro (si no, el escenario actual).
- **Calcular estático**: la elección de ruta y la asignación estática; los resultados son las capas de asignación
  estática (total y por sentido) y las rutas.
- **Calcular dinámico**: la asignación estática y luego la asignación dinámica (no hay resultados dinámicos sin
  estáticos); los resultados son las capas de asignación estática, la capa de celdas, que se puede animar con el
  controlador temporal de QGIS, y las series temporales. No disponible (en gris) para un escenario con más de 1000
  pares OD con demanda (`DYNAMIC_MAX_OD`): este límite es temporal.

Cada escenario se ejecuta con **sus propios parámetros** (los guardados en su `scenario.json`), no con los mostrados
para el escenario actual. La barra de progreso sigue los escenarios; **Cancelar** se detiene después del escenario en
curso. Los parámetros de cada cálculo y sus mensajes se escriben en la consola de registro (botón para vaciarla); la
pestaña Cálculo sigue visible: abra la pestaña *Resultados* para ver los resultados.

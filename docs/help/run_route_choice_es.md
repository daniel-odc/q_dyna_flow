# Elección de ruta

La elección de ruta decide qué **caminos** toma por la red la demanda de cada par OD. Es el primer paso de todo
cálculo, y su resultado es la **asignación estática**: la demanda en cada tramo, sin importar el momento. La asignación
dinámica mueve luego a las personas o vehículos por esos caminos a lo largo del tiempo.

## Algoritmos

- **Camino más corto**: toda la demanda de un par OD toma su camino más corto.
  - *por tiempo de viaje* (por defecto): el camino más rápido, con las velocidades libres de los tramos;
  - *por distancia*: el camino más corto en longitud, sean cuales sean las velocidades.

  Sencillo y rápido: un buen punto de partida, y suficiente cuando la red no tiene verdaderas rutas alternativas.
- **Multicamino**: la demanda de un par OD se reparte entre varios caminos. La primera proporción va por el camino más
  corto, la segunda por el siguiente más corto, y así sucesivamente (ver el botón de ayuda junto a la tabla). Los
  caminos evitan los tramos ya cargados cuando hay curvas velocidad / densidad de *Comportamiento estático* definidas.
- **Equilibrio** (en gris: aún no implementado): la demanda repartida entre los caminos de un par OD de modo que ninguno
  sea más rápido que los demás, teniendo en cuenta la congestión que crea la propia demanda.

## Bueno saber

- Los pares OD **sin ruta** (nodos OD no conectados a la red) y la demanda de un nodo **a sí mismo** no se asignan:
  una advertencia en la consola de registro da su número y las personas no asignadas, y el cálculo continúa con los
  demás pares.
- Los **caminos manuales** (módulo avanzado *Rutas*) reemplazan los caminos de su par OD, sea cual sea el algoritmo.
- Los parámetros se guardan con cada escenario: al ejecutar varios escenarios, cada uno usa los suyos.

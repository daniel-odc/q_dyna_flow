# Rutas

La pestaña muestra el **algoritmo de elección de ruta** del escenario (fijado en la pestaña Cálculo) y tiene dos
recuadros: las rutas que encontró el algoritmo (*Rutas actuales*) y los caminos que usted fuerza por puntos (*Rutas
forzadas*).

## Rutas actuales

**Calcular rutas** ejecuta la elección de ruta (lo mismo que el primer paso de un cálculo) y lista los caminos: origen,
destino, personas, proporción, perfil, longitud y tiempo de viaje. Busque el **origen** y el **destino** de un par OD
(escriba para buscar), recorra los pares OD uno a uno con los botones **anterior / siguiente**, o seleccione una fila
de la tabla: las rutas del par se dibujan en el mapa (líneas rojas con una punta de flecha en el destino, etiquetadas
con las personas que toman cada camino; el zoom se conserva cuando están todas a la vista, si no el mapa se desplaza
hacia ellas). Los botones anterior / siguiente están en gris hasta que se calculan las rutas. Es el mismo componente
que en el resultado *Rutas* de la pestaña Resultados.

## Rutas forzadas

Un camino forzado va de un origen a un destino **pasando por puntos intermedios** (cada uno llevado al nodo más
cercano de la red, y los tramos entre ellos son caminos más cortos a velocidad libre). Los caminos forzados de un par
OD **reemplazan** los caminos del algoritmo para ese par.

- **Añadir** / **quitar** un camino; **anterior** / **siguiente** muestran los caminos forzados uno a uno en el mapa: el
  nodo de origen (verde), el nodo de destino (rojo), los puntos intermedios (azul) con su orden como etiqueta, y la
  ruta que sigue el camino (línea naranja discontinua). Los estilos son `styles/manual_path.qml` (puntos) y
  `styles/manual_route.qml` (ruta): se pueden cambiar.
- La primera columna de la tabla es el **número del camino**: haga clic para seleccionar la fila y mostrar el camino en
  el mapa, con las demás rutas forzadas de su par OD (50 % de transparencia), el camino más corto para la proporción
  que falta cuando el par se completa (ver las advertencias), y la proporción de cada ruta como etiqueta.
- **Origen** y **destino**: ids OD. **Demanda**: la demanda completa del par OD (100 %) de la matriz OD, no editable;
  haga clic derecho y elija *Actualizar la demanda* para editarla una vez, lo que actualiza la matriz OD.
  **Proporción**: la parte de la demanda del par OD que toma este camino (`70%`). **Perfil**: el perfil de demanda,
  elegido entre los perfiles del escenario. **Puntos intermedios**: `lat, lng; lat, lng` (WGS84, los puntos se
  conservan en el SRC de la red).
- **Clic derecho** en la celda de origen o de destino, luego *Elegir en el mapa*: haga clic en el nodo OD en el mapa.
  Clic derecho en la celda de los puntos intermedios, luego:
  - *Elegir en el mapa*: haga clic en los puntos intermedios en el mapa, uno tras otro (clic derecho: terminar, Esc:
    detener);
  - *Eliminar los puntos intermedios*;
  - *Reordenar los puntos intermedios*: se muestra el camino, luego haga clic en sus puntos intermedios en el mapa en
    su nuevo orden (clic derecho: aplicar con los puntos no pulsados después de los demás, Esc: cancelar).

### Advertencias

- Cuando las proporciones de los caminos forzados de un par OD **no suman 100 %**, un recuadro de advertencia lo
  indica. Si la suma es inferior a 100 %, marque **Completar la proporción con el camino más corto**: la proporción que
  falta toma entonces la(s) ruta(s) devuelta(s) por el algoritmo para ese par (en las proporciones de sus propias
  partes). Si no, la demanda del par no se asigna por completo.
- Cuando no existe ninguna ruta con los puntos intermedios de un camino (o un id OD no es un nodo OD), un recuadro de
  advertencia nombra el camino.
- Cuando los puntos intermedios hacen que un camino **vuelva a pasar por un tramo** (un cambio de sentido: la
  simulación no permite que un camino pase dos veces por el mismo tramo), un recuadro de advertencia nombra el camino
  y el/los tramo(s) por su fid, y aparece un cuadro de mensaje cuando lo provoca un punto intermedio elegido en el
  mapa.

La pestaña Cálculo, *Parámetros estáticos*, tiene una casilla **Usar las rutas forzadas** cuando hay caminos forzados:
marcada (por defecto), la asignación los usa; sin marcar, solo el algoritmo.

Los caminos forzados se guardan con el escenario (`manual_paths.csv`, con la columna `complete`).

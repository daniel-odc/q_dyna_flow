# Resultados estáticos

La asignación estática (elección de ruta) pone toda la demanda de cada par OD en su(s) camino(s), sin tiempo: muestra
**adónde van las personas**, no cuándo. Sus resultados los escribe *Calcular estático* o *Calcular dinámico* (pestaña
Cálculo). Cada botón de opción carga la capa del escenario seleccionado en la lista de escenarios (si aún no está en
el mapa), le aplica su estilo y la muestra sola entre las capas de resultados; los tramos se etiquetan con su valor por
debajo de la escala fijada en la configuración de la simbología (la misma escala que las etiquetas de la pestaña Red).

## Resultados

- **Asignación estática**: las personas asignadas a cada tramo por la elección de ruta, ambos sentidos juntos (campo
  `static`).
- **Estática por sentido**: las personas asignadas a cada tramo en cada sentido, dibujadas a cada lado del tramo
  (campos `static_d1`, en el sentido de digitalización del tramo, y `static_d2`, el opuesto). Un sentido que nadie
  toma no se dibuja.
- **Tiempo de evacuación estático**: el tiempo necesario para evacuar a las personas asignadas a un tramo a su caudal
  máximo (campo `static_clearance_time`, en segundos): `personas / (caudal x anchura)`. Se usa el caudal de doble
  sentido cuando el sentido minoritario lleva más del 2 % de las personas. Los conectores no tienen. Es un límite
  inferior del tiempo que el tramo tarda en la simulación (sin colas, sin interacción entre los tramos).

## Rutas

Disponible si el cálculo guardó las rutas (*Guardar archivo de rutas* marcado en la pestaña Cálculo) y hay como máximo
10 000 (por encima, el archivo de rutas no tiene geometría).

El botón de opción **Rutas** muestra el recuadro de abajo y reemplaza los demás resultados en el mapa (elegir otro
resultado oculta las rutas). Muestra los caminos de un par OD, conservando el zoom del mapa cuando están todos a la
vista (si no, el mapa se desplaza hacia ellos): líneas rojas con una punta de flecha al final (el destino), cada una
etiquetada con las personas que la toman (la demanda del par OD por la proporción del camino).

- Escriba en los cuadros **Origen** y **Destino** para buscarlos (elegir un origen lista sus destinos y muestra el
  primero).
- Los botones **anterior** y **siguiente** recorren los pares OD uno a uno (el primero sigue al último).

El texto bajo los cuadros da la posición del par en la lista, sus personas y su número de caminos.

## Advertencias

- *Las entradas cambiaron después de este cálculo*: un archivo del escenario (matriz OD, perfiles, curvas,
  configuración...) o una de sus capas se modificó después de escribir los resultados. Se siguen mostrando, pero puede
  que no correspondan a las entradas actuales: vuelva a ejecutar el escenario.
- Pares OD sin ruta, o de un nodo a sí mismo: sus personas **no se asignan**, los pares se listan.
- *Falló el último cálculo*: los resultados mostrados son los del cálculo anterior.

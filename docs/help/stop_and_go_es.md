# Stop and go

Stop and go cierra y abre enlaces por ciclos, por ejemplo para simular semáforos o puertas que dejan pasar a las
personas por turnos.

## 1. Id de stop and go

Seleccione enlaces de la capa de red del escenario en el mapa, escriba un id y haga clic en **Asignar el id a los
enlaces seleccionados**. El id se escribe en el campo `stop_and_go_id` de la capa de red (el campo se añade si no
existe). Los enlaces con el mismo id se cierran y se abren juntos. Marque la casilla del ojo (*Mostrar los tramos stop
and go*) para verlos en el mapa: un círculo en el centro de cada tramo con su id (`styles/stop_and_go.qml`). Los
círculos e ids de los enlaces de un ciclo tienen el mismo color, que se muestra junto al nombre del ciclo en la tabla.

## 2. Ciclos

Un ciclo tiene una **unidad** (segundos por defecto, o minutos: cómo se muestran sus tiempos), un **nombre**, una
**hora de inicio**, una **duración** (en la unidad) y una **hora de fin** (vacía: hasta el final de la simulación). Se
repite cada duración, desde su hora de inicio hasta su hora de fin. Haga clic en el botón **+** para añadirlo. La tabla
de ciclos es editable (doble clic en una celda; la unidad es una lista) y un clic derecho en una fila ofrece *Quitar ciclo* (con su fasaje).

## 3. Gestión del stop and go

Elija un ciclo y un id de stop and go (*Enlace*), luego haga clic en el botón **+** (*Añadir enlaces al ciclo*):
aparece una fila en la tabla de fasaje, con un eje de tiempo en la unidad del ciclo (marcas principales cada 10
unidades). En cada fila el rectángulo **verde** es el tiempo de paso (los enlaces están abiertos) y la parte **roja** es
el tiempo de parada (cerrados). Mueva el rectángulo verde con el ratón, o arrastre sus bordes, para fijar cuándo
empieza y termina el paso. Haga clic derecho en una fila para cambiar su patrón entre **stop / go / stop** (verde en el
centro) y **go / stop / go** (rojo en el centro), o para quitarla del ciclo.

Se muestra una **advertencia** cuando el plan no es coherente: los enlaces de un id están en varios ciclos que
funcionan al mismo tiempo, o ningún enlace de la red tiene un id del plan.

## Cálculo y animación

En la pestaña Cálculo, *Parámetros dinámicos*, la casilla **Usar el Stop & Go** (visible una vez definido el stop and
go) aplica los ciclos a la asignación dinámica; sin marcar, se ignoran. En la animación de los resultados (pestaña
*Animado*) se muestra una **señal de stop** en el centro de cada tramo cerrado, que desaparece mientras está abierto
(tiempo de paso).

Las reglas antiguas por nombre de tramo (de versiones anteriores) se siguen aplicando; la pestaña avisa de ellas y
puede quitarlas.

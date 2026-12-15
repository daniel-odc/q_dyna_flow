# Guía del usuario de QDynaFlow

*[English](user_guide.md) · [Français](user_guide_fr.md) · [Italiano](user_guide_it.md) ·
[Português (Brasil)](user_guide_pt.md)*

# Introducción

`QDynaFlow` es una herramienta de simulación estática y dinámica de **flujos de peatones y de coches**.

Es una alternativa libre y de código abierto a programas comerciales como
[PTV Visum](https://www.ptvgroup.com/en/products/ptv-visum), [Aimsun](https://www.aimsun.com/),
[Legion](https://www.bentley.com/software/legion/) o [Pathfinder](https://www.thunderheadeng.com/pathfinder). No
pretende sustituir estas herramientas completas y consolidadas: es una opción más sencilla para quienes quieren modelos
ligeros y económicos, cuyas hipótesis y resultados sean fáciles de compartir.

`QDynaFlow` está pensado sobre todo para los peatones, para modelizar movimientos de multitudes:

* en entornos cerrados: edificios, estadios, estaciones de tren...
* en entornos abiertos: parques de atracciones, barrios, zonas turísticas...

No está optimizado para modelos muy grandes, como los modelos estratégicos regionales. También puede modelizar coches,
con algunas diferencias en la edición de la red respecto a los modelos de peatones.

Las entradas son las de las herramientas clásicas de modelización estática:

* una capa de **red**;
* una capa de **nodos OD** (los orígenes y los destinos);
* una **matriz OD**, que da la demanda entre cada par de nodos OD.

La parte dinámica la aportan los **perfiles de demanda**: las salidas (o llegadas) de cada par OD a lo largo del
tiempo.

La herramienta funciona dentro de QGIS para aprovechar sus capacidades de edición y de cartografía. El motor también
se puede usar sin QGIS, con otra interfaz o desde la línea de comandos (véase la [guía del motor](engine_guide.md), en
inglés).

Esta guía contiene:

* una [presentación rápida](#presentación-rápida): un vídeo que muestra cómo crear un proyecto desde cero, construir un
  modelo de peatones y analizar sus resultados;
* las [funciones principales](#funciones-principales) y los [módulos avanzados](#módulos-avanzados) del complemento;
* [cómo funciona realmente](#cómo-funciona-realmente);
* la [configuración](#configuración).

# Presentación rápida

Vea el vídeo de presentación rápida en YouTube (13 min, subtitulado en español):

[![Vídeo de presentación rápida de QDynaFlow](https://img.youtube.com/vi/Psk9GFKJVvI/maxresdefault.jpg)](https://www.youtube.com/watch?v=Psk9GFKJVvI&cc_load_policy=1&cc_lang_pref=es)

En resumen, un modelo se construye en seis pasos, una pestaña cada uno:

1. **Proyecto**: *Proyecto > Nuevo proyecto...*, elija un SRC[^src] y una carpeta vacía.
2. **Escenario**: añada un escenario (peatones o coches) con una capa de red y una capa de nodos OD.
3. **Red**: dibuje o importe los enlaces, rellene sus atributos y luego compruebe la red.
4. **Demanda**: rellene la matriz OD y, para un cálculo dinámico, los perfiles.
5. **Cálculo**: elija el algoritmo de elección de ruta y luego *Calcular estático* o *Calcular dinámico*.
6. **Resultados**: muestre en el mapa la asignación estática, las rutas, los indicadores dinámicos y la animación.

# Funciones principales

*Complementos > QDynaFlow* abre la ventana del complemento:

* los menús arriba;
* la **lista de escenarios** a la izquierda;
* **una pestaña por paso** a la derecha;
* los **mensajes** abajo.

Cada cambio se guarda de inmediato en la carpeta del proyecto: no hay botón *Guardar*.

![La ventana del complemento](images/es/02_scenario.png)

El panel de mensajes (y la pestaña *QDynaFlow* del panel *Mensajes de registro* de QGIS) muestra lo que hacen el
complemento y el motor: capas leídas, celdas pegadas, enlaces actualizados, cálculos iniciados... Las advertencias
aparecen en naranja y los errores en rojo. El botón de escoba, arriba a la derecha, lo vacía.

Las operaciones largas muestran un cuadro de espera; los cálculos muestran una barra de progreso con un botón
*Cancelar*.

## Creación del proyecto

**Proyecto > Nuevo proyecto...** abre un marco en la pestaña Proyecto para elegir:

* el **SRC**: elija un SRC proyectado (en metros). No se puede cambiar después. Por defecto es el SRC del proyecto QGIS
  si es proyectado, si no el SRC oficial del país de la configuración regional de Windows, si no EPSG:3857;
* el **nombre** (por defecto, el nombre de la carpeta);
* una **carpeta vacía**.

**Proyecto > Abrir proyecto...** abre una carpeta que contiene un `project.json`.

La pestaña **Proyecto** muestra:

* el nombre, el cliente y la descripción del estudio (editables);
* la carpeta y el SRC (solo lectura).

![Pestaña Proyecto](images/es/01_project.png)

Un proyecto es una carpeta autónoma que se puede mover o compartir. Los nombres entre [corchetes] son libres:

```
[proyecto]/
    project.json                    nombre, SRC, cliente, descripción, tipos de enlace
    layers/
        [red].gpkg                  capas SIG del proyecto, una capa por GeoPackage
        [nodos_od].gpkg
    scenarios/
        [escenario]/
            scenario.json           tipo, configuración y capas del escenario
            od_matrix.csv           matriz OD (.parquet para matrices grandes), perfiles, curvas, rutas forzadas...
            results/
                [escenario]_sections.parquet   asignación estática por tramo
                [escenario]_routes.parquet     rutas
                [escenario]_cells.parquet      indicadores dinámicos por celda
                [escenario]_dynamic.parquet    cada celda en cada paso de tiempo
                [escenario]_summary.json       indicadores de la red
```

La carpeta de un escenario contiene sus entradas y sus resultados, por lo que se puede copiar entera.

## Escenarios

Un escenario es un conjunto de entradas (red, nodos OD, demanda, parámetros) y sus resultados.

La **lista de escenarios**, a la izquierda, selecciona el escenario que editan las pestañas. Sus botones:

* **añadir** un escenario;
* **copiar** un escenario: sus entradas, no sus resultados;
* **renombrar** un escenario;
* **eliminar** un escenario: se borra su carpeta, resultados incluidos.

Los escenarios se ordenan por nombre hasta que mueva uno con un clic derecho (*Subir*, *Bajar*). Arrastre el separador
para cambiar el tamaño de la lista, u ocúltela con *Ver > Lista de escenarios*.

Al seleccionar un escenario, sus capas de red y de nodos OD se añaden al mapa, en el grupo `QDynaFlow > inputs` del
panel de capas. Conservan su propio estilo si lo tienen; si no, reciben el estilo del complemento.

Cada escenario tiene un **tipo**, elegido al crearlo y de solo lectura después:

| | Peatones | Coches |
|---|---|---|
| Enlaces | doble sentido (o sentido único) | sentido único: dibuje ambos sentidos |
| Capacidad | anchura (m), densidad máx. (pers./m²), caudales en un sentido y en dos sentidos (pers./m/min) | número de carriles, capacidad (veh./h/carril) |
| Velocidad libre | m/s | km/h |
| Densidades en los resultados | pers./m² | veh./km/carril |

**Nuevo escenario** (*Añadir* o *Copiar* en la lista) pide:

* un nombre;
* el tipo;
* el inicio: un escenario vacío o una copia de otro escenario.

La capa de red (líneas) y la capa de nodos OD (puntos) pueden ser, cada una:

* una **capa del proyecto** (la carpeta `layers`), compartida con los demás escenarios que la usan;
* una **copia** de una capa del proyecto;
* **importada desde un archivo** (shapefile, GeoPackage, GeoJSON, GeoParquet...): el archivo se reproyecta al SRC del
  proyecto y sus campos se asocian a los campos estándar (los obligatorios en negrita). Un campo estándar que falta en
  el archivo recibe un valor por defecto;
* una **nueva capa vacía** con los campos estándar.

La pestaña **Escenario** muestra el tipo, el nombre y las capas del escenario:

* el botón junto al nombre renombra el escenario;
* el botón junto a una capa la reemplaza;
* bajo cada capa, **Comprobaciones** lista los errores que impiden un cálculo (campo obligatorio ausente, valores no
  positivos, líneas multiparte, ids OD duplicados, nodos OD demasiado cercanos, SRC incorrecto...) y las advertencias;
* los ids OD duplicados se pueden eliminar con el botón de llave inglesa.

Los nombres de escenario son nombres de carpeta: no pueden ser `results`, contener `< > : " / \ | ? *` ni terminar en
espacio o punto.

## Edición de la red

La red está formada por **enlaces** (líneas):

* los **conectores** (tipo 0) unen los nodos OD a la red: todo enlace que toca un nodo OD debe ser un conector;
* los demás tipos son
    * **terreno llano**, **rampa**, **escaleras**, **escalera mecánica** y **ascensor** para los *peatones*, y
    * **vía local**, **vía urbana**, **vía principal** y **autopista** para los *coches*.

Se gestionan en

> *Configuración > Configuración de la red...*.

Los campos estándar son:

| Campo         | Tipo    | Tipo de escenario | Descripción                                                                                                    | Obligatorio |
|---------------|---------|-------------------|----------------------------------------------------------------------------------------------------------------|-------------|
| `type`        | `int`   | todos             | Código del tipo de enlace: `0` conector, `1` terreno llano, `2` rampa, `3` escaleras, `4` escalera mecánica, `5` ascensor (coches: `1` vía local, `2` vía urbana, `3` vía principal, `4` autopista) | sí          |
| `speed`       | `float` | todos             | Velocidad libre: `m/s` para los peatones, `km/h` para los coches                                               | sí          |
| `width`       | `float` | peatones          | Anchura del enlace, en `m`                                                                                     | sí          |
| `max_density` | `float` | peatones          | Densidad máxima, en `pers./m²`: cuando se alcanza, nadie puede entrar en el enlace y la cola se extiende hacia los enlaces anteriores | sí          |
| `fr_1w`       | `int`   | peatones          | Caudal máximo cuando todos caminan en el mismo sentido, en `pers./m/min`                                        | sí          |
| `fr_2w`       | `int`   | peatones          | Caudal máximo cuando se camina en ambos sentidos, en `pers./m/min` (por defecto: `fr_1w`)                       | no          |
| `nb_lanes`    | `int`   | coches            | Número de carriles                                                                                             | sí          |
| `throughput`  | `int`   | coches            | Capacidad máxima, en `veh./h/carril`                                                                            | sí          |
| `id`          | `int`   | todos             | Identificador libre. Los mensajes identifican los enlaces por su `fid`, que QGIS asigna y mantiene único        | no          |
| `name`        | `str`   | todos             | Nombre del enlace                                                                                              | no          |
| `status`      | `str`   | todos             | Vacío: el enlace está disponible. Cualquier valor: el enlace se ignora y ninguna ruta puede usarlo             | no          |
| `pop_init`    | `int`   | todos             | Personas (vehículos) en el enlace al inicio de la simulación                                                   | no          |
| `z_start`     | `float` | todos             | Altitud del inicio del enlace, en `m` (con `z_end`, sirve para la longitud del enlace)                         | no          |
| `z_end`       | `float` | todos             | Altitud del final del enlace, en `m`                                                                           | no          |
| `area`        | `float` | peatones          | Superficie del enlace, en `m²` (por defecto: anchura x longitud)                                               | no          |
| `one_way`     | `str`   | peatones          | Cualquier valor: el enlace solo se recorre en su sentido de digitalización. Vacío: en ambos sentidos           | no          |

En todos los mensajes, los enlaces se identifican por su `fid` (en QGIS: *Seleccionar por expresión* `$id`).

![Pestaña Red](images/es/03_network.png)

La pestaña **Red** edita la capa de red del escenario; los cambios se guardan en la capa de inmediato.

**Zoom a la red actual** muestra solo la red de este escenario y hace zoom a ella.

**Comprobar** (botón de interrogación) lista los problemas de la capa guardada:

* **errores** (rojo): un atributo obligatorio está vacío, o un enlace que toca un nodo OD no es un conector;
* **advertencias** (naranja):
  * enlaces divididos sin motivo: un enlace solo debería terminar en un cruce, en un nodo OD o donde cambian sus
    atributos;
  * enlaces cuyo caudal la asignación dinámica no puede alcanzar (véanse las
    [buenas prácticas de modelización](#buenas-prácticas-de-modelización)).

La vista *Enlaces por revisar* muestra entonces los enlaces con errores en rojo y los que tienen advertencias en
naranja.

**Mostrar atributos de la red** representa la red según un atributo (anchura, velocidad, tipo, caudal...), con
etiquetas al acercarse, o en su *Estilo básico*:

* peatones: un punto en cada extremo de los enlaces de doble sentido, una flecha al final de los enlaces de sentido
  único (`one_way` rellenado), los conectores en guiones grises;
* coches: media flecha en el lado derecho de cada enlace.

![Atributos de la red en el mapa](images/es/03_network_map.png)

**Añadir enlaces**:

* *Editar* (lápiz) inicia la edición, con autoensamblado en los extremos de los enlaces y en los nodos OD;
* *Añadir* (+) digitaliza un enlace: clic izquierdo para cada vértice, clic derecho para terminar, Escape para
  cancelar, Retroceso para quitar el último vértice. El enlace recibe los valores de la tabla;
* *Guardar* (disco, en rojo mientras haya cambios pendientes) guarda y termina la edición.

**Definir propiedades de los enlaces seleccionados** escribe los valores de la tabla en los enlaces seleccionados en el
mapa (celdas vacías: sin cambios). Elegir un tipo rellena sus valores por defecto.

**Poner valores por defecto en los valores faltantes** contiene el valor por defecto de cada campo por tipo de enlace.
*Aplicar* rellena cada valor faltante. Su título da el número de enlaces con valores faltantes.

**Sentido opuesto** (coches) crea el enlace inverso de cada enlace seleccionado, con los mismos atributos.

## Gestión de la demanda

La pestaña **Demanda** tiene tres subpestañas:

* la **matriz OD**, usada por las asignaciones estática y dinámica;
* los **Perfiles** y los **Perfiles OD**, que añaden la dimensión temporal de la asignación dinámica.

### Matriz OD

Las personas (o vehículos) de cada origen (filas) hacia cada destino (columnas).

![Matriz OD](images/es/04_demand_od_matrix.png)

* Una **celda vacía** es un par OD sin demanda; **0** es una demanda nula registrada. Cada cambio se guarda de
  inmediato.
* *Tablas desde los nodos OD* crea una matriz vacía con una fila y una columna por nodo OD.
* *Importar archivo de matriz* lee un archivo csv, xls, xlsx o dbf, organizado en **columnas** (origen, destino,
  volumen) o como tabla **cuadrada**.
* La primera fila y la primera columna, en azul, son los **totales**: editar uno escala su fila o su columna.
* *Ctrl+C* / *Ctrl+V* copian y pegan con una hoja de cálculo; *Supr* pone las celdas a 0.
* *Restaurar la matriz anterior* deshace los últimos cambios (10 por sesión).
* Clic derecho en un id OD para hacer zoom a su nodo, o para añadir o eliminar una fila o una columna.
* Las matrices grandes se muestran por ventanas de ids OD: escriba ids o rangos (`12, 20-35`) en *Orígenes* y
  *Destinos*.
* *Mostrar atributos de los nodos* representa en el mapa las emisiones y atracciones de los nodos OD.
* *Añadir nodos* digitaliza nuevos nodos OD.
* Unos recuadros naranjas listan los ids OD que no están en la capa de nodos OD o que no están conectados a la red.

### Perfiles

Solo asignación dinámica: cómo se reparte en el tiempo la demanda de un par OD.

* Los perfiles dan las **salidas**, o las **llegadas** al destino (cada camino sale entonces antes según su tiempo de
  recorrido).
* Defina la duración y el paso de tiempo de los intervalos.
* *Añadir perfil* de un tipo: lo antes posible, uniforme, exponencial o gaussiano.
* Las proporciones se escriben en % y deben sumar 100 % (verde).
* El perfil 0 (lo antes posible: todo el mundo al inicio) no se puede editar.

![Perfiles](images/es/06_demand_profiles.png)

### Perfiles OD

Solo asignación dinámica: el perfil que sigue cada par OD, organizado como la matriz OD. Los pares sin valor siguen el
perfil 0.

![Perfiles OD](images/es/05_demand_od_profiles.png)

## Cálculos

La pestaña **Cálculo** define los parámetros del escenario actual y lo ejecuta.

![Pestaña Cálculo](images/es/11_run.png)

**Parámetros estáticos**

* **Algoritmo de elección de ruta**:
  * *Camino más corto*, por tiempo de viaje o por distancia;
  * *Multicamino*: la demanda se reparte entre varios caminos (véase
    [Multicamino](#multicamino---comportamiento-estático));
  * *Equilibrio*: aún no implementado.
* **Guardar archivo de rutas**: escribe las rutas para la pestaña Resultados. Por encima de 10 000 rutas el archivo no
  tiene geometría (mucho más ligero) y las rutas no se pueden mostrar en el mapa.
* **Usar las rutas forzadas**: se muestra cuando existen rutas forzadas (véase
  [Selección de rutas](#selección-de-rutas)).

**Parámetros dinámicos**

* **Usar el Stop & Go**: se muestra cuando hay un stop and go definido (véase
  [Gestión del stop and go](#gestión-del-stop-and-go)).
* El botón del engranaje abre los **parámetros avanzados de la simulación**:
  * el **paso de tiempo de la simulación** y el **tiempo máximo de simulación**, automáticos por defecto (véanse las
    [buenas prácticas de modelización](#buenas-prácticas-de-modelización));
  * las densidades de los **niveles de servicio** A a F;
  * *Bloqueado tras (pasos)*: la simulación se detiene cuando nadie se ha movido durante ese número de pasos;
  * *Velocidades y caudales según la densidad*: las
    [curvas caudal / densidad](#relaciones-caudal-densidad---comportamiento-dinámico);
  * *Suavizar los perfiles de demanda* y *Perfiles dados como llegadas*;
  * la *longitud del vehículo* (coches).

**Ejecución**

* *Calcular estático* calcula las rutas y la asignación estática.
* *Calcular dinámico* añade la asignación dinámica. Por ahora está limitada a 1000 pares OD con demanda.
* Marque *¿Ejecutar varios escenarios?* para ejecutar los escenarios marcados en la lista, cada uno con sus propios
  parámetros.

Los cálculos se ejecutan en segundo plano; *Cancelar* detiene después del escenario en curso. Los resultados
reemplazan a los del cálculo anterior.

## Resultados

La pestaña **Resultados** muestra los resultados del escenario seleccionado. Cada resultado:

* carga su capa en el grupo `QDynaFlow > results`;
* le aplica un estilo y la muestra sola entre las capas de resultados;
* etiqueta sus valores al acercarse.

### Resultados estáticos

* *Asignación estática*: personas por enlace.
* *Estática por sentido*: una línea a cada lado del enlace.
* *Tiempo de evacuación estático*: tiempo para evacuar a las personas asignadas a un enlace a su capacidad.

![Resultados estáticos](images/es/12_results_static.png)

![Asignación estática en el mapa](images/es/12_results_static_map.png)

**Rutas**: los caminos de un par OD, etiquetados con sus personas. Busque el origen y el destino, o recorra los pares
con anterior / siguiente. El mapa solo se desplaza si las rutas no están todas a la vista.

![Rutas de un par OD](images/es/13_results_routes_map.png)

### Resultados dinámicos

Pestaña **Agregado**, por celda:

* *Densidad máx.* y *Densidad en hora punta*, con los colores de los niveles de servicio;
* *Cola máx.*;
* *Caudal máx.* (*Capacidad máx.* para los coches);
* *Tiempo de evacuación*.

![Densidad máxima](images/es/14_results_dynamic_map.png)

Pestaña **Animado**:

* **Vídeo**: la densidad de cada celda a lo largo de la simulación, con reproducir, anterior / siguiente y un cursor de
  tiempo.
  * El botón del engranaje define la velocidad del vídeo, la hora de inicio del reloj mostrado en el mapa y los
    **puntos** opcionales que se mueven a lo largo de los enlaces (rápidos en flujo libre, casi inmóviles en un atasco;
    marcados para un nuevo escenario).
  * Los enlaces de stop and go cerrados muestran una señal de stop.
* **Series temporales**: la densidad, la cola, la población, el caudal y la velocidad de las celdas seleccionadas en el
  mapa, a lo largo del tiempo.

![Resultados animados](images/es/15_results_animated.png)

![Una imagen del vídeo](images/es/15_results_animated_map.png)

### Advertencias

Se muestra una advertencia cuando:

* las entradas cambiaron después del cálculo (los resultados pueden estar desactualizados);
* algunos pares OD no tenían ruta;
* la red se bloqueó;
* el último cálculo falló.

Cada marco tiene un botón de ayuda (?) que describe sus resultados.

# Módulos avanzados

El menú *Módulos avanzados* muestra u oculta cuatro pestañas para usuarios experimentados. Están ocultas por defecto; la
elección se conserva.

## Selección de rutas

La pestaña **Rutas** muestra el algoritmo de elección de ruta del escenario y dos marcos.

**Rutas actuales**

* *Calcular rutas* ejecuta la elección de ruta y lista los caminos: origen, destino, personas, proporción, perfil,
  longitud, tiempo de viaje.
* Seleccione un par OD, o recórralos con anterior / siguiente, para dibujar sus rutas en el mapa.

**Rutas forzadas**: caminos forzados por **puntos intermedios**, que reemplazan los caminos del algoritmo para su par OD.

* Elija el origen, el destino y los puntos intermedios en el mapa (clic derecho en una celda, *Elegir en el mapa*).
* Dé a cada camino una proporción y un perfil.
* Una advertencia muestra los pares OD cuyas proporciones no suman 100 %: *Completar la proporción con el camino más
  corto* da la proporción que falta al algoritmo.

![Pestaña Rutas](images/es/09_routes.png)

![Rutas en el mapa](images/es/09_routes_map.png)

## Multicamino - Comportamiento estático

Con el algoritmo *Multicamino* (pestaña Cálculo), la demanda de cada par OD se reparte entre varios caminos, por
ejemplo 60 % / 30 % / 10 %:

1. la primera proporción toma el camino más corto;
2. los enlaces que carga se ralentizan;
3. la proporción siguiente toma el nuevo camino más corto, y así sucesivamente.

Los caminos idénticos se fusionan.

La pestaña **Comportamiento estático** contiene las **curvas velocidad / densidad** que ralentizan los enlaces cargados:
la proporción de la velocidad libre conservada, por tipo de enlace, en función de la densidad estática. La densidad
estática son las personas asignadas a un enlace por m² (o los vehículos por km y por carril), como si toda la demanda
estuviera en la red a la vez. Sin curvas, todas las proporciones toman el mismo camino.

* *Por defecto* carga las curvas del tipo de escenario (curvas BPR para los coches).
* *Importar* y *Exportar* leen y escriben archivos csv.

![Comportamiento estático](images/es/07_static_behaviour.png)

## Relaciones caudal densidad - Comportamiento dinámico

La pestaña **Comportamiento dinámico** contiene las **curvas caudal / densidad** de la asignación dinámica. Se usan
cuando *Velocidades y caudales según la densidad* está marcado en los parámetros avanzados de la simulación.

Para cada tipo de enlace, un factor multiplica la velocidad y el caudal de una celda, en función de:

* su densidad;
* para los peatones, la proporción de personas que caminan en sentido contrario.

Los coches tienen una curva por tipo de vía: diagrama triangular por defecto, Greenshields como alternativa (véase el
[modelo](model.md), en inglés).

![Comportamiento dinámico](images/es/08_dynamic_behaviour.png)

## Gestión del stop and go

La pestaña **Stop and go** cierra y abre enlaces por ciclos, para modelizar semáforos o puertas que dejan pasar a las
personas por turnos.

1. Seleccione enlaces en el mapa, escriba un id y haga clic en *Asignar el id a los enlaces seleccionados*: los enlaces
   con el mismo id se abren y se cierran juntos.
2. Añada un **ciclo**: nombre, inicio, duración y fin (vacío: hasta el final de la simulación).
3. Añada un id a un ciclo. En el diagrama de fases, la parte **verde** es el tiempo de paso y la parte **roja** el
   tiempo de parada: arrastre el rectángulo verde o sus bordes para ajustarlos.

Se muestra una advertencia cuando un id está en dos ciclos que funcionan al mismo tiempo, o cuando ningún enlace tiene
un id del plan.

Marque *Usar el Stop & Go* en la pestaña Cálculo para aplicar el plan.

![Stop and go](images/es/10_stop_and_go.png)

# Cómo funciona realmente

Las fórmulas y las referencias están en la página del [modelo](model.md) (en inglés).

## Asignación estática

Cada par OD toma su **camino más corto**, en tiempo de viaje a velocidad libre (longitud / velocidad, pendiente
incluida) o en distancia.

* Con *Multicamino*, la asignación se repite para cada proporción; los enlaces cargados por las proporciones anteriores
  se ralentizan según las curvas velocidad / densidad.
* Las rutas forzadas reemplazan los caminos de su par OD.

Toda la demanda se pone en los caminos a la vez, sin tiempo: la asignación estática muestra **por dónde** pasa la gente,
no cuándo.

El **tiempo de evacuación estático** de un enlace es el tiempo para dejar pasar a las personas asignadas a su capacidad:
`personas / (caudal × anchura)`. Ignora las colas y las interacciones, por lo que es un límite inferior.

## Asignación dinámica

La asignación dinámica es un **modelo de transmisión de celdas** (*cell transmission model*). Cada enlace se corta en
**celdas** de longitud `velocidad libre × paso de tiempo`: quien camina a velocidad libre recorre una celda por paso de
tiempo. Una celda:

* contiene como máximo `densidad máx. × anchura × longitud` personas (conectores: sin límite);
* deja salir como máximo `caudal × anchura × paso de tiempo` personas por paso.

En cada paso de tiempo:

1. las personas entran en la red según su perfil;
2. cada celda envía a sus personas a la celda siguiente de su camino, dentro de su capacidad y del espacio libre en la
   celda siguiente;
3. se forman colas donde una celda no puede enviar a todo el mundo.

Cuando hay personas caminando en ambos sentidos por un enlace (más del 2 % en el sentido minoritario), se aplica el
caudal en dos sentidos. Las curvas caudal / densidad y los ciclos de stop and go multiplican estas capacidades.

La simulación se detiene cuando todo el mundo ha llegado, o cuando nadie se ha movido durante cierto número de pasos (la
red está bloqueada, por ejemplo por flujos opuestos).

Los resultados dan, por celda, la densidad, la cola y el caudal máximos, el tiempo de evacuación y el tiempo pasado en
cada nivel de servicio (Fruin para los peatones, HCM para los coches).

## Buenas prácticas de modelización

**Longitud de los enlaces y paso de tiempo.** Un enlace contiene un número entero de celdas, por lo que su tiempo de
recorrido se redondea al paso de tiempo: hasta medio paso de error por enlace.

* Evite dividir enlaces sin motivo (la comprobación de la red avisa de ello).
* Conserve el paso de tiempo automático salvo que necesite uno más fino: un paso menor es más preciso, pero el tiempo de
  cálculo y los archivos de resultados crecen como 1 / paso².

**Paso de tiempo automático.** El mayor paso redondo (1 s, 2 s, 5 s, 10 s, 15 s, 30 s, 1 min...) que:

* divide los intervalos de los perfiles;
* no es más largo que el tiempo para recorrer los enlaces cortos (percentil 5);
* mantiene el error de redondeo medio por debajo del 5 %.

El registro explica el valor elegido.

**Tiempo máximo de simulación automático.** (mayor tiempo de evacuación estático + mayor tiempo de viaje + fin de los
perfiles) × 1,5. Si al final aún quedan personas en la red, la simulación se repite con un 50 % más de tiempo (4 veces
como máximo).

**Capacidad y almacenamiento.** Un enlace deja pasar su caudal solo si `densidad máx. × velocidad libre ≥ 2 × caudal`
(coches: `1 / longitud del vehículo` por carril como densidad máxima).

* Si no, deja pasar como máximo `densidad máx. × velocidad libre / 2`, y sus densidades alternan de un paso de tiempo al
  siguiente.
* Ejemplo: unas escaleras a 0,5 m/s con 3 pers./m² dejan pasar como máximo 45 pers./m/min, sea cual sea el caudal
  introducido.
* La comprobación de la red avisa de estos enlaces: aumente la densidad máxima o reduzca el caudal.

**Flujos opuestos.** Los enlaces estrechos de doble sentido con flujos fuertes en ambos sentidos pueden bloquearse entre
sí. El cálculo se detiene entonces y lista los enlaces bloqueados y los pares OD afectados.

**Los conectores** solo deberían unir los nodos OD a la red. Un conector es una sola celda sin límite de almacenamiento
(representa el exterior), y su longitud no se cuenta en las longitudes ni en los tiempos de viaje de los caminos.

**Demanda no asignada.** Los pares OD sin ruta y la demanda de un nodo hacia sí mismo no se asignan: los resultados dan
su número.

# Configuración

## Configuración del complemento

*Configuración > Configuración del complemento...* se aplica a todos los proyectos:

* **Modo**: colores *Igual que QGIS*, *Claro* u *Oscuro* de la ventana del complemento;
* **Idioma**: *Igual que QGIS*, *English*, *Français*, *Español*, *Italiano* o *Português (Brasil)*, aplicado al
  reiniciar el complemento;
* **Grupo de capas**: el grupo del panel de capas donde el complemento carga sus capas (`QDynaFlow` por defecto).

Se guardan en la carpeta del perfil de QGIS, por lo que se conservan al actualizar el complemento.

![Configuración del complemento](images/es/20_plugin_settings.png)

## Configuración de la simulación

*Configuración > Configuración de la simulación...* define la **tolerancia de nodos** del escenario: los extremos de
enlace más cercanos que esta distancia (5 mm por defecto) son el mismo nodo.

Los parámetros de la asignación dinámica están en la pestaña Cálculo (botón del engranaje).

![Configuración de la simulación](images/es/21_simulation_settings.png)

## Configuración de la red

*Configuración > Configuración de la red...* gestiona los **tipos de enlace**, con una pestaña para los coches y otra
para los peatones.

* **+** añade un tipo:
  * *Nuevo tipo vacío*: los valores por defecto del complemento, sin efecto de la densidad;
  * *Copiar del tipo*: los valores por defecto y las curvas de un tipo existente.
* La columna *Valores por defecto* define los valores que reciben los nuevos enlaces del tipo.
* La última columna elimina un tipo (no el conector).
* *Aplicar* guarda los tipos en la configuración del complemento (para los nuevos proyectos) y en el proyecto, y
  actualiza sus escenarios.

![Configuración de la red](images/es/22_network_settings.png)

## Configuración de las matrices

*Configuración > Configuración de las matrices...* define el formato de archivo de la matriz OD y de los perfiles OD:

* csv por debajo de un número de pares OD (1000 por defecto);
* Parquet por encima.

Un escenario se convierte la próxima vez que se abre.

![Configuración de las matrices](images/es/23_matrix_settings.png)

## Configuración de la simbología

*Configuración > Configuración de la simbología...* define:

* la escala por debajo de la cual se etiquetan los enlaces y los resultados (1:10 000 por defecto);
* si mostrar una capa desmarca las demás capas QDynaFlow del mismo tipo de geometría.

![Configuración de la simbología](images/es/24_symbology_settings.png)

[^src]: **SRC** (sistema de referencia de coordenadas): el sistema que relaciona las coordenadas de una capa con
    posiciones en la Tierra. Combina un modelo de la Tierra (el datum) y, para un SRC proyectado, una proyección sobre
    un plano (véase [Sistema de referencia espacial](https://es.wikipedia.org/wiki/Sistema_de_referencia_espacial) en
    Wikipedia). QDynaFlow mide la longitud de los enlaces en las unidades del SRC del proyecto, así que elija un SRC
    *proyectado* en metros, como el SRC oficial de su país. Por ejemplo, EPSG:25830 (ETRS89 / UTM zona 30N) en la
    España peninsular, EPSG:2154 (RGF93 / Lambert-93) en Francia y EPSG:27700 (OSGB36 / British National Grid) en el
    Reino Unido. Evite los SRC geográficos en grados, como EPSG:4326 (WGS 84).

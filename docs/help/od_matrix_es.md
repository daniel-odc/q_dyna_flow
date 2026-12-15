# Matriz OD

La demanda de cada **origen** (filas) a cada **destino** (columnas), identificados por su id OD (campo `od_id` de la
capa de nodos OD). Cada nodo OD es un origen y un destino. Una **celda vacía** es un par OD sin registro (sin
demanda); **0** es el registro de una demanda nula. Escribir un valor en una celda vacía crea el registro; vaciar una
celda (texto vacío o *Supr*) lo elimina.

Solo se guardan los registros, inmediatamente después de cada cambio, en `od_matrix` (columnas `origin`,
`destination`, `volume`) y `od_profiles` (columnas `origin`, `destination`, `profile_id`, los pares que no siguen el
perfil 0). Los archivos son CSV por debajo de un número de pares OD y Parquet a partir de él (*Configuración >
Configuración de las matrices*, 1000 por defecto); un escenario abierto con archivos en el otro formato se convierte.

## Crear la matriz

- **Tablas desde los nodos OD** (se muestra mientras la matriz está vacía o sin volumen): una matriz vacía, con una
  fila y una columna por nodo de la capa de nodos OD.
- **Importar archivo de matriz**: archivo csv, xls, xlsx o dbf, en
  - **columnas**: una fila por par OD, con un campo de orígenes, un campo de destinos y un campo de volúmenes, elegidos
    en el cuadro de diálogo (los demás campos se ignoran; un par indicado dos veces se suma);
  - **cuadrado**: primera columna = orígenes, primera fila = destinos, celdas = volúmenes.

  Los ids OD son enteros, los volúmenes números positivos (celdas vacías: 0, se acepta la coma decimal). La matriz
  importada reemplaza a la actual.

## Edición

- **Restaurar la matriz anterior**: la matriz (y los perfiles OD) tal como se guardaron antes del último cambio;
  cada clic retrocede un cambio (los 10 últimos cambios de la sesión, por escenario).
- **Celdas**: escriba un valor (vacío: 0).
- **Totales** (azul, primera fila y columna): el total atraído por cada destino y emitido por cada origen. Editar un
  total escala las celdas de su fila o columna para alcanzarlo (una fila de ceros lo recibe de forma uniforme,
  excluido el par del nodo consigo mismo). El total se vuelve **verde** si disminuyó, **rojo** si aumentó.
- **Clic derecho en un id OD**: *Zoom al centroide* (el mapa centrado en el nodo OD), *Añadir fila* / *Añadir
  columna* (nuevo id OD, con ceros), *Eliminar fila* / *Eliminar columna* (tras confirmar).
- **Copiar / pegar**: seleccione celdas y pulse *Ctrl+C* para pegarlas en una hoja de cálculo; seleccione una celda y
  pulse *Ctrl+V* para pegar desde ella un bloque copiado de una hoja de cálculo (las celdas de los totales no se
  pegan); *Supr* pone las celdas seleccionadas a 0.

## Comprobaciones

El recuadro naranja (haga clic para desplegarlo) lista los orígenes y destinos que faltan en la capa de nodos OD, y
los que no están conectados a la red: ningún extremo de un tramo conector (tipo 0) dentro de la tolerancia de nodos.

## Matrices grandes

Por encima de 1000 orígenes o 10 000 celdas, se muestra una ventana de los 100 primeros orígenes x 100 destinos (en
orden creciente de id OD), también justo después de importar un archivo de matriz: escriba un id OD (se muestra desde
él) o ids OD y rangos (`12, 20-35`) en *Orígenes* y *Destinos*, y luego *Mostrar*. Los totales son los de toda la
matriz. La pestaña Perfiles OD tiene sus propios cuadros de búsqueda *Orígenes* y *Destinos*.

## Mostrar atributos de los nodos

Estilo de la capa de nodos OD en el mapa:

- *Estilo básico*: el estilo base de los nodos OD;
- *Emisiones/Atracciones*: círculos proporcionales al total emitido + atraído por cada nodo, sectores de las partes
  emitida y atraída;
- *Orígenes*: los nodos que emiten demanda, círculos proporcionales al total emitido;
- *Destinos*: los nodos que atraen demanda, círculos proporcionales al total atraído.

Los tres estilos comparten su escala (superficie proporcional al valor, 15 mm para el mayor total emitido + atraído).
Los estilos son los archivos `styles/od_nodes_*.qml`; los totales vienen de la matriz (campos `qdf_emitted`,
`qdf_attracted` y `qdf_total` unidos a la capa, no escritos en ella; mayores totales en las variables de capa
`qdf_max_emitted`, `qdf_max_attracted`, `qdf_max_total`). Cuando no se puede mostrar ningún nodo, la línea de estado
indica por qué (sin volumen, o ningún id OD de la capa en la matriz).

Seleccionar un escenario marca sus capas de red y de nodos OD en el panel de capas y desmarca las de los demás
escenarios.

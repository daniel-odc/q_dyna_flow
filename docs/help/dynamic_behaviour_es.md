# Comportamiento dinámico: curvas caudal / densidad

Con *Velocidades y caudales según la densidad* marcado (pestaña Cálculo, parámetros dinámicos), la velocidad y el
caudal de cada celda de la asignación dinámica se multiplican en cada paso de tiempo por un **factor** leído en estas
curvas, una por tipo de tramo. El factor depende de

- la **densidad** de la celda (filas, en la unidad de densidad del tipo de escenario), y
- la proporción de **flujo opuesto** en la celda (columnas): las personas (vehículos) de la celda que van en sentido
  contrario, en %. 0 % significa que todos van en el mismo sentido; 50 % significa tantas personas en cada sentido
  (los dos flujos se frenan al máximo); 100 % es una celda donde nadie va en el sentido considerado. Internamente, los
  archivos guardan la proporción del sentido (0 a 1): la proporción de flujo opuesto es `100 x (1 - proporción)`.

Sin curva, un tipo de tramo conserva una velocidad y un caudal constantes.

**Coches**: los enlaces son de sentido único, así que no hay flujo opuesto entre coches y el factor depende solo de la
densidad. La pestaña se parece entonces a la estática: una curva y una columna por tipo de vía (`flow_density.csv` de
la carpeta del escenario), sin botones de opción.

## Botones

- **Por defecto**: reemplaza las curvas de todos los tipos de tramo por las de la plantilla del tipo de escenario
  (`templates/curves/<type>/dynamic`).
- **Importar...**: reemplaza las curvas por archivos csv (varios a la vez): el formato `flow_density_type_<type>.csv`,
  las densidades en la primera columna y las proporciones del sentido en la primera fila; el tipo de tramo es el
  número que sigue a `type_` en el nombre del archivo, si no el tipo mostrado.
- **Exportar...**: guarda la curva del tipo de tramo mostrado como archivo csv.
- **Tipo de tramo**: un botón de opción por tipo de tramo de la red o de las curvas; la curva mostrada es la del
  seleccionado (un tipo sin curva aparece en gris: cárguela con *Por defecto* o *Importar*). Las curvas se cargan solo
  con estos botones: la tabla no tiene botón para añadir o quitar una curva, una fila o una columna.

Una advertencia muestra los tipos de tramo de la red que no tienen curva.

## Gráfico y tabla

El gráfico dibuja, para el tipo de tramo mostrado, una curva por proporción de flujo opuesto, coloreada del amarillo
(0 %, un solo sentido) al morado oscuro (el mayor flujo opuesto): el factor (Y) en función de la densidad (X). La
tabla contiene los valores; se pueden editar, y copiar (Ctrl+C) y pegar (Ctrl+V) desde o hacia una hoja de cálculo
(las etiquetas y el número de filas y columnas no se pueden cambiar). Un clic en la primera celda selecciona toda la
tabla. Las curvas son lineales entre las filas y columnas, y constantes más allá.

## Coches

Las plantillas para coches son el diagrama triangular de Newell y Daganzo (alternativa: Greenshields); sus fórmulas y
fuentes están en `docs/model.md` (*Cars: density curves*, en inglés).

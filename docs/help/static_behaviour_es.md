# Comportamiento estático: curvas velocidad / densidad

La elección de ruta ralentiza los tramos que carga la demanda asignada: la velocidad de un tramo cargado pasa a ser
`velocidad libre x factor`, leyéndose el factor en estas curvas a la **densidad estática** del tramo (las personas o
vehículos asignados a él por m² para peatones, por km y carril para coches, como si toda la demanda estuviera en la red
a la vez). Los caminos siguientes (algoritmo multicamino) pueden así evitar los tramos cargados. Los tipos de tramo sin
curva conservan su velocidad.

## Botones

- **Por defecto**: reemplaza las curvas por las de la plantilla del tipo de escenario
  (`templates/curves/<type>/static`).
- **Importar...**: reemplaza las curvas por las de un archivo csv: las densidades en la primera columna, una columna por
  tipo de tramo (el formato `speed_curves.csv` de la carpeta de un escenario).
- **Exportar...**: guarda las curvas como archivo csv.

Una advertencia muestra los tipos de tramo de la red (sin los conectores ni los enlaces ignorados) que no tienen
columna.

## Gráfico y tabla

El gráfico dibuja una curva por tipo de tramo: la parte de la velocidad libre que se conserva (Y) en función de la
densidad (X). La tabla contiene los valores, en la unidad de densidad del tipo de escenario; las curvas son lineales
entre sus filas y constantes más allá. Los valores se pueden editar, y copiar (Ctrl+C) y pegar (Ctrl+V) desde o hacia
una hoja de cálculo; las etiquetas y el número de filas y columnas no se pueden cambiar (no hay botón para añadirlas o
quitarlas): las curvas se cargan con *Por defecto* e *Importar...*. Un clic en la primera celda selecciona toda la
tabla.

## Coches

Las plantillas para coches son curvas BPR (Bureau of Public Roads, 1964) de los tipos de vía 1 a 4; sus fórmulas y
fuentes están en `docs/model.md` (*Cars: density curves*, en inglés).

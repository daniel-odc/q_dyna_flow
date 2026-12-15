# Perfiles OD

> **Solo asignación dinámica.** Los perfiles OD los usa la asignación dinámica, no la asignación estática (elección de
> ruta y volúmenes estáticos). Si solo ejecuta asignaciones estáticas, puede ignorar esta pestaña y la pestaña
> *Perfiles*.

Cada celda da el **perfil de salida** que sigue la demanda de un par OD (origen en filas, destino en columnas): el ID
de un perfil de la pestaña *Perfiles*, es decir, cómo se reparte en el tiempo la demanda del par.

- **0** (por defecto): el perfil lo antes posible, toda la demanda del par sale en cuanto puede (al inicio).
- **1, 2...**: los perfiles añadidos en la pestaña *Perfiles*. Un ID que no está definido allí se muestra en rojo.

Debajo de la tabla, las advertencias: perfiles usados aquí pero no definidos en la pestaña *Perfiles* (rojo), perfiles
definidos allí pero no seguidos por ningún par OD (naranja).

La tabla tiene siempre la forma de la matriz OD: las filas y columnas se añaden o se quitan con las de la matriz
(nuevos pares OD: perfil 0). Cuando se mueven o eliminan perfiles en la pestaña *Perfiles*, los IDs de las celdas los
siguen.

## Edición

- Escriba un ID de perfil en una celda (vacío: 0).
- *Ctrl+C* copia las celdas seleccionadas (para pegarlas en una hoja de cálculo); *Ctrl+V* pega desde la celda actual
  un bloque copiado de una hoja de cálculo; *Supr* pone las celdas seleccionadas a 0.
- **Clic derecho en el encabezado de un origen (fila) o destino (columna)** > *Aplicar perfil a todos los destinos...*
  (orígenes para una columna): elija un perfil en la lista, se aplica a toda la fila (columna), también a los pares OD
  no mostrados cuando la tabla es una parte de una matriz grande.
- **Restaurar los perfiles OD anteriores**: los perfiles OD tal como se guardaron antes del último cambio, un cambio
  atrás por clic (los 10 últimos cambios de la sesión).

Para una matriz grande, la tabla muestra una ventana de los 100 primeros orígenes x 100 destinos (ids OD crecientes);
los cuadros de búsqueda *Orígenes* y *Destinos* funcionan como en la pestaña *Matriz OD* (un id OD, o ids y rangos, y
luego *Mostrar*).

El perfil de las rutas forzadas (pestaña Rutas) de un par OD sigue su perfil OD: cambiar el perfil OD de un par cambia
el perfil de sus rutas forzadas.

# Perfiles

> **Solo asignación dinámica.** Los perfiles dicen *cuándo* entra la demanda en la red: los usa la asignación
> dinámica, no la asignación estática (elección de ruta y volúmenes estáticos). Si solo ejecuta asignaciones
> estáticas, puede ignorar esta pestaña y la pestaña *Perfiles OD*.

Un perfil reparte en el tiempo la demanda de un par OD: una columna por intervalo de tiempo, la proporción de la
demanda que entra durante el intervalo, en %. Cada par OD sigue un perfil, elegido en la pestaña *Perfiles OD*.

## Opciones (primera fila)

- **Salidas / Llegadas**: los perfiles dan las salidas desde los orígenes, o las llegadas a los destinos. Con
  *Llegadas*, cada camino sale antes según su tiempo de recorrido para que su demanda llegue como se indica (opción de
  la pestaña Cálculo *Perfiles dados como llegadas*, marcada con ella).
- **Salidas durante** (o *Llegadas durante*): duración de los perfiles, en horas, minutos o segundos.
- **Paso de tiempo**: duración de cada intervalo (una columna cada uno), en la unidad de la duración o en una menor.
  No debería ser más corto que el paso de tiempo de la simulación (pestaña Cálculo).

Cambiar la duración o el paso de tiempo remuestrea los perfiles: cada proporción se reparte de forma uniforme en su
intervalo. Con una duración más corta, la demanda que queda fuera se pierde (su perfil suma entonces menos de 100 %).

## Perfiles

- El **perfil 0** es siempre **lo antes posible**: toda la demanda al inicio. Es el perfil de los pares OD por defecto
  y no se puede editar.
- **Añadir perfil** añade un perfil del **Tipo de perfil** elegido:
  - *Lo antes posible*: 100 % en el primer intervalo;
  - *Uniforme*: la misma proporción en cada intervalo;
  - *Exponencial*: decreciente, la mayor parte de la demanda al inicio;
  - *Gaussiano*: una campana centrada en la mitad de la duración.
- Los valores se pueden editar después: son **porcentajes** (escriba `20` para 20 %, `0.5` para 0,5 %). La columna
  **Suma** está en verde al 100 %, en rojo si no.
- **Copiar / pegar**: seleccione celdas y pulse *Ctrl+C* para pegarlas en una hoja de cálculo (como porcentajes);
  seleccione una celda y pulse *Ctrl+V* para pegar desde ella un bloque de porcentajes (el perfil 0 y las sumas no se
  pegan); *Supr* pone las celdas seleccionadas a 0 %. La columna *Suma* no se copia.
- **Clic derecho en un id de perfil**:
  - *Ajustar a 100 %*: los valores escalados para sumar 100 %, conservando su reparto;
  - *Subir* / *Bajar*: el perfil renumerado (el perfil 0 sigue el primero);
  - *Eliminar perfil*: los pares OD que lo seguían siguen el perfil 0, los perfiles siguientes suben una posición.

  Los perfiles OD siguen los nuevos números.

## Gráfico y advertencias

El gráfico muestra los perfiles (excepto el perfil 0) en función del tiempo; el separador entre la tabla y el gráfico
se puede mover. Debajo, las advertencias: perfiles usados en los *Perfiles OD* pero no definidos aquí (rojo), perfiles
definidos aquí pero no seguidos por ningún par OD (naranja).

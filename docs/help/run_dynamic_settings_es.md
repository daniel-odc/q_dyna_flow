# Parámetros avanzados de la asignación dinámica

Los valores habituales sirven para la mayoría de los escenarios: cámbielos solo para un estudio particular.

- **Niveles de servicio A a F**: las densidades superiores de los niveles de servicio A a F, separadas por comas (más
  allá de F: Q), en la unidad de densidad del tipo de escenario. Solo colorean los resultados (pestaña *Resultados*) y
  dan las partes de personas x tiempo por nivel en el resumen.
- **Bloqueado tras (pasos)**: número de pasos sin ningún movimiento tras el cual la red se considera bloqueada (por
  ejemplo, dos flujos opuestos atascados en un tramo): el cálculo se detiene con la red bloqueada.
- **Velocidades y caudales según la densidad**: la velocidad y el caudal de los tramos dependen de la densidad, con las
  curvas caudal / densidad del módulo *Comportamiento dinámico*. Sin marcar: velocidad y caudal constantes. Necesita al
  menos una curva.
- **Suavizar los perfiles de demanda**: la demanda varía de forma lineal dentro de cada intervalo de los perfiles. Sin
  marcar: es constante dentro de cada intervalo.
- **Perfiles dados como llegadas**: los perfiles dan las llegadas a los destinos: cada camino sale antes según su
  tiempo de recorrido. Es la misma opción que *Llegadas* en la pestaña *Perfiles*.
- **Longitud del vehículo** (escenarios de coches): longitud media de un vehículo en una cola, separación incluida: la
  densidad máxima de un tramo es un vehículo por carril cada esta longitud.

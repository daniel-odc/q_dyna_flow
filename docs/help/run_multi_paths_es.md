# Reparto de la demanda entre los caminos

Con el algoritmo **Multicamino**, la demanda de cada par OD se reparte entre varios caminos. La tabla da la proporción
(en %) de la demanda en cada camino; las proporciones deben sumar **100 %**.

- El **primer x %** de la demanda se asigna al **camino más corto** del par OD.
- El **segundo y %** se asigna al **2.º camino más corto**, y así sucesivamente.

La columna *Suma* comprueba el total (verde al 100 %, rojo si no); el botón **100 %** escala las proporciones a 100 %
conservando sus relaciones. Un cálculo necesita una suma de 100 %.

Los caminos se buscan uno tras otro: tras asignar cada proporción, los tramos que carga se ralentizan con las curvas
velocidad / densidad (módulo *Comportamiento estático*), de modo que el siguiente camino más corto puede evitarlos. Sin
curvas velocidad / densidad las velocidades no cambian y todas las proporciones toman el mismo camino.

*Ejemplo*: con 3 caminos, `60 % / 30 % / 10 %` envía el 60 % de la demanda por el camino más corto, el 30 % por el
siguiente y el 10 % por el tercero. Si dos proporciones acaban en el mismo camino, se suman.

*Número máx. de caminos por OD* fija el número de proporciones (cada nuevo número las reinicia a proporciones
iguales). Los valores se escriben en porcentaje (`30` es 30 %).

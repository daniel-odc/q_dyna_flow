# Divisão da demanda entre os caminhos

Com o algoritmo **Multicaminhos**, a demanda de cada par OD é dividida entre vários caminhos. A tabela dá a fração (em
%) da demanda em cada caminho; as frações devem somar **100 %**.

- Os **primeiros x %** da demanda são alocados ao **caminho mínimo** do par OD.
- Os **segundos y %** são alocados ao **2º caminho mínimo**, e assim por diante.

A coluna *Soma* verifica o total (verde em 100 %, vermelha caso contrário); o botão **100 %** escala as frações para
100 % mantendo suas proporções. Um cálculo precisa de uma soma de 100 %.

Os caminhos são buscados um após o outro: depois que cada fração é alocada, os trechos que ela carrega ficam mais lentos
com as curvas velocidade / densidade (módulo *Comportamento estático*), então o caminho mínimo seguinte pode evitá-los.
Sem curvas velocidade / densidade as velocidades não mudam e todas as frações tomam o mesmo caminho.

*Exemplo*: com 3 caminhos, `60 % / 30 % / 10 %` envia 60 % da demanda pelo caminho mínimo, 30 % pelo seguinte e 10 %
pelo terceiro. Se duas frações acabam no mesmo caminho, elas são somadas.

*Número máx. de caminhos por OD* define o número de frações (cada novo número as reinicia em frações iguais). Os valores
são digitados em porcentagem (`30` é 30 %).

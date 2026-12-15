# Escolha de rota

A escolha de rota decide quais **caminhos** a demanda de cada par OD toma pela rede. É o primeiro passo de todo cálculo,
e seu resultado é a **alocação estática**: a demanda em cada trecho, independentemente do momento. A alocação dinâmica
então desloca as pessoas ou veículos por esses caminhos ao longo do tempo.

## Algoritmos

- **Caminho mínimo**: toda a demanda de um par OD toma seu caminho mínimo.
  - *por tempo de viagem* (padrão): o caminho mais rápido, com as velocidades livres dos trechos;
  - *por distância*: o caminho mais curto em comprimento, quaisquer que sejam as velocidades.

  Simples e rápido: um bom ponto de partida, e suficiente quando a rede não tem rotas alternativas reais.
- **Multicaminhos**: a demanda de um par OD é dividida entre vários caminhos. A primeira fração vai pelo caminho mínimo,
  a segunda pelo seguinte mais curto, e assim por diante (veja o botão de ajuda ao lado da tabela). Os caminhos evitam
  os trechos já carregados quando curvas velocidade / densidade de *Comportamento estático* estão definidas.
- **Equilíbrio** (em cinza: ainda não implementado): a demanda dividida entre os caminhos de um par OD de modo que
  nenhum seja mais rápido que os outros, considerando o congestionamento que a própria demanda cria.

## Bom saber

- Os pares OD **sem rota** (nós OD não conectados à rede) e a demanda de um nó **para ele mesmo** não são alocados: um
  aviso no console de mensagens dá seu número e as pessoas não alocadas, e o cálculo continua com os outros pares.
- Os **caminhos manuais** (módulo avançado *Rotas*) substituem os caminhos do seu par OD, qualquer que seja o algoritmo.
- Os parâmetros são salvos com cada cenário: ao executar vários cenários, cada um usa os seus.

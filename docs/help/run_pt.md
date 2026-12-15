# Cálculo

Um cenário é executado em dois passos: a **alocação estática** (escolha de rota: os caminhos dos pares OD e a demanda
em cada trecho, sobre toda a demanda) e, opcionalmente, a **alocação dinâmica** (a simulação das pessoas ou veículos
que se deslocam por esses caminhos ao longo do tempo, com os perfis de demanda). Os parâmetros de cada passo são
definidos no seu próprio quadro, para o cenário atual.

## Parâmetros estáticos

**Algoritmo de escolha de rota**

- **Caminho mínimo**: toda a demanda de um par OD toma seu caminho mínimo, **por tempo de viagem** (padrão, em
  velocidades livres) ou **por distância**.
- **Multicaminhos**: a demanda de um par OD é dividida entre vários caminhos, nas frações dadas na tabela (veja o botão
  de ajuda ao lado): a primeira fração no caminho mínimo, a segunda no seguinte, e assim por diante. *Número máx. de
  caminhos por OD* define o número de frações (a tabela acompanha o que você digita); a coluna *Soma* fica verde em
  100 %, vermelha caso contrário, e o botão *100 %* escala as frações para 100 % mantendo suas proporções.
- **Equilíbrio**: a demanda dividida entre os caminhos de modo que nenhum seja mais rápido que os outros (*número máx.
  de caminhos por OD*). **Ainda não implementado**: em cinza, não pode ser selecionado.

O botão de ajuda da linha explica a escolha de rota.

**Salvar arquivo de rotas**: marcado (padrão), o cálculo grava as rotas dos pares OD (uma linha por caminho), que o
resultado *Rotas* da aba Resultados mostra no mapa. Acima de 10 000 rotas o arquivo é uma tabela sem geometria (muito
mais leve: um modelo grande tem milhões de rotas), e as rotas não podem ser exibidas no mapa. Desmarcado, nenhum
arquivo de rotas é gravado e o resultado *Rotas* fica desativado.

Os caminhos forçados por pontos no módulo *Rotas* (avançado) substituem os caminhos do seu par OD, qualquer que seja o
algoritmo.

## Parâmetros dinâmicos

- **Passo de tempo da simulação** e **Tempo máximo de simulação**: veja o botão de ajuda do quadro.
- **Configurações...**: configurações avançadas da alocação dinâmica:
  - *Níveis de serviço A a F*: as densidades superiores dos níveis de serviço (além de F: Q), usadas para colorir os
    resultados;
  - *Bloqueada após (passos)*: a simulação para, considerando a rede bloqueada, após este número de passos sem nenhum
    movimento;
  - *Velocidades e vazões em função da densidade*: aplica as curvas vazão / densidade (módulo *Comportamento
    dinâmico*) em vez de velocidades e vazões constantes;
  - *Suavizar os perfis de demanda*: a demanda varia linearmente dentro de cada intervalo dos perfis em vez de ser
    constante;
  - *Perfis dados como chegadas*: os perfis dão as chegadas aos destinos: cada caminho sai mais cedo pelo seu tempo de
    percurso (também definido na aba *Perfis*);
  - *Comprimento do veículo* (carros): comprimento médio de um veículo em fila, que dá a densidade máxima dos trechos.

Os perfis de demanda são usados apenas pela alocação dinâmica (abas *Perfis* e *Perfis OD*).

## Execução

- **Executar vários cenários?** marcado: a lista de cenários ganha uma caixa por cenário, e os botões executam os
  cenários marcados um após o outro (senão o cenário atual).
- **Calcular estático**: a escolha de rota e a alocação estática; os resultados são as camadas de alocação estática
  (total e por sentido) e as rotas.
- **Calcular dinâmico**: a alocação estática e depois a alocação dinâmica (não há resultados dinâmicos sem os
  estáticos); os resultados são as camadas de alocação estática, a camada de células, que pode ser animada com o
  controlador temporal do QGIS, e as séries temporais. Indisponível (em cinza) para um cenário com mais de 1000 pares
  OD com demanda (`DYNAMIC_MAX_OD`): este limite é temporário.

Cada cenário é executado com **seus próprios parâmetros** (os salvos no seu `scenario.json`), não com os exibidos para
o cenário atual. A barra de progresso acompanha os cenários; **Cancelar** para após o cenário em execução. Os
parâmetros de cada cálculo e suas mensagens são gravados no console de mensagens (botão para limpá-lo); a aba Cálculo
continua exibida: abra a aba *Resultados* para ver os resultados.

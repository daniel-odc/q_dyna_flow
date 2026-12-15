# Resultados dinâmicos

A alocação dinâmica simula as pessoas (ou veículos) que se deslocam pelos seus caminhos ao longo do tempo, por célula
(um trecho é dividido em células de comprimento "velocidade livre x passo de tempo"). Seus resultados são gravados por
*Calcular dinâmico* (aba Cálculo). Cada botão de opção carrega a camada de células do cenário selecionado na lista de
cenários (se ainda não estiver no mapa), aplica seu estilo e a exibe sozinha entre as camadas de resultados; as
células são rotuladas com seu valor abaixo da escala definida nas configurações da simbologia (a mesma escala dos
rótulos da aba Rede).

## Agregado

Um valor por célula para toda a simulação, rotulado **por trecho**: o rótulo de um trecho é o maior valor de suas
células (assim ele aparece mesmo se as células forem pequenas demais para levar um rótulo). As densidades são rotuladas
com uma casa decimal, os outros indicadores em unidades:

- **Densidade máx.**: a maior densidade que a célula atingiu. Colorida por nível de serviço (A a F, depois Q); as
  densidades superiores dos níveis são definidas nos parâmetros dinâmicos da aba Cálculo.
- **Fila máx.**: o maior número de pessoas (veículos) que não conseguiram sair da célula em um passo.
- **Densidade no horário de pico**: a densidade da célula quando a rede contém o maior número de pessoas, mesmas cores
  da densidade máxima.
- **Vazão máx.** (**Capacidade máx.** para um cenário de carros): o maior fluxo que sai da célula, ambos os sentidos.
- **Tempo de esvaziamento**: o tempo do último passo com pessoas na célula.

## Animado

**Vídeo**: a densidade das células a cada passo de tempo no mapa (cores dos níveis de serviço, sem os conectores). Os
controles ficam centralizados; o controle deslizante abaixo deles acompanha os passos de tempo e pode ser movido para
escolher um (seu horário aparece à direita).

- **Reproduzir**: o mapa mostra a evolução da densidade no tempo, um novo passo de tempo a cada 1 / *velocidade do
  vídeo* segundos (os passos de tempo por segundo definidos nas configurações do vídeo, o botão de engrenagem à
  direita), e o tempo de simulação (HH:MM:SS) no canto superior direito do mapa. O botão vira **Parar**, que para o
  vídeo onde ele está; o vídeo recomeça do início se tinha chegado ao fim.
- **Anterior** / **próximo**: a densidade no passo de tempo anterior / seguinte. **Reiniciar**: o primeiro passo de
  tempo.
- **Pontos** (uma caixa das configurações do vídeo, salva no cenário, marcada para um novo cenário): pontos que se
  movem ao longo dos links, ao lado das cores de densidade, à direita do sentido do fluxo (uma segunda linha do outro
  lado onde também há pessoas no sentido contrário, pedestres). Os pontos andam rápido onde o fluxo é livre (nível de
  serviço A) e quase param num congestionamento (F, Q). São esquemáticos: não são as pessoas nem os veículos, e sua
  velocidade é na tela (a mesma em qualquer escala), não em metros por segundo. Pontos e cores precisam apenas da
  tabela dinâmica; com pontos, um modelo grande é desenhado mais devagar (cerca de 0,1 s a mais a cada 20 000 células
  visíveis: dê zoom para reproduzi-lo mais rápido).
- **Configurações** (engrenagem), salvas no cenário: a *velocidade do vídeo*, a *hora de início* (o rótulo de tempo
  mostra o tempo de simulação a partir dela: com uma hora de início 08:00:00 e um passo de tempo de 1 s, o rótulo
  mostra 08:00:00, 08:00:01...), a *posição* do rótulo de tempo no mapa (canto superior direito, direita, canto
  inferior direito, embaixo, canto inferior esquerdo, esquerda, canto superior esquerdo, em cima) e os *Pontos*
  (acima). **Limpar** (pincel): remove do mapa o rótulo de tempo e as placas de pare (também são removidos quando o
  plugin é fechado).
- Escolher um resultado da aba *Agregado*, ou dos resultados estáticos, substitui o vídeo no mapa.

**Séries temporais**: os resultados das células **selecionadas no mapa** (selecione-as na camada do vídeo ou em um
resultado agregado) ao longo da simulação. Marque os resultados à esquerda (densidade, população em cada sentido,
fila, vazão, velocidade); com resultados de unidades diferentes há dois eixos Y (a primeira unidade à esquerda, as
outras à direita). O eixo do tempo mostra MM:SS, ou HH:MM:SS se a simulação dura mais de uma hora. Uma célula é
identificada na legenda pelo seu nome (o nome do seu trecho), senão pelo seu id. No máximo 12 células são
representadas.

## Avisos

- *As entradas mudaram após este cálculo*: um arquivo do cenário ou uma de suas camadas foi modificado após a gravação
  dos resultados. Eles continuam exibidos, mas podem não corresponder às entradas atuais: execute o cenário novamente.
- *A rede está bloqueada por fluxos opostos*: ninguém conseguia mais se mover (pessoas que se cruzavam em sentidos
  opostos em um trecho se bloquearam): a simulação parou, os tempos de esvaziamento não são válidos. A mensagem (caixa
  de mensagem, console, avisos da aba Resultados) dá a hora de parada, os **trechos bloqueados** (seu `fid` na camada
  de rede: as células onde os dois sentidos estão ocupados quando a simulação para) e os **pares OD** das pessoas
  presas ali, com seu número. O `fid` não pode ser editado na camada de rede carregada pelo plugin. Em um cenário de
  carros os links são de sentido único, então não há fluxos opostos: a mensagem diz *A rede está travada* (veículos
  que se bloqueiam), os trechos bloqueados são as células cheias de veículos (90 % da sua população máxima ou mais) e os
  pares OD são os dos veículos presos ali.
- *O último cálculo falhou*: por exemplo, o tempo de simulação era curto demais (ainda havia pessoas na rede no tempo
  máximo de simulação: aumente-o, aba Cálculo). Os resultados exibidos são os do cálculo anterior.

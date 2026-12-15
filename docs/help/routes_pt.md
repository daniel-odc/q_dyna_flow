# Rotas

A aba mostra o **algoritmo de escolha de rota** do cenário (definido na aba Cálculo) e tem dois quadros: as rotas que o
algoritmo encontrou (*Rotas atuais*) e os caminhos que você força por pontos (*Rotas forçadas*).

## Rotas atuais

**Calcular rotas** executa a escolha de rota (o mesmo que o primeiro passo de um cálculo) e lista os caminhos: origem,
destino, pessoas, fração, perfil, comprimento e tempo de viagem. Busque a **origem** e o **destino** de um par OD
(digite para buscar), percorra os pares OD um a um com os botões **anterior / próximo**, ou selecione uma linha da
tabela: as rotas do par são desenhadas no mapa (linhas vermelhas com uma ponta de seta no destino, rotuladas com as
pessoas que tomam cada caminho; o zoom é mantido quando estão todas visíveis, senão o mapa se desloca até elas). Os
botões anterior / próximo ficam em cinza até que as rotas sejam calculadas. É o mesmo componente do resultado *Rotas*
da aba Resultados.

## Rotas forçadas

Um caminho forçado vai de uma origem a um destino **passando por pontos intermediários** (cada um levado ao nó mais
próximo da rede, sendo os trechos entre eles caminhos mínimos em velocidade livre). Os caminhos forçados de um par OD
**substituem** os caminhos do algoritmo para esse par.

- **Adicionar** / **remover** um caminho; **anterior** / **próximo** mostram os caminhos forçados um a um no mapa: o nó
  de origem (verde), o nó de destino (vermelho), os pontos intermediários (azul) com sua ordem como rótulo, e a rota
  que o caminho segue (linha laranja tracejada). Os estilos são `styles/manual_path.qml` (pontos) e
  `styles/manual_route.qml` (rota): podem ser alterados.
- A primeira coluna da tabela é o **número do caminho**: clique para selecionar a linha e mostrar o caminho no mapa,
  com as outras rotas forçadas do seu par OD (50 % de transparência), o caminho mínimo para a fração que falta quando
  o par é completado (veja os avisos), e a fração de cada rota como rótulo.
- **Origem** e **destino**: ids OD. **Demanda**: a demanda completa do par OD (100 %) da matriz OD, não editável;
  clique com o botão direito e escolha *Atualizar a demanda* para editá-la uma vez, o que atualiza a matriz OD.
  **Fração**: a parte da demanda do par OD que toma este caminho (`70%`). **Perfil**: o perfil de demanda, escolhido
  entre os perfis do cenário. **Pontos intermediários**: `lat, lng; lat, lng` (WGS84, os pontos são mantidos no SRC da
  rede).
- **Clique direito** na célula de origem ou de destino, depois *Escolher no mapa*: clique no nó OD no mapa. Clique
  direito na célula dos pontos intermediários, depois:
  - *Escolher no mapa*: clique nos pontos intermediários no mapa, um após o outro (botão direito: concluir, Esc:
    parar);
  - *Excluir os pontos intermediários*;
  - *Reordenar os pontos intermediários*: o caminho é exibido, depois clique nos seus pontos intermediários no mapa na
    nova ordem (botão direito: aplicar com os pontos não clicados depois dos outros, Esc: cancelar).

### Avisos

- Quando as frações dos caminhos forçados de um par OD **não somam 100 %**, um quadro de aviso informa. Se a soma for
  menor que 100 %, marque **Completar a fração com o caminho mínimo**: a fração que falta segue então a(s) rota(s)
  retornada(s) pelo algoritmo para esse par (nas proporções de suas próprias frações). Caso contrário, a demanda do par
  não é toda alocada.
- Quando nenhuma rota existe com os pontos intermediários de um caminho (ou um id OD não é um nó OD), um quadro de
  aviso nomeia o caminho.
- Quando os pontos intermediários fazem um caminho **voltar por um trecho** (um retorno: a simulação não permite que um
  caminho passe duas vezes pelo mesmo trecho), um quadro de aviso nomeia o caminho e o(s) trecho(s) pelo seu fid, e uma
  caixa de mensagem aparece quando um ponto intermediário escolhido no mapa é a causa.

A aba Cálculo, *Parâmetros estáticos*, tem uma caixa **Usar as rotas forçadas** quando há caminhos forçados: marcada
(padrão), a alocação os usa; desmarcada, apenas o algoritmo.

Os caminhos forçados são salvos com o cenário (`manual_paths.csv`, com a coluna `complete`).

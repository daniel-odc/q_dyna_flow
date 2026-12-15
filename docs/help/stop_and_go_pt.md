# Stop and go

O stop and go fecha e abre links em ciclos, por exemplo para simular semáforos ou portões que deixam as pessoas passarem
por vez.

## 1. Id de stop and go

Selecione links da camada de rede do cenário no mapa, digite um id e clique em **Definir o id nos links
selecionados**. O id é gravado no campo `stop_and_go_id` da camada de rede (o campo é adicionado se não existir). Os
links com o mesmo id fecham e abrem juntos. Marque a caixa do olho (*Mostrar os trechos stop and go*) para vê-los no
mapa: um círculo no meio de cada trecho com seu id (`styles/stop_and_go.qml`). Os círculos e ids dos links de um ciclo
têm a mesma cor, mostrada ao lado do nome do ciclo na tabela.

## 2. Ciclos

Um ciclo tem uma **unidade** (segundos por padrão, ou minutos: como seus tempos são exibidos), um **nome**, uma **hora
de início**, uma **duração** (na unidade) e uma **hora de fim** (vazia: até o fim da simulação). Ele se repete a cada
duração, da sua hora de início até a sua hora de fim. Clique no botão **+** para adicioná-lo. A tabela de ciclos é
editável (clique duplo em uma célula; a unidade é uma lista) e um clique direito em uma linha oferece *Remover ciclo*
(com sua programação).

## 3. Gestão do stop and go

Escolha um ciclo e um id de stop and go (*Link*), depois clique no botão **+** (*Adicionar links ao ciclo*): aparece
uma linha na tabela de programação, com um eixo de tempo na unidade do ciclo (marcas principais a cada 10 unidades). Em
cada linha o retângulo **verde** é o tempo de passagem (os links estão abertos) e a parte **vermelha** é o tempo de
parada (fechados). Mova o retângulo verde com o mouse, ou arraste suas bordas, para definir quando a passagem começa e
termina. Clique com o botão direito em uma linha para trocar seu padrão entre **stop / go / stop** (verde no meio) e
**go / stop / go** (vermelho no meio), ou para removê-la do ciclo.

Um **aviso** é exibido quando o plano não é coerente: os links de um id estão em vários ciclos que funcionam ao mesmo
tempo, ou nenhum link da rede tem um id do plano.

## Cálculo e animação

Na aba Cálculo, *Parâmetros dinâmicos*, a caixa **Usar o Stop & Go** (exibida assim que o stop and go é definido)
aplica os ciclos à alocação dinâmica; desmarcada, eles são ignorados. Na animação dos resultados (aba *Animado*) uma
**placa de pare** é exibida no meio de cada trecho fechado e removida enquanto ele está aberto (tempo de passagem).

As regras antigas por nome de trecho (de versões anteriores) continuam sendo aplicadas; a aba avisa sobre elas e pode
removê-las.

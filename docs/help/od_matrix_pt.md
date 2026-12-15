# Matriz OD

A demanda de cada **origem** (linhas) para cada **destino** (colunas), identificados pelo seu id OD (campo `od_id` da
camada de nós OD). Cada nó OD é uma origem e um destino. Uma **célula vazia** é um par OD sem registro (sem demanda);
**0** é o registro de uma demanda nula. Digitar um valor em uma célula vazia cria o registro; esvaziar uma célula
(texto vazio ou *Delete*) o exclui.

Só os registros são salvos, logo após cada alteração, em `od_matrix` (colunas `origin`, `destination`, `volume`) e
`od_profiles` (colunas `origin`, `destination`, `profile_id`, os pares que não seguem o perfil 0). Os arquivos são CSV
abaixo de um número de pares OD e Parquet a partir dele (*Configurações > Configurações das matrizes*, 1000 por
padrão); um cenário aberto com arquivos no outro formato é convertido.

## Criar a matriz

- **Tabelas a partir dos nós OD** (exibido enquanto a matriz está vazia ou sem volume): uma matriz vazia, com uma linha
  e uma coluna por nó da camada de nós OD.
- **Importar arquivo de matriz**: arquivo csv, xls, xlsx ou dbf, em
  - **colunas**: uma linha por par OD, com um campo de origens, um campo de destinos e um campo de volumes, escolhidos
    na caixa de diálogo (os outros campos são ignorados; um par informado duas vezes é somado);
  - **quadrada**: primeira coluna = origens, primeira linha = destinos, células = volumes.

  Os ids OD são inteiros, os volumes números positivos (células vazias: 0, vírgula decimal aceita). A matriz importada
  substitui a atual.

## Edição

- **Restaurar a matriz anterior**: a matriz (e os perfis OD) como salva antes da última alteração; cada clique volta
  uma alteração (as 10 últimas alterações da sessão, por cenário).
- **Células**: digite um valor (vazio: 0).
- **Totais** (azul, primeira linha e coluna): o total atraído por cada destino e emitido por cada origem. Editar um
  total escala as células da sua linha ou coluna para alcançá-lo (uma linha de zeros o recebe de forma uniforme,
  excluído o par do nó com ele mesmo). O total fica **verde** se diminuiu, **vermelho** se aumentou.
- **Clique direito em um id OD**: *Zoom no centroide* (o mapa centrado no nó OD), *Adicionar linha* / *Adicionar
  coluna* (novo id OD, com zeros), *Excluir linha* / *Excluir coluna* (após confirmação).
- **Copiar / colar**: selecione células e pressione *Ctrl+C* para colá-las em uma planilha; selecione uma célula e
  pressione *Ctrl+V* para colar a partir dela um bloco copiado de uma planilha (as células dos totais não são coladas);
  *Delete* zera as células selecionadas.

## Verificações

O quadro laranja (clique para abri-lo) lista as origens e os destinos ausentes da camada de nós OD, e os que não estão
conectados à rede: nenhuma extremidade de um trecho conector (tipo 0) dentro da tolerância de nós.

## Matrizes grandes

Acima de 1000 origens ou 10 000 células, é exibida uma janela das 100 primeiras origens x 100 destinos (em ordem
crescente de id OD), também logo após importar um arquivo de matriz: digite um id OD (exibido a partir dele) ou ids OD
e intervalos (`12, 20-35`) em *Origens* e *Destinos*, e depois *Mostrar*. Os totais são os da matriz inteira. A aba
Perfis OD tem suas próprias caixas de busca *Origens* e *Destinos*.

## Mostrar atributos dos nós

Estilo da camada de nós OD no mapa:

- *Estilo bruto*: o estilo base dos nós OD;
- *Emissões/Atrações*: círculos dimensionados pelo total emitido + atraído por cada nó, setores das frações emitida e
  atraída;
- *Origens*: os nós que emitem demanda, círculos dimensionados pelo total emitido;
- *Destinos*: os nós que atraem demanda, círculos dimensionados pelo total atraído.

Os três estilos compartilham a escala (área proporcional ao valor, 15 mm para o maior total emitido + atraído). Os
estilos são os arquivos `styles/od_nodes_*.qml`; os totais vêm da matriz (campos `qdf_emitted`, `qdf_attracted` e
`qdf_total` unidos à camada, não gravados nela; maiores totais nas variáveis da camada `qdf_max_emitted`,
`qdf_max_attracted`, `qdf_max_total`). Quando nenhum nó pode ser exibido, a linha de status diz por quê (sem volume,
ou nenhum id OD da camada na matriz).

Selecionar um cenário marca suas camadas de rede e de nós OD no painel de camadas e desmarca as dos outros cenários.

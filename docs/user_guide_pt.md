# Guia do usuário do QDynaFlow

*[English](user_guide.md) · [Français](user_guide_fr.md) · [Español](user_guide_es.md) ·
[Italiano](user_guide_it.md)*

# Introdução

O `QDynaFlow` é uma ferramenta de simulação estática e dinâmica de **fluxos de pedestres e de carros**.

É uma alternativa livre e de código aberto a softwares comerciais como
[PTV Visum](https://www.ptvgroup.com/en/products/ptv-visum), [Aimsun](https://www.aimsun.com/),
[Legion](https://www.bentley.com/software/legion/) ou [Pathfinder](https://www.thunderheadeng.com/pathfinder). Ele não
pretende substituir essas ferramentas completas e consolidadas: é uma opção mais simples para quem quer modelos leves e
de baixo custo, com hipóteses e resultados fáceis de compartilhar.

O `QDynaFlow` foi pensado sobretudo para pedestres, para modelar movimentos de multidões:

* em ambientes fechados: edifícios, estádios, estações de trem...
* em ambientes abertos: parques de diversões, bairros, áreas turísticas...

Ele não é otimizado para modelos muito grandes, como os modelos estratégicos regionais. Também pode modelar carros, com
algumas diferenças na edição da rede em relação aos modelos de pedestres.

As entradas são as das ferramentas tradicionais de modelagem estática:

* uma camada de **rede**;
* uma camada de **nós OD** (as origens e os destinos);
* uma **matriz OD**, que dá a demanda entre cada par de nós OD.

A parte dinâmica vem dos **perfis de demanda**: as partidas (ou chegadas) de cada par OD ao longo do tempo.

A ferramenta funciona dentro do QGIS para aproveitar ao máximo seus recursos de edição e de cartografia. O motor também
pode ser usado sem o QGIS, com outra interface ou pela linha de comando (veja o [guia do motor](engine_guide.md), em
inglês).

Este guia contém:

* uma [apresentação rápida](#apresentação-rápida): um vídeo que mostra como criar um projeto do zero, construir um
  modelo de pedestres e analisar seus resultados;
* as [funções principais](#funções-principais) e os [módulos avançados](#módulos-avançados) do plugin;
* [como ele realmente funciona](#como-ele-realmente-funciona);
* as [configurações](#configurações).

# Apresentação rápida

Assista ao vídeo de apresentação rápida no YouTube (13 min, legendado em português):

[![Vídeo de apresentação rápida do QDynaFlow](https://img.youtube.com/vi/Psk9GFKJVvI/maxresdefault.jpg)](https://www.youtube.com/watch?v=Psk9GFKJVvI&cc_load_policy=1&cc_lang_pref=pt)

Em resumo, um modelo é construído em seis etapas, uma aba cada:

1. **Projeto**: *Projeto > Novo projeto...*, escolha um SRC[^src] e uma pasta vazia.
2. **Cenário**: adicione um cenário (pedestres ou carros) com uma camada de rede e uma camada de nós OD.
3. **Rede**: desenhe ou importe os links, preencha seus atributos e depois verifique a rede.
4. **Demanda**: preencha a matriz OD e, para um cálculo dinâmico, os perfis.
5. **Cálculo**: escolha o algoritmo de escolha de rota e depois *Calcular estático* ou *Calcular dinâmico*.
6. **Resultados**: mostre no mapa a alocação estática, as rotas, os indicadores dinâmicos e a animação.

# Funções principais

*Complementos > QDynaFlow* abre a janela do plugin:

* os menus no alto;
* a **lista de cenários** à esquerda;
* **uma aba por etapa** à direita;
* as **mensagens** embaixo.

Cada alteração é salva imediatamente na pasta do projeto: não há botão *Salvar*.

![A janela do plugin](images/pt/02_scenario.png)

O painel de mensagens (e a aba *QDynaFlow* do painel *Mensagens de log* do QGIS) mostra o que o plugin e o motor fazem:
camadas lidas, células coladas, links atualizados, cálculos iniciados... Os avisos aparecem em laranja e os erros em
vermelho. O botão da vassoura, no canto superior direito, limpa o painel.

As operações longas mostram uma caixa de espera; os cálculos mostram uma barra de progresso com um botão *Cancelar*.

## Criação do projeto

**Projeto > Novo projeto...** abre um quadro na aba Projeto para escolher:

* o **SRC**: escolha um SRC projetado (em metros). Ele não pode ser alterado depois. Por padrão é o SRC do projeto QGIS
  se for projetado, senão o SRC oficial do país das configurações regionais do Windows, senão EPSG:3857;
* o **nome** (por padrão, o nome da pasta);
* uma **pasta vazia**.

**Projeto > Abrir projeto...** abre uma pasta que contém um `project.json`.

A aba **Projeto** mostra:

* o nome, o cliente e a descrição do estudo (editáveis);
* a pasta e o SRC (somente leitura).

![Aba Projeto](images/pt/01_project.png)

Um projeto é uma pasta autônoma que pode ser movida ou compartilhada. Os nomes entre [colchetes] são livres:

```
[projeto]/
    project.json                    nome, SRC, cliente, descrição, tipos de link
    layers/
        [rede].gpkg                 camadas SIG do projeto, uma camada por GeoPackage
        [nos_od].gpkg
    scenarios/
        [cenario]/
            scenario.json           tipo, configurações e camadas do cenário
            od_matrix.csv           matriz OD (.parquet para matrizes grandes), perfis, curvas, rotas forçadas...
            results/
                [cenario]_sections.parquet   alocação estática por trecho
                [cenario]_routes.parquet     rotas
                [cenario]_cells.parquet      indicadores dinâmicos por célula
                [cenario]_dynamic.parquet    cada célula a cada passo de tempo
                [cenario]_summary.json       indicadores da rede
```

A pasta de um cenário contém suas entradas e seus resultados, então ela pode ser copiada inteira.

## Cenários

Um cenário é um conjunto de entradas (rede, nós OD, demanda, parâmetros) com seus resultados.

A **lista de cenários**, à esquerda, seleciona o cenário que as abas editam. Seus botões:

* **adicionar** um cenário;
* **copiar** um cenário: suas entradas, não seus resultados;
* **renomear** um cenário;
* **excluir** um cenário: sua pasta é apagada, resultados incluídos.

Os cenários são ordenados por nome até que você mova um com o botão direito (*Mover para cima*, *Mover para baixo*).
Arraste o divisor para redimensionar a lista, ou oculte-a com *Exibir > Lista de cenários*.

Ao selecionar um cenário, suas camadas de rede e de nós OD são adicionadas ao mapa, no grupo `QDynaFlow > inputs` do
painel de camadas. Elas mantêm seu próprio estilo se tiverem um; senão recebem o estilo do plugin.

Cada cenário tem um **tipo**, escolhido na criação e somente leitura depois:

| | Pedestres | Carros |
|---|---|---|
| Links | mão dupla (ou sentido único) | sentido único: desenhe os dois sentidos |
| Capacidade | largura (m), densidade máx. (pess./m²), vazões em um sentido e em dois sentidos (pess./m/min) | número de faixas, capacidade (veíc./h/faixa) |
| Velocidade livre | m/s | km/h |
| Densidades nos resultados | pess./m² | veíc./km/faixa |

**Novo cenário** (*Adicionar* ou *Copiar* na lista) pede:

* um nome;
* o tipo;
* o início: um cenário vazio ou uma cópia de outro cenário.

A camada de rede (linhas) e a camada de nós OD (pontos) podem ser, cada uma:

* uma **camada do projeto** (a pasta `layers`), compartilhada com os outros cenários que a usam;
* uma **cópia** de uma camada do projeto;
* **importada de um arquivo** (shapefile, GeoPackage, GeoJSON, GeoParquet...): o arquivo é reprojetado para o SRC do
  projeto e seus campos são associados aos campos padrão (os obrigatórios em negrito). Um campo padrão ausente do
  arquivo recebe um valor padrão;
* uma **nova camada vazia** com os campos padrão.

A aba **Cenário** mostra o tipo, o nome e as camadas do cenário:

* o botão ao lado do nome renomeia o cenário;
* o botão ao lado de uma camada a substitui;
* abaixo de cada camada, **Verificações** lista os erros que impedem um cálculo (campo obrigatório ausente, valores não
  positivos, linhas multiparte, ids OD duplicados, nós OD próximos demais, SRC errado...) e os avisos;
* os ids OD duplicados podem ser removidos com o botão da chave inglesa.

Os nomes de cenário são nomes de pasta: não podem ser `results`, conter `< > : " / \ | ? *` nem terminar com espaço ou
ponto.

## Edição da rede

A rede é formada por **links** (linhas):

* os **conectores** (tipo 0) ligam os nós OD à rede: todo link que toca um nó OD deve ser um conector;
* os outros tipos são
    * **terreno plano**, **rampa**, **escada**, **escada rolante** e **elevador** para os *pedestres*, e
    * **via local**, **via urbana**, **via principal** e **rodovia** para os *carros*.

Eles são gerenciados em

> *Configurações > Configurações da rede...*.

Os campos padrão são:

| Campo         | Tipo    | Tipo de cenário | Descrição                                                                                                        | Obrigatório |
|---------------|---------|-----------------|------------------------------------------------------------------------------------------------------------------|-------------|
| `type`        | `int`   | todos           | Código do tipo de link: `0` conector, `1` terreno plano, `2` rampa, `3` escada, `4` escada rolante, `5` elevador (carros: `1` via local, `2` via urbana, `3` via principal, `4` rodovia) | sim         |
| `speed`       | `float` | todos           | Velocidade livre: `m/s` para os pedestres, `km/h` para os carros                                                 | sim         |
| `width`       | `float` | pedestres       | Largura do link, em `m`                                                                                          | sim         |
| `max_density` | `float` | pedestres       | Densidade máxima, em `pess./m²`: quando é atingida, ninguém consegue entrar no link e a fila se estende para os links anteriores | sim         |
| `fr_1w`       | `int`   | pedestres       | Vazão máxima quando todos andam no mesmo sentido, em `pess./m/min`                                                 | sim         |
| `fr_2w`       | `int`   | pedestres       | Vazão máxima quando se anda nos dois sentidos, em `pess./m/min` (padrão: `fr_1w`)                                  | não         |
| `nb_lanes`    | `int`   | carros          | Número de faixas                                                                                                 | sim         |
| `throughput`  | `int`   | carros          | Capacidade máxima, em `veíc./h/faixa`                                                                             | sim         |
| `id`          | `int`   | todos           | Identificador livre. As mensagens identificam os links pelo seu `fid`, que o QGIS atribui e mantém único         | não         |
| `name`        | `str`   | todos           | Nome do link                                                                                                     | não         |
| `status`      | `str`   | todos           | Vazio: o link está disponível. Qualquer valor: o link é ignorado e nenhuma rota pode usá-lo                      | não         |
| `pop_init`    | `int`   | todos           | Pessoas (veículos) no link no início da simulação                                                                | não         |
| `z_start`     | `float` | todos           | Altitude do início do link, em `m` (com `z_end`, serve para o comprimento do link)                               | não         |
| `z_end`       | `float` | todos           | Altitude do fim do link, em `m`                                                                                  | não         |
| `area`        | `float` | pedestres       | Área do link, em `m²` (padrão: largura x comprimento)                                                            | não         |
| `one_way`     | `str`   | pedestres       | Qualquer valor: o link só pode ser percorrido no seu sentido de digitalização. Vazio: nos dois sentidos          | não         |

Em todas as mensagens, os links são identificados pelo seu `fid` (no QGIS: *Selecionar por expressão* `$id`).

![Aba Rede](images/pt/03_network.png)

A aba **Rede** edita a camada de rede do cenário; as alterações são salvas na camada imediatamente.

**Zoom na rede atual** mostra apenas a rede deste cenário e dá zoom nela.

**Verificar** (botão de interrogação) lista os problemas da camada salva:

* **erros** (vermelho): um atributo obrigatório está vazio, ou um link que toca um nó OD não é um conector;
* **avisos** (laranja):
  * links divididos sem motivo: um link só deveria terminar em um cruzamento, em um nó OD ou onde seus atributos mudam;
  * links cuja vazão a alocação dinâmica não consegue atingir (veja as
    [boas práticas de modelagem](#boas-práticas-de-modelagem)).

A visualização *Links a verificar* mostra então os links com erros em vermelho e os que têm avisos em laranja.

**Mostrar atributos da rede** representa a rede segundo um atributo (largura, velocidade, tipo, vazão...), com rótulos
ao aproximar, ou no seu *Estilo bruto*:

* pedestres: um ponto em cada extremidade dos links de mão dupla, uma seta no fim dos links de sentido único
  (`one_way` preenchido), os conectores tracejados em cinza;
* carros: meia seta do lado direito de cada link.

![Atributos da rede no mapa](images/pt/03_network_map.png)

**Adicionar links**:

* *Editar* (lápis) inicia a edição, com aderência nas extremidades dos links e nos nós OD;
* *Adicionar* (+) digitaliza um link: clique esquerdo para cada vértice, clique direito para terminar, Esc para
  cancelar, Backspace para remover o último vértice. O link recebe os valores da tabela;
* *Salvar* (disquete, vermelho enquanto houver alterações pendentes) salva e encerra a edição.

**Definir propriedades dos links selecionados** grava os valores da tabela nos links selecionados no mapa (células
vazias: sem alteração). Escolher um tipo preenche seus valores padrão.

**Definir padrão para valores ausentes** contém o valor padrão de cada campo por tipo de link. *Aplicar* preenche cada
valor ausente. Seu título dá o número de links com valores ausentes.

**Sentido oposto** (carros) cria o link inverso de cada link selecionado, com os mesmos atributos.

## Gestão da demanda

A aba **Demanda** tem três subabas:

* a **matriz OD**, usada pelas alocações estática e dinâmica;
* os **Perfis** e os **Perfis OD**, que acrescentam a dimensão temporal da alocação dinâmica.

### Matriz OD

As pessoas (ou veículos) de cada origem (linhas) para cada destino (colunas).

![Matriz OD](images/pt/04_demand_od_matrix.png)

* Uma **célula vazia** é um par OD sem demanda; **0** é uma demanda nula registrada. Cada alteração é salva
  imediatamente.
* *Tabelas a partir dos nós OD* cria uma matriz vazia com uma linha e uma coluna por nó OD.
* *Importar arquivo de matriz* lê um arquivo csv, xls, xlsx ou dbf, organizado em **colunas** (origem, destino,
  volume) ou como tabela **quadrada**.
* A primeira linha e a primeira coluna, em azul, são os **totais**: editar um deles escala sua linha ou sua coluna.
* *Ctrl+C* / *Ctrl+V* copiam e colam com uma planilha; *Delete* põe as células em 0.
* *Restaurar a matriz anterior* desfaz as últimas alterações (10 por sessão).
* Clique com o botão direito em um id OD para dar zoom no seu nó, ou para adicionar ou excluir uma linha ou coluna.
* As matrizes grandes são exibidas por janelas de ids OD: digite ids ou intervalos (`12, 20-35`) em *Origens* e
  *Destinos*.
* *Mostrar atributos dos nós* representa no mapa as emissões e atrações dos nós OD.
* *Adicionar nós* digitaliza novos nós OD.
* Quadros laranja listam os ids OD que não estão na camada de nós OD ou que não estão conectados à rede.

### Perfis

Somente alocação dinâmica: como a demanda de um par OD se distribui no tempo.

* Os perfis dão as **partidas**, ou as **chegadas** ao destino (cada caminho sai então mais cedo pelo seu tempo de
  percurso).
* Defina a duração e o passo de tempo dos intervalos.
* *Adicionar perfil* de um tipo: o quanto antes, uniforme, exponencial ou gaussiano.
* As frações são digitadas em % e devem somar 100 % (verde).
* O perfil 0 (o quanto antes: todos no início) não pode ser editado.

![Perfis](images/pt/06_demand_profiles.png)

### Perfis OD

Somente alocação dinâmica: o perfil seguido por cada par OD, organizado como a matriz OD. Os pares sem valor seguem o
perfil 0.

![Perfis OD](images/pt/05_demand_od_profiles.png)

## Cálculos

A aba **Cálculo** define os parâmetros do cenário atual e o executa.

![Aba Cálculo](images/pt/11_run.png)

**Parâmetros estáticos**

* **Algoritmo de escolha de rota**:
  * *Caminho mínimo*, por tempo de viagem ou por distância;
  * *Multicaminhos*: a demanda é dividida entre vários caminhos (veja
    [Multicaminhos](#multicaminhos---comportamento-estático));
  * *Equilíbrio*: ainda não implementado.
* **Salvar arquivo de rotas**: grava as rotas para a aba Resultados. Acima de 10.000 rotas o arquivo não tem geometria
  (muito mais leve) e as rotas não podem ser exibidas no mapa.
* **Usar as rotas forçadas**: exibido quando existem rotas forçadas (veja
  [Seleção de rotas](#seleção-de-rotas)).

**Parâmetros dinâmicos**

* **Usar o Stop & Go**: exibido quando há um stop and go definido (veja
  [Gestão do stop and go](#gestão-do-stop-and-go)).
* O botão da engrenagem abre as **configurações avançadas da simulação**:
  * o **passo de tempo da simulação** e o **tempo máximo de simulação**, automáticos por padrão (veja as
    [boas práticas de modelagem](#boas-práticas-de-modelagem));
  * as densidades dos **níveis de serviço** A a F;
  * *Bloqueada após (passos)*: a simulação para quando ninguém se moveu durante esse número de passos;
  * *Velocidades e vazões em função da densidade*: as
    [curvas vazão / densidade](#relações-vazão-densidade---comportamento-dinâmico);
  * *Suavizar os perfis de demanda* e *Perfis dados como chegadas*;
  * o *comprimento do veículo* (carros).

**Execução**

* *Calcular estático* calcula as rotas e a alocação estática.
* *Calcular dinâmico* acrescenta a alocação dinâmica. Por enquanto ela é limitada a 1.000 pares OD com demanda.
* Marque *Executar vários cenários?* para executar os cenários marcados na lista, cada um com seus próprios parâmetros.

Os cálculos rodam em segundo plano; *Cancelar* para após o cenário em execução. Os resultados substituem os do cálculo
anterior.

## Resultados

A aba **Resultados** mostra os resultados do cenário selecionado. Cada resultado:

* carrega sua camada no grupo `QDynaFlow > results`;
* aplica um estilo a ela e a mostra sozinha entre as camadas de resultados;
* rotula seus valores ao aproximar.

### Resultados estáticos

* *Alocação estática*: pessoas por link.
* *Estática por sentido*: uma linha de cada lado do link.
* *Tempo de esvaziamento estático*: tempo para esvaziar as pessoas alocadas a um link na sua capacidade.

![Resultados estáticos](images/pt/12_results_static.png)

![Alocação estática no mapa](images/pt/12_results_static_map.png)

**Rotas**: os caminhos de um par OD, rotulados com suas pessoas. Busque a origem e o destino, ou percorra os pares com
anterior / próximo. O mapa só se desloca se as rotas não estiverem todas visíveis.

![Rotas de um par OD](images/pt/13_results_routes_map.png)

### Resultados dinâmicos

Aba **Agregado**, por célula:

* *Densidade máx.* e *Densidade no horário de pico*, nas cores dos níveis de serviço;
* *Fila máx.*;
* *Vazão máx.* (*Capacidade máx.* para os carros);
* *Tempo de esvaziamento*.

![Densidade máxima](images/pt/14_results_dynamic_map.png)

Aba **Animado**:

* **Vídeo**: a densidade de cada célula ao longo da simulação, com reproduzir, anterior / próximo e um cursor de tempo.
  * O botão da engrenagem define a velocidade do vídeo, a hora de início do relógio exibido no mapa e os **pontos**
    opcionais que se movem ao longo dos links (rápidos em fluxo livre, quase parados num congestionamento; marcados
    para um novo cenário).
  * Os links de stop and go fechados mostram uma placa de pare.
* **Séries temporais**: a densidade, a fila, a população, a vazão e a velocidade das células selecionadas no mapa, ao
  longo do tempo.

![Resultados animados](images/pt/15_results_animated.png)

![Um quadro do vídeo](images/pt/15_results_animated_map.png)

### Avisos

Um aviso aparece quando:

* as entradas mudaram após o cálculo (os resultados podem estar desatualizados);
* alguns pares OD não tinham rota;
* a rede ficou bloqueada;
* o último cálculo falhou.

Cada quadro tem um botão de ajuda (?) que descreve seus resultados.

# Módulos avançados

O menu *Módulos avançados* mostra ou oculta quatro abas para usuários experientes. Elas ficam ocultas por padrão; a
escolha é mantida.

## Seleção de rotas

A aba **Rotas** mostra o algoritmo de escolha de rota do cenário e dois quadros.

**Rotas atuais**

* *Calcular rotas* executa a escolha de rota e lista os caminhos: origem, destino, pessoas, fração, perfil,
  comprimento, tempo de viagem.
* Selecione um par OD, ou percorra-os com anterior / próximo, para desenhar suas rotas no mapa.

**Rotas forçadas**: caminhos forçados por **pontos intermediários**, que substituem os caminhos do algoritmo para o seu
par OD.

* Escolha a origem, o destino e os pontos intermediários no mapa (clique direito em uma célula, *Escolher no mapa*).
* Dê a cada caminho uma fração e um perfil.
* Um aviso mostra os pares OD cujas frações não somam 100 %: *Completar a fração com o caminho mínimo* dá a fração que
  falta ao algoritmo.

![Aba Rotas](images/pt/09_routes.png)

![Rotas no mapa](images/pt/09_routes_map.png)

## Multicaminhos - Comportamento estático

Com o algoritmo *Multicaminhos* (aba Cálculo), a demanda de cada par OD é dividida entre vários caminhos, por exemplo
60 % / 30 % / 10 %:

1. a primeira fração segue o caminho mínimo;
2. os links que ela carrega ficam mais lentos;
3. a fração seguinte segue o novo caminho mínimo, e assim por diante.

Caminhos idênticos são unidos.

A aba **Comportamento estático** contém as **curvas velocidade / densidade** que tornam mais lentos os links carregados:
a fração da velocidade livre mantida, por tipo de link, em função da densidade estática. A densidade estática é o
número de pessoas alocadas a um link por m² (ou de veículos por km e por faixa), como se toda a demanda estivesse na
rede ao mesmo tempo. Sem curvas, todas as frações seguem o mesmo caminho.

* *Padrão* carrega as curvas do tipo de cenário (curvas BPR para os carros).
* *Importar* e *Exportar* leem e gravam arquivos csv.

![Comportamento estático](images/pt/07_static_behaviour.png)

## Relações vazão densidade - Comportamento dinâmico

A aba **Comportamento dinâmico** contém as **curvas vazão / densidade** da alocação dinâmica. Elas são usadas quando
*Velocidades e vazões em função da densidade* está marcado nas configurações avançadas da simulação.

Para cada tipo de link, um fator multiplica a velocidade e a vazão de uma célula, em função de:

* sua densidade;
* para os pedestres, a fração de pessoas que andam no sentido oposto.

Os carros têm uma curva por tipo de via: diagrama triangular por padrão, Greenshields como alternativa (veja o
[modelo](model.md), em inglês).

![Comportamento dinâmico](images/pt/08_dynamic_behaviour.png)

## Gestão do stop and go

A aba **Stop and go** fecha e abre links em ciclos, para modelar semáforos ou portões que deixam as pessoas passar em
turnos.

1. Selecione links no mapa, digite um id e clique em *Definir o id nos links selecionados*: os links com o mesmo id
   abrem e fecham juntos.
2. Adicione um **ciclo**: nome, início, duração e fim (vazio: até o fim da simulação).
3. Adicione um id a um ciclo. No diagrama de fases, a parte **verde** é o tempo de passagem e a parte **vermelha** o
   tempo de parada: arraste o retângulo verde ou suas bordas para ajustá-los.

Um aviso aparece quando um id está em dois ciclos ativos ao mesmo tempo, ou quando nenhum link tem um id do plano.

Marque *Usar o Stop & Go* na aba Cálculo para aplicar o plano.

![Stop and go](images/pt/10_stop_and_go.png)

# Como ele realmente funciona

As fórmulas e as referências estão na página do [modelo](model.md) (em inglês).

## Alocação estática

Cada par OD segue o seu **caminho mínimo**, em tempo de viagem à velocidade livre (comprimento / velocidade, com a
declividade) ou em distância.

* Com *Multicaminhos*, a alocação é repetida para cada fração; os links carregados pelas frações anteriores ficam mais
  lentos segundo as curvas velocidade / densidade.
* As rotas forçadas substituem os caminhos do seu par OD.

Toda a demanda é colocada nos caminhos de uma só vez, sem tempo: a alocação estática mostra **por onde** as pessoas
passam, não quando.

O **tempo de esvaziamento estático** de um link é o tempo para deixar passar as pessoas alocadas a ele na sua
capacidade: `pessoas / (vazão × largura)`. Ele ignora as filas e as interações, portanto é um limite inferior.

## Alocação dinâmica

A alocação dinâmica é um **modelo de transmissão celular** (*cell transmission model*). Cada link é dividido em
**células** de comprimento `velocidade livre × passo de tempo`: quem anda à velocidade livre atravessa uma célula por
passo de tempo. Uma célula:

* contém no máximo `densidade máx. × largura × comprimento` pessoas (conectores: sem limite);
* deixa sair no máximo `vazão × largura × passo de tempo` pessoas por passo.

A cada passo de tempo:

1. as pessoas entram na rede segundo o seu perfil;
2. cada célula envia suas pessoas para a célula seguinte do seu caminho, dentro da sua capacidade e do espaço livre na
   célula seguinte;
3. formam-se filas onde uma célula não consegue enviar todo mundo.

Quando há pessoas andando nos dois sentidos de um link (mais de 2 % no sentido minoritário), aplica-se a vazão em dois
sentidos. As curvas vazão / densidade e os ciclos de stop and go multiplicam essas capacidades.

A simulação para quando todos chegaram, ou quando ninguém se moveu durante certo número de passos (a rede está
bloqueada, por exemplo por fluxos opostos).

Os resultados dão, por célula, a densidade, a fila e a vazão máximas, o tempo de esvaziamento e o tempo passado em cada
nível de serviço (Fruin para os pedestres, HCM para os carros).

## Boas práticas de modelagem

**Comprimento dos links e passo de tempo.** Um link contém um número inteiro de células, então seu tempo de travessia é
arredondado ao passo de tempo: até meio passo de erro por link.

* Evite dividir links sem motivo (a verificação da rede avisa sobre isso).
* Mantenha o passo de tempo automático, a menos que precise de um mais fino: um passo menor é mais preciso, mas o tempo
  de cálculo e os arquivos de resultados crescem como 1 / passo².

**Passo de tempo automático.** O maior passo redondo (1 s, 2 s, 5 s, 10 s, 15 s, 30 s, 1 min...) que:

* divide os intervalos dos perfis;
* não é maior que o tempo para atravessar os links curtos (5º percentil);
* mantém o erro médio de arredondamento abaixo de 5 %.

O log explica o valor escolhido.

**Tempo máximo de simulação automático.** (maior tempo de esvaziamento estático + maior tempo de viagem + fim dos
perfis) × 1,5. Se ainda houver pessoas na rede no fim, a simulação é executada de novo com 50 % mais tempo (no máximo 4
vezes).

**Capacidade e armazenamento.** Um link deixa passar sua vazão somente se `densidade máx. × velocidade livre ≥ 2 ×
vazão` (carros: `1 / comprimento do veículo` por faixa como densidade máxima).

* Caso contrário, ele deixa passar no máximo `densidade máx. × velocidade livre / 2`, e suas densidades alternam de um
  passo de tempo para o seguinte.
* Exemplo: uma escada a 0,5 m/s com 3 pess./m² deixa passar no máximo 45 pess./m/min, seja qual for a vazão informada.
* A verificação da rede avisa sobre esses links: aumente a densidade máxima ou reduza a vazão.

**Fluxos opostos.** Links estreitos de mão dupla com fluxos fortes nos dois sentidos podem se bloquear mutuamente. O
cálculo então para e lista os links bloqueados e os pares OD afetados.

**Os conectores** só devem ligar os nós OD à rede. Um conector é uma única célula sem limite de armazenamento (ele
representa o exterior), e seu comprimento não entra nos comprimentos nem nos tempos de viagem dos caminhos.

**Demanda não alocada.** Os pares OD sem rota e a demanda de um nó para ele mesmo não são alocados: os resultados dão
seu número.

# Configurações

## Configurações do plugin

*Configurações > Configurações do plugin...* vale para todos os projetos:

* **Modo**: cores *Igual ao QGIS*, *Claro* ou *Escuro* da janela do plugin;
* **Idioma**: *Igual ao QGIS*, *English*, *Français*, *Español*, *Italiano* ou *Português (Brasil)*, aplicado quando o
  plugin reinicia;
* **Grupo de camadas**: o grupo do painel de camadas onde o plugin carrega suas camadas (`QDynaFlow` por padrão).

Elas são salvas na pasta do perfil do QGIS, então são mantidas quando o plugin é atualizado.

![Configurações do plugin](images/pt/20_plugin_settings.png)

## Configurações da simulação

*Configurações > Configurações da simulação...* define a **tolerância de nós** do cenário: extremidades de links mais
próximas que esta distância (5 mm por padrão) são o mesmo nó.

Os parâmetros da alocação dinâmica estão na aba Cálculo (botão da engrenagem).

![Configurações da simulação](images/pt/21_simulation_settings.png)

## Configurações da rede

*Configurações > Configurações da rede...* gerencia os **tipos de link**, com uma aba para os carros e outra para os
pedestres.

* **+** adiciona um tipo:
  * *Novo tipo vazio*: os valores padrão do plugin, sem efeito da densidade;
  * *Copiar do tipo*: os valores padrão e as curvas de um tipo existente.
* A coluna *Valores padrão* define os valores dados aos novos links do tipo.
* A última coluna exclui um tipo (não o conector).
* *Aplicar* salva os tipos nas configurações do plugin (para os novos projetos) e no projeto, e atualiza seus cenários.

![Configurações da rede](images/pt/22_network_settings.png)

## Configurações das matrizes

*Configurações > Configurações das matrizes...* define o formato de arquivo da matriz OD e dos perfis OD:

* csv abaixo de um número de pares OD (1.000 por padrão);
* Parquet acima.

Um cenário é convertido na próxima vez que é aberto.

![Configurações das matrizes](images/pt/23_matrix_settings.png)

## Configurações da simbologia

*Configurações > Configurações da simbologia...* define:

* a escala abaixo da qual os links e os resultados são rotulados (1:10.000 por padrão);
* se mostrar uma camada desmarca as outras camadas QDynaFlow do mesmo tipo de geometria.

![Configurações da simbologia](images/pt/24_symbology_settings.png)

[^src]: **SRC** (sistema de referência de coordenadas): o sistema que liga as coordenadas de uma camada a posições na
    Terra. Ele combina um modelo da Terra (o datum, veja [Datum](https://pt.wikipedia.org/wiki/Datum) na Wikipédia) e,
    para um SRC projetado, uma projeção sobre um plano. O QDynaFlow mede o comprimento dos links nas unidades do SRC do
    projeto, então escolha um SRC *projetado* em metros, como o SRC oficial do seu país. Por exemplo, SIRGAS 2000 /
    UTM no Brasil, como EPSG:31983 (zona 23S, São Paulo e Rio de Janeiro), EPSG:2154 (RGF93 / Lambert-93) na França e
    EPSG:27700 (OSGB36 / British National Grid) no Reino Unido. Evite os SRC geográficos em graus, como EPSG:4326
    (WGS 84).

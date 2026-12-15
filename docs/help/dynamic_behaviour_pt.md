# Comportamento dinâmico: curvas vazão / densidade

Com *Velocidades e vazões em função da densidade* marcado (aba Cálculo, parâmetros dinâmicos), a velocidade e a vazão
de cada célula da alocação dinâmica são multiplicadas a cada passo de tempo por um **fator** lido nestas curvas, uma
por tipo de trecho. O fator depende de

- a **densidade** da célula (linhas, na unidade de densidade do tipo de cenário), e
- a fração de **fluxo oposto** na célula (colunas): as pessoas (veículos) da célula que vão no sentido contrário, em %.
  0 % significa que todos vão no mesmo sentido; 50 % significa tantas pessoas em cada sentido (os dois fluxos se
  freiam ao máximo); 100 % é uma célula onde ninguém vai no sentido considerado. Internamente, os arquivos guardam a
  fração do sentido (0 a 1): a fração de fluxo oposto é `100 x (1 - fração)`.

Sem curva, um tipo de trecho mantém velocidade e vazão constantes.

**Carros**: os links são de sentido único, então não há fluxo oposto entre carros e o fator depende apenas da
densidade. A aba fica então parecida com a estática: uma curva e uma coluna por tipo de via (`flow_density.csv` da
pasta do cenário), sem botões de opção.

## Botões

- **Padrão**: substitui as curvas de todos os tipos de trecho pelas do modelo do tipo de cenário
  (`templates/curves/<type>/dynamic`).
- **Importar...**: substitui as curvas por arquivos csv (vários de uma vez): o formato `flow_density_type_<type>.csv`,
  as densidades na primeira coluna e as frações do sentido na primeira linha; o tipo de trecho é o número após `type_`
  no nome do arquivo, senão o tipo exibido.
- **Exportar...**: salva a curva do tipo de trecho exibido como arquivo csv.
- **Tipo de trecho**: um botão de opção por tipo de trecho da rede ou das curvas; a curva exibida é a do selecionado
  (um tipo sem curva fica em cinza: carregue-a com *Padrão* ou *Importar*). As curvas são carregadas apenas com estes
  botões: a tabela não tem botão para adicionar ou remover uma curva, uma linha ou uma coluna.

Um aviso mostra os tipos de trecho da rede que não têm curva.

## Gráfico e tabela

O gráfico desenha, para o tipo de trecho exibido, uma curva por fração de fluxo oposto, colorida do amarelo (0 %, um
só sentido) ao roxo escuro (o maior fluxo oposto): o fator (Y) em função da densidade (X). A tabela contém os valores;
eles podem ser editados, e copiados (Ctrl+C) e colados (Ctrl+V) de ou para uma planilha (os rótulos e o número de
linhas e colunas não podem ser alterados). Um clique na primeira célula seleciona a tabela inteira. As curvas são
lineares entre as linhas e colunas, e constantes além delas.

## Carros

Os modelos para carros são o diagrama triangular de Newell e Daganzo (alternativa: Greenshields); suas fórmulas e
fontes estão em `docs/model.md` (*Cars: density curves*, em inglês).

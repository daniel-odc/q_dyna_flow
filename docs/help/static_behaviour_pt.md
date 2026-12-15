# Comportamento estático: curvas velocidade / densidade

A escolha de rota deixa mais lentos os trechos que a demanda alocada carrega: a velocidade de um trecho carregado passa
a ser `velocidade livre x fator`, sendo o fator lido nestas curvas na **densidade estática** do trecho (as pessoas ou
veículos alocados a ele por m² para pedestres, por km e faixa para carros, como se toda a demanda estivesse na rede ao
mesmo tempo). Os caminhos seguintes (algoritmo multicaminhos) podem então evitar os trechos carregados. Os tipos de
trecho sem curva mantêm sua velocidade.

## Botões

- **Padrão**: substitui as curvas pelas do modelo do tipo de cenário (`templates/curves/<type>/static`).
- **Importar...**: substitui as curvas pelas de um arquivo csv: as densidades na primeira coluna, uma coluna por tipo de
  trecho (o formato `speed_curves.csv` da pasta de um cenário).
- **Exportar...**: salva as curvas como arquivo csv.

Um aviso mostra os tipos de trecho da rede (sem os conectores nem os links ignorados) que não têm coluna.

## Gráfico e tabela

O gráfico desenha uma curva por tipo de trecho: a fração da velocidade livre mantida (Y) em função da densidade (X). A
tabela contém os valores, na unidade de densidade do tipo de cenário; as curvas são lineares entre suas linhas e
constantes além delas. Os valores podem ser editados, e copiados (Ctrl+C) e colados (Ctrl+V) de ou para uma planilha;
os rótulos e o número de linhas e colunas não podem ser alterados (não há botão para adicioná-los ou removê-los): as
curvas são carregadas com *Padrão* e *Importar...*. Um clique na primeira célula seleciona a tabela inteira.

## Carros

Os modelos para carros são curvas BPR (Bureau of Public Roads, 1964) dos tipos de via 1 a 4; suas fórmulas e fontes
estão em `docs/model.md` (*Cars: density curves*, em inglês).

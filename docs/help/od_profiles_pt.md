# Perfis OD

> **Apenas alocação dinâmica.** Os perfis OD são usados pela alocação dinâmica, não pela alocação estática (escolha de
> rota e volumes estáticos). Se você só executa alocações estáticas, pode ignorar esta aba e a aba *Perfis*.

Cada célula dá o **perfil de partida** seguido pela demanda de um par OD (origem nas linhas, destino nas colunas): o ID
de um perfil da aba *Perfis*, ou seja, como a demanda do par se distribui no tempo.

- **0** (padrão): o perfil o quanto antes, toda a demanda do par sai assim que pode (no início).
- **1, 2...**: os perfis adicionados na aba *Perfis*. Um ID não definido lá é exibido em vermelho.

Abaixo da tabela, os avisos: perfis usados aqui mas não definidos na aba *Perfis* (vermelho), perfis definidos lá mas
não seguidos por nenhum par OD (laranja).

A tabela tem sempre a forma da matriz OD: linhas e colunas são adicionadas ou removidas com as da matriz (novos pares
OD: perfil 0). Quando perfis são movidos ou excluídos na aba *Perfis*, os IDs das células os acompanham.

## Edição

- Digite um ID de perfil em uma célula (vazio: 0).
- *Ctrl+C* copia as células selecionadas (para colá-las em uma planilha); *Ctrl+V* cola a partir da célula atual um
  bloco copiado de uma planilha; *Delete* zera as células selecionadas.
- **Clique direito no cabeçalho de uma origem (linha) ou destino (coluna)** > *Aplicar perfil a todos os destinos...*
  (origens para uma coluna): escolha um perfil na lista, ele é aplicado à linha (coluna) inteira, inclusive aos pares
  OD não exibidos quando a tabela é uma parte de uma matriz grande.
- **Restaurar os perfis OD anteriores**: os perfis OD como salvos antes da última alteração, uma alteração para trás
  por clique (as 10 últimas alterações da sessão).

Para uma matriz grande, a tabela mostra uma janela das 100 primeiras origens x 100 destinos (ids OD crescentes); as
caixas de busca *Origens* e *Destinos* funcionam como na aba *Matriz OD* (um id OD, ou ids e intervalos, e depois
*Mostrar*).

O perfil das rotas forçadas (aba Rotas) de um par OD segue seu perfil OD: mudar o perfil OD de um par muda o perfil de
suas rotas forçadas.

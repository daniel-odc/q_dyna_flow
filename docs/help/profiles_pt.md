# Perfis

> **Apenas alocação dinâmica.** Os perfis dizem *quando* a demanda entra na rede: são usados pela alocação dinâmica,
> não pela alocação estática (escolha de rota e volumes estáticos). Se você só executa alocações estáticas, pode
> ignorar esta aba e a aba *Perfis OD*.

Um perfil distribui no tempo a demanda de um par OD: uma coluna por intervalo de tempo, a fração da demanda que entra
durante o intervalo, em %. Cada par OD segue um perfil, escolhido na aba *Perfis OD*.

## Opções (primeira linha)

- **Partidas / Chegadas**: os perfis dão as partidas das origens, ou as chegadas aos destinos. Com *Chegadas*, cada
  caminho sai mais cedo pelo seu tempo de percurso para que sua demanda chegue como informado (opção da aba Cálculo
  *Perfis dados como chegadas*, marcada junto).
- **Partidas durante** (ou *Chegadas durante*): duração dos perfis, em horas, minutos ou segundos.
- **Passo de tempo**: duração de cada intervalo (uma coluna cada), na unidade da duração ou em uma menor. Não deve ser
  menor que o passo de tempo da simulação (aba Cálculo).

Mudar a duração ou o passo de tempo reamostra os perfis: cada fração é distribuída de forma uniforme no seu intervalo.
Com uma duração menor, a demanda que fica além dela é perdida (seu perfil soma então menos de 100 %).

## Perfis

- O **perfil 0** é sempre **o quanto antes**: toda a demanda no início. É o perfil padrão dos pares OD e não pode ser
  editado.
- **Adicionar perfil** adiciona um perfil do **Tipo de perfil** escolhido:
  - *O quanto antes*: 100 % no primeiro intervalo;
  - *Uniforme*: a mesma fração em cada intervalo;
  - *Exponencial*: decrescente, a maior parte da demanda no início;
  - *Gaussiano*: um sino centrado no meio da duração.
- Os valores podem ser editados depois: são **porcentagens** (digite `20` para 20 %, `0.5` para 0,5 %). A coluna
  **Soma** fica verde em 100 %, vermelha caso contrário.
- **Copiar / colar**: selecione células e pressione *Ctrl+C* para colá-las em uma planilha (como porcentagens);
  selecione uma célula e pressione *Ctrl+V* para colar a partir dela um bloco de porcentagens (o perfil 0 e as somas
  não são colados); *Delete* coloca 0 % nas células selecionadas. A coluna *Soma* não é copiada.
- **Clique direito em um id de perfil**:
  - *Ajustar para 100 %*: os valores escalados para somar 100 %, mantendo sua distribuição;
  - *Mover para cima* / *Mover para baixo*: o perfil renumerado (o perfil 0 continua o primeiro);
  - *Excluir perfil*: os pares OD que o seguiam passam a seguir o perfil 0, os perfis seguintes sobem uma posição.

  Os perfis OD acompanham os novos números.

## Gráfico e avisos

O gráfico mostra os perfis (exceto o perfil 0) em função do tempo; o divisor entre a tabela e o gráfico pode ser
movido. Abaixo, os avisos: perfis usados nos *Perfis OD* mas não definidos aqui (vermelho), perfis definidos aqui mas
não seguidos por nenhum par OD (laranja).

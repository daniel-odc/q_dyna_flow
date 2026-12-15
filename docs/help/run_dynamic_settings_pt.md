# Configurações avançadas da alocação dinâmica

Os valores habituais servem para a maioria dos cenários: altere-os apenas para um estudo específico.

- **Níveis de serviço A a F**: as densidades superiores dos níveis de serviço A a F, separadas por vírgulas (além de
  F: Q), na unidade de densidade do tipo de cenário. Elas apenas colorem os resultados (aba *Resultados*) e dão as
  frações de pessoas x tempo por nível no resumo.
- **Bloqueada após (passos)**: número de passos sem nenhum movimento após o qual a rede é considerada bloqueada (por
  exemplo, dois fluxos opostos presos em um trecho): o cálculo para com a rede bloqueada.
- **Velocidades e vazões em função da densidade**: a velocidade e a vazão dos trechos dependem da densidade, com as
  curvas vazão / densidade do módulo *Comportamento dinâmico*. Desmarcado: velocidade e vazão constantes. Precisa de
  pelo menos uma curva.
- **Suavizar os perfis de demanda**: a demanda varia linearmente dentro de cada intervalo dos perfis. Desmarcado: ela
  é constante dentro de cada intervalo.
- **Perfis dados como chegadas**: os perfis dão as chegadas aos destinos: cada caminho sai mais cedo pelo seu tempo de
  percurso. É a mesma opção que *Chegadas* na aba *Perfis*.
- **Comprimento do veículo** (cenários de carros): comprimento médio de um veículo em fila, espaçamento incluído: a
  densidade máxima de um trecho é um veículo por faixa a cada esse comprimento.

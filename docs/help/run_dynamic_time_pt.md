# Passo de tempo da simulação e tempo máximo de simulação

Ficam no topo das *Configurações avançadas da alocação dinâmica* (botão *Configurações* do quadro *Parâmetros dinâmicos*). Cada
um é calculado a cada cálculo dinâmico (*Automático*, marcado por padrão) ou definido à mão (desmarque *Automático*); o
botão *Padrão* ao lado de cada um (setas circulares) calcula agora o valor padrão, a partir das rotas e dos perfis, e
marca *Automático* de novo. Os valores exibidos são os do último cálculo, ou os recém-calculados. São escritos `H:mm:ss`
(`H:mm:ss.zzz` para o passo de tempo), as horas sem limite.

**Tempo máximo de simulação** (automático)

As rotas são calculadas primeiro, depois

> tempo máximo de simulação = (**esvaziamento** + **percurso** + **entradas**) x **coeficiente**

* *esvaziamento*: o maior tempo de esvaziamento estático dos trechos (pessoas alocadas a um trecho / sua vazão máxima);
* *percurso*: o maior tempo de percurso de um caminho em velocidade livre, sem os conectores;
* *entradas*: o fim do último intervalo dos perfis de demanda usados pelos caminhos com demanda (quando os perfis são
  chegadas, mais a diferença entre o maior e o menor tempo de percurso);
* *coeficiente*: 1,5 por padrão (configurações avançadas), margem para o congestionamento que os três tempos não veem.

A simulação para assim que a rede fica vazia (o *tempo de esvaziamento* dos resultados). Se ainda houver pessoas na
rede no fim de um tempo máximo de simulação automático, a simulação é executada de novo com um tempo 50 % maior (no
máximo 4 vezes). Um tempo máximo de simulação definido à mão é mantido: o cálculo então indica um erro e o tempo precisa
ser aumentado. Um valor grande demais não deixa mais lento um cálculo que termina antes.

**Passo de tempo da simulação** (automático)

A resolução temporal da alocação dinâmica: as células da rede têm **"velocidade livre x passo de tempo" de
comprimento**, e um trecho contém tantas células quantas couberem no seu comprimento (pelo menos uma). O tempo para
percorrer um trecho é portanto arredondado para um múltiplo do passo: um erro de até meio passo por trecho. Um passo
menor é mais preciso, mas o cálculo, a memória e os arquivos de resultados crescem como 1 / passo² (células x passos). O
passo automático é o maior passo "redondo" que

1. é de pelo menos 1 s (um passo menor fica a seu critério, à mão, no mínimo 0,1 s) e não tem limite superior: os
   passos considerados vão de 1 s a um dia (1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30 segundos, minutos e horas): um passo
   de tempo de 30 minutos serve para trens atravessando um continente;
2. divide o intervalo dos perfis de demanda (a demanda entra em passos inteiros),
3. não é maior que o tempo para percorrer os trechos curtos (o 5º percentil dos trechos usados; o mais curto aparece no
   registro),
4. mantém o erro médio de arredondamento dos trechos (ponderado pelo seu tempo de percurso) abaixo de 5 %;

se isso der mais de 20 milhões de células x passos, ele toma os passos maiores seguintes enquanto ainda servirem para os
trechos curtos (o erro fica então maior: o registro o informa, com o número de células e de passos). Os 5 %, os 20
milhões e os outros parâmetros estão no início de `engine/time_settings.py`.

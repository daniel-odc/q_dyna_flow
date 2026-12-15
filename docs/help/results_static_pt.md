# Resultados estáticos

A alocação estática (escolha de rota) coloca toda a demanda de cada par OD no(s) seu(s) caminho(s), sem tempo: ela
mostra **para onde as pessoas vão**, não quando. Seus resultados são gravados por *Calcular estático* ou *Calcular
dinâmico* (aba Cálculo). Cada botão de opção carrega a camada do cenário selecionado na lista de cenários (se ainda não
estiver no mapa), aplica seu estilo e a exibe sozinha entre as camadas de resultados; os trechos são rotulados com seu
valor abaixo da escala definida nas configurações da simbologia (a mesma escala dos rótulos da aba Rede).

## Resultados

- **Alocação estática**: as pessoas alocadas a cada trecho pela escolha de rota, ambos os sentidos juntos (campo
  `static`).
- **Estática por sentido**: as pessoas alocadas a cada trecho em cada sentido, desenhadas de cada lado do trecho
  (campos `static_d1`, no sentido de digitalização do trecho, e `static_d2`, o oposto). Um sentido que ninguém toma não
  é desenhado.
- **Tempo de esvaziamento estático**: o tempo necessário para esvaziar as pessoas alocadas a um trecho na sua vazão
  máxima (campo `static_clearance_time`, em segundos): `pessoas / (vazão x largura)`. A vazão de mão dupla é usada
  quando o sentido minoritário leva mais de 2 % das pessoas. Os conectores não têm. É um limite inferior do tempo que o
  trecho leva na simulação (sem filas, sem interação entre os trechos).

## Rotas

Disponível se o cálculo salvou as rotas (*Salvar arquivo de rotas* marcado na aba Cálculo) e há no máximo 10 000 delas
(acima disso, o arquivo de rotas não tem geometria).

O botão de opção **Rotas** mostra o quadro abaixo e substitui os outros resultados no mapa (escolher outro resultado
esconde as rotas). Ele mostra os caminhos de um par OD, mantendo o zoom do mapa quando estão todos visíveis (senão o
mapa se desloca até eles): linhas vermelhas com uma ponta de seta no fim (o destino), cada uma rotulada com as pessoas
que a tomam (a demanda do par OD vezes a fração do caminho).

- Digite nas caixas **Origem** e **Destino** para buscá-los (escolher uma origem lista seus destinos e mostra o
  primeiro).
- Os botões **anterior** e **próximo** percorrem os pares OD um a um (o primeiro vem depois do último).

O texto abaixo das caixas dá a posição do par na lista, suas pessoas e seu número de caminhos.

## Avisos

- *As entradas mudaram após este cálculo*: um arquivo do cenário (matriz OD, perfis, curvas, configurações...) ou uma de
  suas camadas foi modificado após a gravação dos resultados. Eles continuam exibidos, mas podem não corresponder às
  entradas atuais: execute o cenário novamente.
- Pares OD sem rota, ou de um nó para ele mesmo: suas pessoas **não são alocadas**, os pares são listados.
- *O último cálculo falhou*: os resultados exibidos são os do cálculo anterior.

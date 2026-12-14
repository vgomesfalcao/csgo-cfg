# Diagnóstico

Números calculados a partir das demos. "Colegas" são os outros jogadores do mesmo time nas mesmas partidas. As medidas de visibilidade usam o sinal aproximado `approximate_spotted_by` gravado na demo; reação e posição de mira são aproximadas (resolução de ~31 ms).

## Ponto de partida (33 partidas, até 07/12/2026)

| Métrica | Você | Colegas |
|---|---|---|
| Reação (inimigo aparece → 1º tiro, mediana) | 203 ms | ~155 ms |
| Acerto do 1º tiro de fuzil | 15,7% | ~19% |
| Acerto do 2º ao 4º tiro | ~19% | ~23% |
| Spray longo (5º tiro em diante) | ~14% | ~13% (ponto forte) |
| Acertos que pegam na cabeça | ~20% | ~15% (ponto forte) |
| Tiros de fuzil dados andando | ~21% | ~16% |
| Mortes por ser visto antes ou sem ver | 44% | 38,5% |
| Duelos justos (os dois se veem juntos) | 50% | 48% |
| Erro de mira lateral ao ver o inimigo | 2,6° | 1,9° |
| Erro de mira na altura | 1,4° | 1,2° |

## O que está confirmado

1. **Ser visto antes é o maior defeito.** 44% contra 38,5%, pior em 23 de 32 partidas (teste de sinal, p ≈ 0,02).
2. **No duelo justo você empata com todo mundo (50%).** As derrotas vêm de entrar em duelo em desvantagem: chegando devagar num inimigo parado que segura o ângulo, você ganha só 38%.
3. **A velocidade de chegada decide a reação.** Parado: ~94–125 ms. Correndo: ~230–270 ms. Um amigo de referência (~23 mil de rating, jogando em 60 Hz e com menos de 100 FPS) chega parado ou devagar em ~62% das vezes e reage em ~94 ms parado.
4. **O equipamento não é a explicação.** O monitor do FPS mostrou queda de 5 a 12% ao longo da partida, sem relação clara com as quedas de desempenho. O amigo de referência joga em condição igual ou pior.
5. **A mira se sustenta contra lobbies mais fortes.** Contra 14–16 mil de rating, o acerto com fuzil ficou igual ao dos adversários.

## Padrões sob pressão

- **Depois de perder round, os tiros andando sobem** (ex.: 18% depois de ganhar contra 31% depois de perder).
- **Nervosismo leva a dois extremos:** acelerar demais (atirar andando, abrir o round morrendo, entrar correndo em quem segura) ou travar (andar devagar quando deveria correr para trocar ou proteger o desarme; errar pulo, bater em parede).
- **Cansaço:** a 5ª partida da noite desabou (reação 305 ms, 1º tiro 5%). Limite de 3 a 4 partidas por sessão.
- **Lobby muito acima do nível** (amigos de 15–16 mil, ~5 a 7 mil pontos acima): perder ali não mede evolução.

## TR x CT

- **TR (e pós-plant):** melhor desempenho. Kills no meio e no fim do round (de 32 a 95 s), entrando em segundo, trocando e segurando ângulo depois da bomba. Clutch 1x4 na Mirage (14/12): os inimigos vieram um de cada vez até você, parado no Meio, com a mira a 0,5° do alvo.
- **CT:** mortes cedo (27 a 34 s) em posição de briga (Janela, Connector, Underpass, Beco lateral), com arma de eco e sendo visto antes (AWP nos Apartamentos). Como âncora, o ADR baixo vem do papel; o erro é sair do bomb para caçar ou girar sem informação, justo quando o bomb é atacado.
- **O ângulo "piorando" no CT** vinha de poucos duelos: um ângulo não checado (Escada, vindo pelo Connector) e um duelo aceito cego de flash contra quem atravessava aberto. Medido em metros, o resto ficou igual ao TR.

## O que não se confirmou (retirado)

- "A mira piora ao longo da partida": só 12 de 22 partidas, praticamente cara ou coroa.
- "A 2ª partida da sessão é sempre pior": deixou de aparecer com mais dados.
- "A placa de vídeo causa a queda": o monitor não confirmou.

## Rating

- Começo no CS2: ~12 mil. Mínimo recente: ~7,3 mil (08/12/2026). Na faixa de 8,4 a 9,9 mil em dezembro, subindo rápido, o que indica rating abaixo do nível real (~10–11 mil).
- Referência informal da comunidade: AK2 (Master Guardian II) do CS:GO ≈ 10–12 mil no Premier. Não é tabela oficial.

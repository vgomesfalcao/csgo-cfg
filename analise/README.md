# Análise de desempenho no CS2

Material reunido a partir da análise das demos de partidas (set/2025 a dez/2026): diagnóstico, plano de treino, histórico das partidas e as ferramentas usadas para medir.

| Arquivo | Conteúdo |
|---|---|
| [diagnostico.md](diagnostico.md) | O que os números mostram: pontos fortes, pontos fracos, padrões sob pressão, TR x CT |
| [plano-de-treino.md](plano-de-treino.md) | Rotina diária, regras de partida, metas e como medir |
| [historico-partidas.md](historico-partidas.md) | Partidas analisadas, com as métricas acompanhadas |
| [ferramentas.md](ferramentas.md) | Como as demos são analisadas, gravação de vídeo, monitor de FPS e os scripts |
| [scripts/](scripts/) | Scripts Python (análise de demo) e PowerShell (PC de casa) |

## Resumo em uma tela

- **A mira não é o problema principal.** Acerto com fuzil e mira na cabeça ficam iguais ou acima dos colegas, inclusive contra lobbies de 14 a 16 mil.
- **O maior defeito confirmado é ser visto antes:** cerca de 44% das mortes são para quem viu primeiro, contra 38% dos colegas (pior em 23 de 32 partidas).
- **Chegar parado ou devagar no duelo muda tudo:** reação de ~100 ms parado contra ~270 ms chegando correndo.
- **Sob pressão (depois de perder round, com amigos de nível alto, cansado) o padrão volta:** tiros andando sobem, aparece a pressa e a morte abrindo o round.
- **Rende muito segurando ângulo** (pós-plant, segundo a entrar, troca, clutch). Sofre quando precisa ir buscar a briga cedo (CT agressivo no meio).
- **Últimas partidas (13 e 14/12/2026):** metas de tiros andando (12–15%) e de 1º tiro (23–28%) batidas nas três.

## Para retomar a análise numa sessão nova

1. Baixe as demos novas no CS2 (Assistir → Suas partidas). Elas ficam em `game\csgo\replays` no PC de casa.
2. Os scripts e o ambiente Python ficam em `C:\Tools\csrec` no PC de casa (veja [ferramentas.md](ferramentas.md)).
3. Compare as métricas novas com a tabela de [historico-partidas.md](historico-partidas.md) e as metas de [plano-de-treino.md](plano-de-treino.md).

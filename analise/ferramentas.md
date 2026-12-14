# Ferramentas

Tudo roda no PC de casa (Windows), acessado por SSH.

## Pastas no PC de casa

| Caminho | O quê |
|---|---|
| `...\Counter-Strike Global Offensive\game\csgo\replays` | Demos baixadas (`match730_<id>.dem`) e `.dem.info` (data e hora reais da partida) |
| `C:\Tools\csrec\venv` | Python com `demoparser2` e `pandas` |
| `C:\Tools\csrec\*.py` | Scripts de análise (cópia em [scripts/demo](scripts/demo)) |
| `C:\Tools\csrec\logs` | Registros do monitor: `frames_*.csv` (PresentMon), `gpu_*.csv` (nvidia-smi), `vram_*.csv` |
| `C:\Tools\HLAE` | HLAE + FFmpeg, para gravar vídeo da demo |
| `C:\Tools\PresentMon` | PresentMon, para FPS e tempo de quadro |

## Scripts de análise de demo ([scripts/demo](scripts/demo))

Rodar com `C:\Tools\csrec\venv\Scripts\python.exe <script> ...`. Os que terminam em `_p` recebem `<steamid> <id da partida> [<id> ...]`.

| Script | Saída |
|---|---|
| `info_t.py` | Data e hora real de cada partida (lê os `.dem.info`) |
| `team.py <ids>` | Rating, K/D e ADR de cada jogador, média do time e dos adversários |
| `full1_p.py` | K/D/A, ADR, KAST, aberturas, dano com granada, mortes com granada, tiros andando, comparação com colegas |
| `aim_p.py` | Acerto por arma, 1º tiro, rajada, cabeça, duelos, posição de mira, reação |
| `deaths2_p.py` | Cada morte classificada: visto antes, quem atirou primeiro, correndo para inimigo parado, vida baixa, isolado |
| `duel.py <id>` | Cada duelo (kill ou morte) com reação, mira, distância, tiros e acertos dos dois |
| `duelspeed.py` | Vitória em duelos justos por velocidade sua e do inimigo |
| `aim_spd.py` | Velocidade ao ver o inimigo (parado / devagar / correndo) e reação em cada caso |
| `rr.py <arquivo.dem>` | Round a round: resultado, kills, dano e % de tiros andando |
| `rx.py <tick> <nome>` | Linha do tempo quadro a quadro de uma morte |
| `side.py`, `ct.py`, `style.py`, `whyct1.py` | Análises pontuais (TR x CT, posições, estilo do CT inimigo, mira em metros). Trocar o id da partida no código |
| `trend.py` | Métricas por fase da partida |

## Gravar vídeo de uma demo ([scripts/casapc](scripts/casapc))

1. Escreva um `.cfg` na pasta `cfg` do CS2 como [exemplo_gravacao.cfg](scripts/casapc/exemplo_gravacao.cfg): `mirv_streams` com saída libx264 a 60 fps, `mirv_cmd addAtTick` para seguir o jogador (`spec_player <user_id + 1>`) e iniciar e parar a gravação, e `playdemo replays/<arquivo>` no fim.
2. `run.ps1 <nome do cfg>` abre o CS2 pelo HLAE na sessão do usuário (tarefa agendada interativa).
3. Comprimir e juntar o áudio: `ffmpeg -i video.mp4 -i audio.wav -vf scale=1920:1080 -c:v libx264 -crf 24 -c:a aac ...`.

Observações:
- O NVENC não funciona com o driver da GTX 960; usar libx264.
- Demos de versões antigas do CS2 não abrem (`NETWORK_DISCONNECT_REPLAY_INCOMPATIBLE`), mas o `demoparser2` lê normalmente.
- `spec_player_by_accountid` não funcionou; `spec_player <user_id + 1>` funciona.

## Monitor de FPS e GPU

[watch.ps1](scripts/casapc/watch.ps1) roda em segundo plano pela tarefa agendada **Monitor CS2** (ao entrar no Windows): quando o `cs2.exe` abre, grava PresentMon, nvidia-smi e o uso de VRAM em `C:\Tools\csrec\logs`, e apaga registros com mais de 30 dias. [fps_log.py](scripts/casapc/fps_log.py) resume FPS, 1% low, engasgos, temperatura e VRAM por minuto. Para alinhar com a partida, use a hora real do `.dem.info` (a hora de download da demo não serve).

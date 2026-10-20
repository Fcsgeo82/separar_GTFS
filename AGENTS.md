# AGENTS.md — Memória de sessão (Separador GTFS)

Arquivo auto-carregado em toda sessão. Mantenha atualizado e conciso.
Para histórico detalhado, ver `.opencode/memory.md`.

## Projeto

Recortam um arquivo GTFS (`GTFS.zip`) por lista de linhas (`route_short_name`),
mantendo integridade referencial em cascata, e geram novos zips filtrados.
Linguagem: Python 3.8+ · dependência: `pandas` (apenas).

## Scripts

- `1_extract_gtfs.py` — filtragem por inclusão. Lê `GTFS.zip`, mantém as rotas
  da lista `target_routes` e grava `GTFS_Filtrado.zip`. Suporta configuração via
  dicionário `_config` e parâmetro `CALENDARIOS_ALVO` (filtrando por `service_id`,
  ex.: `["EXCEP"]`, `["U", "S", "D"]` ou vazio para todos).
  Remove viagens com "garagem" (case-insensitive) em `trip_headsign` ou
  `trip_short_name`. Função `filter_gtfs(_config=None)`.
- `2_remove_gtfs.py` — filtragem por exclusão. Lê `GTFS.zip`, remove as rotas
  da lista `removed_routes` e grava `GTFS_SemRotas.zip`. Função `remove_gtfs()`.

Ambos fazem duas passadas: (1) identificar IDs válidos (routes → trips →
stop_times → stops), (2) reescrever cada `.txt` filtrado; arquivos não-`.txt`
são copiados integralmente. E/S 100% em memória (`io.BytesIO` + `zipfile`).

## Convenções

- Todas as strings lidas com `dtype=str` (evita perda de zeros à esquerda em IDs).
- Docs e comentários em português.
- Tabelas relacionadas: trips, stop_times, stops, shapes, calendar,
  calendar_dates, frequencies, transfers, fare_rules, fare_attributes.
- Rotas-alvo de `1_extract_gtfs.py` estão organizadas em etapas nos comentários
  do topo do arquivo (GTU, TUSE, Etapa 01, Etapa 02) — usar essas listas como
  referência ao alterar `target_routes`.
- O README.md cita `extract_gtfs.py`, mas o arquivo real é `1_extract_gtfs.py`.

## Memória: como usar

- Sessão começa: ler `AGENTS.md` (já carregado) e, se pedido, `.opencode/memory.md`.
- Ao terminar tarefa relevante: atualizar `AGENTS.md` (estado atual) e
  `.opencode/memory.md` (histórico) antes de encerrar.
- NUNCA registrar segredos/credenciais nestes arquivos.
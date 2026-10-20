# Memória de longo prazo — Separador GTFS

Registro de decisões, histórico e contexto detalhado. Complementa o `AGENTS.md`
(que é o resumo auto-carregado). Preferência: adicionar entradas no topo, datadas.

---

## 2026-09-16 — Parâmetro CALENDARIOS_ALVO em 1_extract_gtfs.py

- Adicionado o parâmetro `CALENDARIOS_ALVO` e suporte ao dicionário `_config` em `1_extract_gtfs.py`.
- Permite filtrar viagens por `service_id` (ex.: `["EXCEP"]` para apenas excepcionalidades, `["U", "S", "D"]` para linhas regulares, ou lista vazia `[]` para ambos/todos).
- As rotas em `routes.txt`, tarifas e calendários agora são estritamente sincronizados com as viagens sobreviventes.
- `_config` pode ser passado diretamente para `filter_gtfs(_config)` ou injetado via módulo/globals.
- Atualizado `.gitignore` para ignorar `GTFS_SemRotas.zip` e `__pycache__/`.

## 2026-08-28 — Expansão do banco de memória para toda C:\github_repositories

- Criados `AGENTS.md` + `.opencode/memory.md` em 35 projetos da pasta
  `C:\github_repositories`, seguindo o padrão deste repositório.
- `AGENTS.md` preexistentes preservados (`cadastro_RIO_SQLite`,
  `everything-claude-code`, `free-claude-code`, `jarvis_ANTIGO`) — só ganharam `memory.md`.
- Descobertas/anomalias:
  - `Monitoramento_Fluxo_Embarques_Onibus` não existe em disco; o real é
    `Monitoramento_Fluxo_Embarques_Onibus_antigo`.
  - `relatorio_bot_telegram` e `env_desenvolvimento` não são projetos (vazia / venv) — sem arquivos.
  - `sqlite-src-3510300` é fonte de terceiros — pulado.
  - `Nova pasta` na verdade contém auditoria MAD de linhas do Rio.

## 2026-08-27 — Criação do banco de memória

- Criados `AGENTS.md` (auto-carregado) e `.opencode/memory.md` (histórico).
- Objetivo: persistir contexto entre sessões do opencode.

## Contexto levantado na criação

### Estado do repositório
- `1_extract_gtfs.py` e `2_remove_gtfs.py` são as duas ferramentas ativas.
- `target_routes` em `1_extract_gtfs.py` está atualmente definido como o conjunto
  da "Etapa 01" + rota `998`: GTU + TUSE (grupo de 24 linhas/variantes).
- Existe nos comentários uma lista maior ("Etapa 02", ~140 entradas) que o README
  descreve como produção (64 linhas + variantes SN/SV/SD). Discrepância a resolver:
  o README e o código divergem sobre quais rotas são de fato geradas.

### Reduções reportadas (implementation_plan.md, parseador de inclusão)
- routes 417 → 107 · trips 24.939 → 9.919 (109 viagens de garagem removidas)
- stops 8.475 → 2.961 · stop_times 1.276.124 → 469.335
- shapes 315.753 → 75.538 · frequencies 24.604 → 9.914

### Resultados em arquivos abertos
- Toda a base rotas → trips → stop_times: a cadeia de limpeza funciona por
  conjuntos de IDs (`valid_*`), não por recálculo na Pass 2 — por isso `trips.txt`
  usa `valid_trip_ids` diretamente.

## Anotações úteis
- pipeline de qualidade mental pra futuras execuções:
  1. sempre rodar com venv ativado → `python .\venv\Scripts\Activate.ps1`
  2. `pip install -r requirements.txt` se `pandas` não estiver presente
  3. `python 1_extract_gtfs.py` para o zip filtrado.
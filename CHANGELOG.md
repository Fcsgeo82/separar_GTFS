# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado no [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/).

## [1.2.0] - 2026-09-16

### Adicionado
- Parâmetro `CALENDARIOS_ALVO` no script `1_extract_gtfs.py` (com suporte a configuração por `_config.get("CALENDARIOS_ALVO", ["EXCEP"])`), permitindo filtrar por tipos de viagem através de `service_id` (ex.: apenas excepcionais `["EXCEP"]`, linhas regulares `["U", "S", "D"]`, ou ambos/todos caso a lista esteja vazia).
- Parâmetro `_config` opcional na função `filter_gtfs(_config=None)` permitindo configuração dinâmica via dicionário externo ou fallback direto via `globals()`.

### Alterado
- A gravação de `routes.txt` agora é sincronizada com as viagens sobreviventes aos filtros de calendário e garagem, evitando manter rotas órfãs sem viagens.

---

## [1.1.0] - 2026-07-08

### Adicionado
- Filtro de exclusão de viagens de garagem: qualquer viagem (`trip`) que contenha a palavra "garagem" (case-insensitive) no letreiro (`trip_headsign`) ou no nome curto (`trip_short_name`) agora é removida do arquivo de viagens e de suas dependências (`stop_times`, `shapes`, etc.).

### Alterado
- Otimização do processamento na gravação do `trips.txt`: agora a filtragem utiliza a lista indexada de `trip_id` gerada na primeira passada, garantindo consistência total com a exclusão de garagens.

---

## [1.0.0] - 2026-07-08

### Adicionado
- Versão inicial do script `extract_gtfs.py` para recortar um arquivo GTFS com base em uma lista de linhas configurada.
- Mecanismo de filtragem em cascata para dependências (viagens, horários, paradas, formas, calendário e frequências).
- Compactação e descompactação em memória via biblioteca nativa `zipfile` para melhor desempenho de E/S.

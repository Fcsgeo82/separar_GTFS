# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado no [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/).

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

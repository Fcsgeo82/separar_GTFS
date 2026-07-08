# Implementation Plan: GTFS Route Extractor

## Overview
Script em Python desenvolvido para recortar um arquivo GTFS original (`GTFS.zip`), extraindo apenas as linhas (routes) desejadas e limpando viagens associadas a garagens, produzindo um novo arquivo compactado (`GTFS_Filtrado.zip`) consistente.

## Requirements
- Ler o arquivo `GTFS.zip` da pasta do projeto.
- Filtrar rotas com base na lista de 64 `route_short_name` fornecida.
- **Estratégia do Filtro de Garagem**: Filtrar e excluir todas as viagens (`trips`) que correspondam a deslocamentos não comerciais para garagens.
- Manter a integridade referencial: filtrar de forma encadeada `trips`, `stop_times`, `stops`, `shapes`, `calendar`, `calendar_dates`, `frequencies`, `transfers`, `fare_rules` e `fare_attributes`.
- Gravar o resultado em um novo zip compactado (`GTFS_Filtrado.zip`).

## Estratégia de Filtragem de Garagem
Para remover as viagens de garagem, aplicamos uma filtragem por palavra-chave insensível a maiúsculas/minúsculas (*case-insensitive*) nos campos de texto da viagem. 

### Implementação Técnica:
1. **Passo 1 (Identificação)**:
   Durante a primeira passada de identificação de IDs de rotas, filtramos as viagens (`trips.txt`) cruzando o `route_id`. Logo após, aplicamos a exclusão:
   ```python
   # Exclui viagens que contenham 'garagem' no letreiro (headsign) ou nome curto
   if 'trip_headsign' in filtered_trips.columns:
       filtered_trips = filtered_trips[~filtered_trips['trip_headsign'].str.contains('garagem', case=False, na=False)]
   if 'trip_short_name' in filtered_trips.columns:
       filtered_trips = filtered_trips[~filtered_trips['trip_short_name'].str.contains('garagem', case=False, na=False)]
   ```
2. **Passo 2 (Propagação)**:
   Apenas os `trip_id`s resultantes dessa filtragem são armazenados no conjunto `valid_trip_ids`.
   - O arquivo `stop_times.txt` é filtrado retendo apenas os registros onde `trip_id` pertence a `valid_trip_ids`.
   - As paradas (`stops.txt`) são filtradas para reter apenas as coordenadas usadas nos `stop_times` sobreviventes.
   - O arquivo `trips.txt` final gravado no zip utiliza a lista `valid_trip_ids` como filtro direto:
     ```python
     elif filename == 'trips.txt':
         df = df[df['trip_id'].isin(valid_trip_ids)]
     ```

## Implementation Steps

### Phase 1: Script de Extração
1. **Criar script de filtragem** (File: [extract_gtfs.py](file:///c:/Github_Repositories/separar_GTFS/extract_gtfs.py))
   - Lógica de duas passadas utilizando `pandas` e streams em memória.
   - Preserva arquivos não-texto e formatações originais do GTFS.

## Testing & Results
- **Execução**: O script foi testado com sucesso utilizando o interpretador Python do ambiente virtual do projeto de cadastro (`venv`).
- **Resultados de Redução**:
  - `routes.txt`: 417 -> 107
  - `trips.txt`: 24.939 -> 9.919 (com a remoção de 109 viagens de garagem adicionais)
  - `stops.txt`: 8.475 -> 2.961
  - `stop_times.txt`: 1.276.124 -> 469.335
  - `shapes.txt`: 315.753 -> 75.538
  - `frequencies.txt`: 24.604 -> 9.914

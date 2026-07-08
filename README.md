# Separador de GTFS

Script Python desenvolvido para extrair um conjunto de linhas (rotas) específicas de um arquivo GTFS compactado e gerar um novo arquivo GTFS (`GTFS_Filtrado.zip`) mantendo a integridade referencial completa das tabelas.

## Funcionalidades

- **Filtragem Cascata**: Com base nas linhas (coluna `route_short_name` do `routes.txt`), o script rastreia e filtra recursivamente todas as tabelas relacionadas:
  - `routes.txt` -> Mantém apenas as rotas alvo.
  - `trips.txt` -> Mantém apenas viagens associadas às rotas alvo.
  - `stop_times.txt` -> Mantém horários vinculados às viagens sobreviventes.
  - `stops.txt` -> Mantém apenas as paradas que são efetivamente utilizadas pelas rotas sobreviventes.
  - `shapes.txt` -> Filtra os pontos geográficos (traçados) das rotas ativas.
  - `calendar.txt` e `calendar_dates.txt` -> Reduz para os calendários de operação ativos.
  - `frequencies.txt`, `transfers.txt`, `fare_rules.txt` e `fare_attributes.txt` -> Filtra com base nos identificadores cruzados.
- **Filtro de Viagens de Garagem**: Remove automaticamente todas as viagens (`trips`) que possuam a palavra "garagem" (case-insensitive) no letreiro (`trip_headsign`) ou nome (`trip_short_name`), economizando espaço e limpando dados não comerciais.
- **Leitura em Memória**: Lê e escreve diretamente dos arquivos zipados utilizando streams em memória (`io.BytesIO`), evitando a descompactação desnecessária de arquivos grandes no disco rígido.

## Requisitos

- Python 3.8+
- Pandas

## Instalação

1. **Criar e ativar ambiente virtual:**

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Instalar dependências:**

   ```bash
   pip install -r requirements.txt
   ```

## Como Usar

1. Certifique-se de que o arquivo GTFS original se chama `GTFS_FASE2.zip` e está localizado na mesma pasta do script.
2. Execute o script Python:
   ```bash
   python extract_gtfs.py
   ```
3. O arquivo final limpo e filtrado será gerado no mesmo diretório com o nome de `GTFS_Filtrado.zip`.

## Linhas Extraídas

O script está pré-configurado para extrair as seguintes 64 linhas e suas variantes (ex: serviço noturno/variante):
```
322, 323, 328, 369, 393, 422, 432, 433, 435, 439, 485, 616, 634, 635, 696, 718, 
719, 731, 737, 741, 743, 745, 746, 750, 753, 754, 756, 758, 759, 764, 765, 768, 
770, 771, 790, 791, 796, 798, 800, 803, 802, 812, 815, 819, 820, 827, 838, 839, 
852, 854, 856, 857, 864, 866, 867, 871, 872, 876, 877, 884, 885, 897, 901, 902, 
910, 915, 916, 918, 922, 924, 925, 926, 929, 930, 934, 935, 938, 979, 217, 222
```
Incluindo também as linhas com prefixos/sufixos associados:
`SN759`, `SN731`, `SN790`, `SV790`, `SN884`, `SN897`, `SN857`, `SN867`, `SN885`, `SV820`, `SN393`, `SN746`, `SN768`, `SN803`, `SN918`, `SD812`, `SD864`, `SN812`, `SN819`, `SV819`, `SN328`, `SN634`, `SV634`, `SN696`, `SV922`, `SN422`, `SN433`.

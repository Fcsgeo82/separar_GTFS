import zipfile
import pandas as pd
import io
import os

# Configuração opcional externa ou padrão
_config = globals().get('_config', {})

def filter_gtfs(_config=None):
    if _config is None:
        _config = globals().get('_config', {})

    target_routes = _config.get("TARGET_ROUTES", [
    "804", "807", "809", "825", "840", "842", "849", "868", "870", "892", "898", "SN825", "SN840", "SN898", "808", "821", "822", "833", "841", "869", "893", "SN821", "SN893"
])

# GTU: "804", "807", "809", "825", "840", "842", "849", "868", "870", "892", "898", "SN825", "SN840", "SN898"

# TUSE: "808", "821", "822", "833", "841", "869", "893", "SN821", "SN893"

# Etapa 01: "808", "821", "822", "833", "841", "869", "893", "SN821", "SN893", "804", "807", "809", "825", "840", "SN840", "842", "849", "868", "870", "892", "898", "SN825", "SN898"
          
# Etapa 02: "719", "750", "753", "754", "756", "758", "759", "SN759", "731", "765", "770", "771", "790", "796", "798", "SN731", "SN790", "SV790", "815", "838", "839", "866", "871", "876", "877", "884", "897", "SN884", "SN897", "820", "827", "852", "854", "856", "857", "867", "872", "885", "SN857", "SN867", "SN885", "SV820", "369", "393", "718", "737", "745", "746", "764", "768", "800", "803", "918", "926", "SN393", "SN746", "SN768", "SN803", "SN918", "741", "743", "791", "802", "812", "819", "864", "SD812", "SD864", "SN812", "SN819", "SV819", "322", "323", "328", "485", "634", "635", "930", "SN328", "SN634", "SV634", "616", "696", "901", "902", "910", "915", "916", "922", "924", "925", "929", "934", "935", "938", "979", "SN696", "SV922", "217", "222", "422", "432", "433", "435", "439", "SN422", "SN433"

    # Filtrar por calendários específicos (service_id). Se vazio, utiliza todos.
    # Exemplo: ["U_REG", "S_REG", "D_REG", "F_REG", "EXCEP"]
    CALENDARIOS_ALVO = _config.get("CALENDARIOS_ALVO", [])
    if isinstance(CALENDARIOS_ALVO, str):
        CALENDARIOS_ALVO = [CALENDARIOS_ALVO]

    input_zip = _config.get('INPUT_ZIP', 'GTFS.zip')
    output_zip = _config.get('OUTPUT_ZIP', 'GTFS_Filtrado.zip')

    print(f"Iniciando leitura de {input_zip}...")
    
    valid_route_ids = set()
    valid_agency_ids = set()
    valid_trip_ids = set()
    valid_service_ids = set()
    valid_shape_ids = set()
    valid_stop_ids = set()
    valid_fare_ids = set()

    # Pass 1: Identify all related IDs from routes -> trips -> stop_times -> fares/agency
    with zipfile.ZipFile(input_zip, 'r') as zin:
        if 'routes.txt' in zin.namelist():
            with zin.open('routes.txt') as f:
                df_routes = pd.read_csv(f, dtype=str)
            if 'route_short_name' in df_routes.columns:
                filtered_routes = df_routes[df_routes['route_short_name'].isin(target_routes)]
            else:
                filtered_routes = df_routes[df_routes['route_id'].isin(target_routes)]
            valid_route_ids = set(filtered_routes['route_id'].dropna())
            print(f"Routes identificadas: {len(valid_route_ids)}")
            
        if 'trips.txt' in zin.namelist() and valid_route_ids:
            with zin.open('trips.txt') as f:
                df_trips = pd.read_csv(f, dtype=str)
            filtered_trips = df_trips[df_trips['route_id'].isin(valid_route_ids)]
            
            # Exclui viagens que contenham 'garagem' no letreiro (headsign) ou nome curto
            if 'trip_headsign' in filtered_trips.columns:
                filtered_trips = filtered_trips[~filtered_trips['trip_headsign'].str.contains('garagem', case=False, na=False)]
            if 'trip_short_name' in filtered_trips.columns:
                filtered_trips = filtered_trips[~filtered_trips['trip_short_name'].str.contains('garagem', case=False, na=False)]

            # Filtrar por calendários específicos (service_id). Se vazio, utiliza todos.
            if CALENDARIOS_ALVO and 'service_id' in filtered_trips.columns:
                available_services = set(filtered_trips['service_id'].dropna().unique())
                matched_services = set()
                for cal in CALENDARIOS_ALVO:
                    cal_norm = str(cal).strip().upper()
                    for s in available_services:
                        s_norm = str(s).strip().upper()
                        # Correspondência exata, prefixo (ex: 'U' -> 'U_REG') ou sufixo '_REG'
                        if s_norm == cal_norm or s_norm.startswith(cal_norm + "_") or (cal_norm in ["REG", "REGULAR"] and "_REG" in s_norm):
                            matched_services.add(s)
                filtered_trips = filtered_trips[filtered_trips['service_id'].isin(matched_services)]

            valid_trip_ids = set(filtered_trips['trip_id'].dropna())
            valid_route_ids = set(filtered_trips['route_id'].dropna())
            if 'service_id' in filtered_trips.columns:
                valid_service_ids = set(filtered_trips['service_id'].dropna())
            if 'shape_id' in filtered_trips.columns:
                valid_shape_ids = set(filtered_trips['shape_id'].dropna())
            print(f"Trips identificadas: {len(valid_trip_ids)}")
                
        # Identifica agency_ids das rotas sobreviventes com viagens
        if 'routes.txt' in zin.namelist() and 'agency_id' in df_routes.columns and valid_route_ids:
            valid_agency_ids = set(df_routes[df_routes['route_id'].isin(valid_route_ids)]['agency_id'].dropna())

        # Identifica fare_ids relacionados às rotas sobreviventes
        if 'fare_rules.txt' in zin.namelist() and valid_route_ids:
            with zin.open('fare_rules.txt') as f:
                df_fare_rules = pd.read_csv(f, dtype=str)
            if 'route_id' in df_fare_rules.columns and 'fare_id' in df_fare_rules.columns:
                valid_fare_ids = set(df_fare_rules[df_fare_rules['route_id'].isin(valid_route_ids)]['fare_id'].dropna())

        if 'stop_times.txt' in zin.namelist() and valid_trip_ids:
            with zin.open('stop_times.txt') as f:
                df_stop_times = pd.read_csv(f, dtype=str)
            filtered_stop_times = df_stop_times[df_stop_times['trip_id'].isin(valid_trip_ids)]
            if 'stop_id' in filtered_stop_times.columns:
                valid_stop_ids = set(filtered_stop_times['stop_id'].dropna())
            print(f"Stops identificados: {len(valid_stop_ids)}")

    # Pass 2: Generate the new Zip file with filtered contents
    with zipfile.ZipFile(input_zip, 'r') as zin, zipfile.ZipFile(output_zip, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
        for filename in zin.namelist():
            if not filename.endswith('.txt'):
                zout.writestr(filename, zin.read(filename))
                continue
            
            raw_data = zin.read(filename)
            try:
                df = pd.read_csv(io.BytesIO(raw_data), dtype=str)
            except Exception as e:
                print(f"Erro ao analisar {filename}, copiando integralmente. Erro: {e}")
                zout.writestr(filename, raw_data)
                continue
                
            original_len = len(df)
            
            # Apply filters based on the filename
            if filename == 'agency.txt':
                if 'agency_id' in df.columns:
                    df = df[df['agency_id'].isin(valid_agency_ids)]
            elif filename == 'routes.txt':
                if 'route_short_name' in df.columns:
                    df = df[df['route_short_name'].isin(target_routes) & df['route_id'].isin(valid_route_ids)]
                else:
                    df = df[df['route_id'].isin(valid_route_ids)]
            elif filename == 'trips.txt':
                df = df[df['trip_id'].isin(valid_trip_ids)]
            elif filename == 'stop_times.txt':
                df = df[df['trip_id'].isin(valid_trip_ids)]
            elif filename == 'stops.txt':
                if 'stop_id' in df.columns:
                    df = df[df['stop_id'].isin(valid_stop_ids)]
            elif filename == 'shapes.txt':
                if 'shape_id' in df.columns:
                    df = df[df['shape_id'].isin(valid_shape_ids)]
            elif filename in ['calendar.txt', 'calendar_dates.txt']:
                if 'service_id' in df.columns:
                    df = df[df['service_id'].isin(valid_service_ids)]
            elif filename in ['frequencies.txt', 'transfers.txt']:
                if 'trip_id' in df.columns:
                    df = df[df['trip_id'].isin(valid_trip_ids)]
                elif 'route_id' in df.columns:
                    df = df[df['route_id'].isin(valid_route_ids)]
                elif 'from_stop_id' in df.columns and 'to_stop_id' in df.columns:
                    df = df[df['from_stop_id'].isin(valid_stop_ids) & df['to_stop_id'].isin(valid_stop_ids)]
            elif filename == 'fare_rules.txt':
                if 'route_id' in df.columns:
                    df = df[df['route_id'].isin(valid_route_ids)]
            elif filename == 'fare_attributes.txt':
                if 'fare_id' in df.columns and valid_fare_ids:
                    df = df[df['fare_id'].isin(valid_fare_ids)]
                elif 'route_id' in df.columns:
                    df = df[df['route_id'].isin(valid_route_ids)]

            buffer = io.StringIO()
            df.to_csv(buffer, index=False)
            zout.writestr(filename, buffer.getvalue())
            print(f"{filename}: Reduzido de {original_len} para {len(df)} linhas.")

    print(f"Sucesso! Arquivo '{output_zip}' gerado.")

if __name__ == "__main__":
    filter_gtfs()

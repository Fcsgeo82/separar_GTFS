import zipfile
import pandas as pd
import io

# Configuração opcional externa ou padrão
_config = globals().get('_config', {})

def remove_gtfs(_config=None):
    if _config is None:
        _config = globals().get('_config', {})

    removed_routes = _config.get("REMOVED_ROUTES", [
    "LECD158"
])

    input_zip = _config.get("INPUT_ZIP", "GTFS.zip")
    output_zip = _config.get("OUTPUT_ZIP", "GTFS_SemRotas.zip")

    print(f"Iniciando leitura de {input_zip}...")

    removed_route_ids = set()
    removed_agency_ids = set()
    removed_trip_ids = set()
    removed_service_ids = set()
    removed_shape_ids = set()
    removed_stop_ids = set()
    removed_fare_ids = set()

    # Pass 1: Identifica todos os IDs relacionados às rotas a remover (routes -> trips -> stop_times -> fares/agency)
    with zipfile.ZipFile(input_zip, 'r') as zin:
        if 'routes.txt' in zin.namelist():
            with zin.open('routes.txt') as f:
                df_routes = pd.read_csv(f, dtype=str)
            if 'route_short_name' in df_routes.columns:
                removed_routes_df = df_routes[df_routes['route_short_name'].isin(removed_routes)]
            else:
                removed_routes_df = df_routes[df_routes['route_id'].isin(removed_routes)]
            removed_route_ids = set(removed_routes_df['route_id'].dropna())
            if 'agency_id' in df_routes.columns:
                agencies_removed = set(removed_routes_df['agency_id'].dropna())
                agencies_kept = set(df_routes[~df_routes['route_id'].isin(removed_route_ids)]['agency_id'].dropna())
                removed_agency_ids = agencies_removed - agencies_kept
            print(f"Rotas a remover: {len(removed_route_ids)}")

        if 'trips.txt' in zin.namelist() and removed_route_ids:
            with zin.open('trips.txt') as f:
                df_trips = pd.read_csv(f, dtype=str)
            removed_trips = df_trips[df_trips['route_id'].isin(removed_route_ids)]
            kept_trips = df_trips[~df_trips['route_id'].isin(removed_route_ids)]
            removed_trip_ids = set(removed_trips['trip_id'].dropna())
            kept_trip_ids = set(kept_trips['trip_id'].dropna())
            if 'service_id' in df_trips.columns:
                removed_service_ids = set(removed_trips['service_id'].dropna()) - set(kept_trips['service_id'].dropna())
            if 'shape_id' in df_trips.columns:
                removed_shape_ids = set(removed_trips['shape_id'].dropna()) - set(kept_trips['shape_id'].dropna())
            print(f"Trips a remover: {len(removed_trip_ids)}")

        if 'fare_rules.txt' in zin.namelist() and removed_route_ids:
            with zin.open('fare_rules.txt') as f:
                df_fare_rules = pd.read_csv(f, dtype=str)
            if 'route_id' in df_fare_rules.columns and 'fare_id' in df_fare_rules.columns:
                fares_removed = set(df_fare_rules[df_fare_rules['route_id'].isin(removed_route_ids)]['fare_id'].dropna())
                fares_kept = set(df_fare_rules[~df_fare_rules['route_id'].isin(removed_route_ids)]['fare_id'].dropna())
                removed_fare_ids = fares_removed - fares_kept

        if 'stop_times.txt' in zin.namelist() and removed_trip_ids:
            with zin.open('stop_times.txt') as f:
                df_stop_times = pd.read_csv(f, dtype=str)
            if 'stop_id' in df_stop_times.columns:
                stops_removed = set(df_stop_times[df_stop_times['trip_id'].isin(removed_trip_ids)]['stop_id'].dropna())
                stops_kept = set(df_stop_times[~df_stop_times['trip_id'].isin(removed_trip_ids)]['stop_id'].dropna())
                removed_stop_ids = stops_removed - stops_kept
            print(f"Stops a remover: {len(removed_stop_ids)}")

    # Pass 2: Gera o novo zip excluindo os dados das rotas removidas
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

            if filename == 'agency.txt':
                if 'agency_id' in df.columns and removed_agency_ids:
                    df = df[~df['agency_id'].isin(removed_agency_ids)]
            elif filename == 'routes.txt':
                if 'route_short_name' in df.columns:
                    df = df[~df['route_short_name'].isin(removed_routes)]
                else:
                    df = df[~df['route_id'].isin(removed_routes)]
            elif filename == 'trips.txt':
                df = df[~df['trip_id'].isin(removed_trip_ids)]
            elif filename == 'stop_times.txt':
                df = df[~df['trip_id'].isin(removed_trip_ids)]
            elif filename == 'stops.txt':
                if 'stop_id' in df.columns:
                    df = df[~df['stop_id'].isin(removed_stop_ids)]
            elif filename == 'shapes.txt':
                if 'shape_id' in df.columns:
                    df = df[~df['shape_id'].isin(removed_shape_ids)]
            elif filename in ['calendar.txt', 'calendar_dates.txt']:
                if 'service_id' in df.columns:
                    df = df[~df['service_id'].isin(removed_service_ids)]
            elif filename in ['frequencies.txt', 'transfers.txt']:
                if 'trip_id' in df.columns:
                    df = df[~df['trip_id'].isin(removed_trip_ids)]
                elif 'route_id' in df.columns:
                    df = df[~df['route_id'].isin(removed_route_ids)]
                elif 'from_stop_id' in df.columns and 'to_stop_id' in df.columns:
                    df = df[~df['from_stop_id'].isin(removed_stop_ids) & ~df['to_stop_id'].isin(removed_stop_ids)]
            elif filename == 'fare_rules.txt':
                if 'route_id' in df.columns:
                    df = df[~df['route_id'].isin(removed_route_ids)]
            elif filename == 'fare_attributes.txt':
                if 'fare_id' in df.columns and removed_fare_ids:
                    df = df[~df['fare_id'].isin(removed_fare_ids)]
                elif 'route_id' in df.columns:
                    df = df[~df['route_id'].isin(removed_route_ids)]

            buffer = io.StringIO()
            df.to_csv(buffer, index=False)
            zout.writestr(filename, buffer.getvalue())
            print(f"{filename}: Reduzido de {original_len} para {len(df)} linhas.")

    print(f"Sucesso! Arquivo '{output_zip}' gerado.")

if __name__ == "__main__":
    remove_gtfs()
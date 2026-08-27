import zipfile
import pandas as pd
import io

def remove_gtfs():
    removed_routes = [
    "804", "807", "809", "825", "840", "842", "849", "868", "870", "892", "898", "SN825", "SN840", "SN898", "808", "821", "822", "833", "841", "869", "893", "SN821", "SN893", "998"
]

    input_zip = 'GTFS.zip'
    output_zip = 'GTFS_SemRotas.zip'

    print(f"Iniciando leitura de {input_zip}...")

    removed_route_ids = set()
    removed_trip_ids = set()
    removed_service_ids = set()
    removed_shape_ids = set()
    removed_stop_ids = set()

    # Pass 1: Identifica todos os IDs relacionados às rotas a remover (routes -> trips -> stop_times)
    with zipfile.ZipFile(input_zip, 'r') as zin:
        if 'routes.txt' in zin.namelist():
            with zin.open('routes.txt') as f:
                df_routes = pd.read_csv(f, dtype=str)
            if 'route_short_name' in df_routes.columns:
                removed_routes_df = df_routes[df_routes['route_short_name'].isin(removed_routes)]
            else:
                removed_routes_df = df_routes[df_routes['route_id'].isin(removed_routes)]
            removed_route_ids = set(removed_routes_df['route_id'].dropna())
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

            if filename == 'routes.txt':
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
                if 'route_id' in df.columns:
                    df = df[~df['route_id'].isin(removed_route_ids)]

            buffer = io.StringIO()
            df.to_csv(buffer, index=False)
            zout.writestr(filename, buffer.getvalue())
            print(f"{filename}: Reduzido de {original_len} para {len(df)} linhas.")

    print(f"Sucesso! Arquivo '{output_zip}' gerado.")

if __name__ == "__main__":
    remove_gtfs()
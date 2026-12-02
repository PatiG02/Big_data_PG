import pandas as pd

# Wczytanie próbki 200 000 wierszy z obu formatów
df_csv = pd.read_csv('/data/yellow_tripdata_2024-01.csv', nrows=200_000)
df_pq = pd.read_parquet('/data/yellow_tripdata_2024-01.parquet')[:200_000]

print(f"{'Kolumna':<30} | {'CSV Dtype':<10} | {'CSV RAM (MB)':<12} | {'PQ Dtype':<10} | {'PQ RAM (MB)':<12}")
print("-" * 80)

for col in df_csv.columns:
    csv_type = str(df_csv[col].dtype)
    csv_mem = df_csv[col].memory_usage(deep=True) / (1024**2)
    
    pq_type = str(df_pq[col].dtype)
    pq_mem = df_pq[col].memory_usage(deep=True) / (1024**2)
    
    print(f"{col:<30} | {csv_type:<10} | {csv_mem:<12.2f} | {pq_type:<10} | {pq_mem:<12.2f}")

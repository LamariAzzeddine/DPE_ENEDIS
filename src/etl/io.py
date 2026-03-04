import pandas as pd

def read_csv_any(path: str, sep: str = ","):
    return pd.read_csv(path, sep=sep, low_memory=False)

def save_parquet(df, path: str):
    df.to_parquet(path, index=False)

import os
import pandas as pd

def read_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path)

def write_csv(df: pd.DataFrame, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)

def df_preview(df: pd.DataFrame, n: int = 20) -> str:
    return df.head(n).to_csv(index=False)

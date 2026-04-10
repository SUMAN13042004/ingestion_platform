import pandas as pd


def infer_postgres_type(series):

    sample = series.dropna()

    if sample.empty:
        return "TEXT"

    # =========================
    # BOOLEAN
    # =========================
    if sample.isin([True, False, "true", "false", 0, 1]).all():
        return "BOOLEAN"

    # =========================
    # INTEGER
    # =========================
    try:
        numeric = pd.to_numeric(sample, errors="raise")
        if numeric.apply(float.is_integer).all():
            return "BIGINT"
    except:
        pass

    # =========================
    # FLOAT
    # =========================
    try:
        pd.to_numeric(sample, errors="raise")
        return "DOUBLE PRECISION"
    except:
        pass

    # ❌ REMOVE DATETIME COMPLETELY

    return "TEXT"

def infer_dataframe_types(df):
    """
    Bronze layer ingestion:
    - No type inference
    - Everything stored as TEXT
    """
    return {col: "TEXT" for col in df.columns}
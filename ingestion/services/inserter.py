import hashlib
import io


def generate_hash(df):

    df_safe = df.fillna("").astype(str)

    return (
        df_safe
        .agg("||".join, axis=1)
        .apply(lambda x: hashlib.sha256(x.encode()).hexdigest())
    )


def bulk_insert(cursor, table_name, df):

    # clean
    df = df.fillna("").astype(str)

    # hash
    if "_hash" not in df.columns:
        df["_hash"] = generate_hash(df)

    buffer = io.StringIO()
    df.to_csv(buffer, index=False, header=False)
    buffer.seek(0)

    columns = list(df.columns)

    copy_sql = f"""
        COPY "{table_name}" ({",".join([f'"{c}"' for c in columns])})
        FROM STDIN WITH CSV
    """

    cursor.copy_expert(copy_sql, buffer)
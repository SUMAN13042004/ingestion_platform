import re


def sanitize_identifier(name):
    return re.sub(r'[^a-z0-9_]', '_', str(name).lower())


def create_or_update_table(cursor, table_name, df, inferred_types=None):

    table_name = sanitize_identifier(table_name)
    df.columns = [sanitize_identifier(c) for c in df.columns]
    df = df.loc[:, ~df.columns.duplicated()]

    # =========================
    # SYSTEM COLUMNS
    # =========================
    system_columns = {
        "id": "BIGSERIAL PRIMARY KEY",
        "_hash": "TEXT"
    }

    # =========================
    # USER COLUMNS
    # =========================
    user_columns = {
        col: "TEXT"
        for col in df.columns
    }

    # =========================
    # CREATE TABLE
    # =========================
    columns_sql = [
        f'"{col}" {dtype}'
        for col, dtype in {**system_columns, **user_columns}.items()
    ]

    create_query = f"""
    CREATE TABLE IF NOT EXISTS "{table_name}" (
        {", ".join(columns_sql)}
    );
    """

    cursor.execute(create_query)

    # =========================
    # ADD NEW COLUMNS
    # =========================
    for col in user_columns:
        try:
            cursor.execute(
                f'ALTER TABLE "{table_name}" ADD COLUMN "{col}" TEXT;'
            )
        except:
            pass

    # ensure _hash exists
    try:
        cursor.execute(
            f'ALTER TABLE "{table_name}" ADD COLUMN "_hash" TEXT;'
        )
    except:
        pass
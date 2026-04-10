import pandas as pd
import re


def sanitize_column(name):
    return re.sub(r'[^a-z0-9_]', '_', str(name).lower())


class Normalizer:

    def normalize(self, df: pd.DataFrame) -> pd.DataFrame:

        # 🔥 Preserve timestamps (everything as string)
        df = df.astype(str)

        df.columns = [sanitize_column(col) for col in df.columns]

        df = df.replace("nan", None)

        return df
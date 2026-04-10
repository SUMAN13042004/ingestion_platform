import pandas as pd
import json
import re
import uuid


def sanitize(name):
    return re.sub(r'[^a-z0-9_]', '_', str(name).lower())


def parse_file(file, file_type):

    tables = {}

    def process_node(node, table_name, parent_id=None):

        table_name = sanitize(table_name)

        if table_name not in tables:
            tables[table_name] = []

        # =========================
        # DICT
        # =========================
        if isinstance(node, dict):

            
            if all(isinstance(v, dict) for v in node.values()):
                for key, value in node.items():
                    process_node(value, table_name, parent_id=key)
                return

            row_uuid = str(uuid.uuid4())

            row = {
                "row_id": row_uuid
            }

            if parent_id:
                row["parent_id"] = parent_id

            for k, v in node.items():

                col = sanitize(k)

                if isinstance(v, dict):
                    process_node(v, f"{table_name}_{col}", parent_id=row_uuid)

                elif isinstance(v, list):
                    process_node(v, f"{table_name}_{col}", parent_id=row_uuid)

                else:
                    row[col] = str(v) if v is not None else None

            tables[table_name].append(row)

        # =========================
        # LIST
        # =========================
        elif isinstance(node, list):
            for item in node:
                process_node(item, table_name, parent_id)

        # =========================
        # PRIMITIVE
        # =========================
        else:
            tables[table_name].append({
                "row_id": str(uuid.uuid4()),
                "parent_id": parent_id,
                "value": str(node)
            })

    # =========================
    # ENTRY
    # =========================
    if file_type == "json":

        data = json.load(file)

        if isinstance(data, dict):
            for key, value in data.items():
                process_node(value, key)

        elif isinstance(data, list):
            process_node(data, "root")

        return {
            table: pd.DataFrame(rows)
            for table, rows in tables.items()
        }

    elif file_type == "csv":
        return {"data": pd.read_csv(file, dtype=str)}

    elif file_type == "excel":
        xls = pd.ExcelFile(file)
        return {
            sanitize(sheet): xls.parse(sheet, dtype=str)
            for sheet in xls.sheet_names
        }

    else:
        raise ValueError("Unsupported file type")
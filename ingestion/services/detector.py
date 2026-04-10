import os

SUPPORTED_TYPES = {
    "csv": [".csv"],
    "excel": [".xlsx", ".xls"],
    "json": [".json"],
}


def detect(file_name=None, content_type=None):
    """
    Detect file type from:
    1. File extension
    2. Content-Type header
    3. Fallback to JSON (for APIs)
    """

    # =========================
    # 🔥 EXTENSION
    # =========================
    if file_name:
        file_name = file_name.lower()
        _, ext = os.path.splitext(file_name)

        for file_type, extensions in SUPPORTED_TYPES.items():
            if ext in extensions:
                return file_type

    # =========================
    # 🔥 MIME TYPE
    # =========================
    if content_type:
        content_type = content_type.lower()

        if "json" in content_type:
            return "json"
        elif "csv" in content_type:
            return "csv"
        elif "excel" in content_type or "spreadsheet" in content_type:
            return "excel"

    # =========================
    # 🔥 DEFAULT FALLBACK
    # =========================
    return "json"
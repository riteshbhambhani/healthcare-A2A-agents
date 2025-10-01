from .connection import get_conn
from pathlib import Path
def init_db():
    schema_path = Path(__file__).with_name("schema.sql")
    conn = get_conn()
    with open(schema_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit(); conn.close()
if __name__ == "__main__":
    init_db(); print("DB initialized.")

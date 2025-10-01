#!/usr/bin/env python3
from backend.db.init_db import init_db
from backend.db.ingest_synthetic import run_all
if __name__ == "__main__":
    init_db(); run_all(); print("Reseeded from CSV.")

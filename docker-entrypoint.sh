#!/bin/sh
set -e

if [ "${DB_BACKEND:-sqlite}" = "sqlite" ] && [ ! -f "${SQLITE_DB_PATH:-sqlite.db}" ]; then
    echo "SQLite DB not found at ${SQLITE_DB_PATH:-sqlite.db}. Initializing from Kaggle..."
    python scripts/load_sqlite_data.py
fi

exec "$@"

import sys
import psycopg2
from psycopg2 import sql
from my_cloud.config import DATABASE


def ensure_database_exists():
    db_name = DATABASE["NAME"]
    conn = psycopg2.connect(
        dbname="postgres",
        user=DATABASE["USER"],
        password=DATABASE["PASSWORD"],
        host=DATABASE["HOST"],
        port=DATABASE["PORT"],
    )
    conn.autocommit = True
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
            exists = cursor.fetchone()
            if not exists:
                cursor.execute(
                    sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name))
                )
                print(f'Database "{db_name}" created successfully.')
            else:
                print(f'Database "{db_name}" already exists.')
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        ensure_database_exists()
    except Exception as exc:
        print(f"Failed to initialize database: {exc}", file=sys.stderr)
        sys.exit(1)

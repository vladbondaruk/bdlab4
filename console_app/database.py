import os
import psycopg2


class DatabaseConnection:
    """Підключення до PostgreSQL (Supabase). Рядок підключення береться зі змінної DATABASE_URL."""

    def __init__(self, dsn=None):
        self.dsn = dsn or os.environ.get("DATABASE_URL")
        self.conn = None

    def connect(self):
        try:
            self.conn = psycopg2.connect(self.dsn)
            with self.conn.cursor() as cur:
                cur.execute("SET search_path TO cinema")
            self.conn.commit()
            print("Успішне підключення до бази даних")
        except Exception as e:
            print(f"Помилка підключення: {e}")
            self.conn = None

    def disconnect(self):
        if self.conn:
            self.conn.close()
            print("З'єднання закрито")

    def execute_query(self, query, params=None):
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            self.conn.commit()
            return cursor
        except Exception as e:
            self.conn.rollback()
            print(f"Помилка виконання запиту: {e}")
            return None

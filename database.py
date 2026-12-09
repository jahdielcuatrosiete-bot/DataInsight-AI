"""Funciones de acceso a la base de datos SQLite."""
import csv
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "datainsight.db"
CSV_PATH = ROOT / "data" / "ventas.csv"


@contextmanager
def connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def initialize_database():
    with connection() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL, producto TEXT NOT NULL, categoria TEXT NOT NULL,
            precio REAL NOT NULL, cantidad INTEGER NOT NULL, stock INTEGER NOT NULL,
            total REAL NOT NULL)""")
        count = conn.execute("SELECT COUNT(*) FROM ventas").fetchone()[0]
        if count == 0 and CSV_PATH.exists():
            with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    price, quantity = float(row["precio"]), int(row["cantidad"])
                    conn.execute("INSERT INTO ventas(fecha,producto,categoria,precio,cantidad,stock,total) VALUES(?,?,?,?,?,?,?)",
                        (row["fecha"], row["producto"], row["categoria"], price, quantity, int(row["stock"]), round(price * quantity, 2)))


def fetch_sales():
    initialize_database()
    with connection() as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute("SELECT * FROM ventas ORDER BY id")]


def insert_sale(date, product, category, price, quantity, stock):
    with connection() as conn:
        conn.execute("INSERT INTO ventas(fecha,producto,categoria,precio,cantidad,stock,total) VALUES(?,?,?,?,?,?,?)",
            (date, product, category, float(price), int(quantity), int(stock), round(float(price) * int(quantity), 2)))


def update_sale(sale_id, product, category, price, quantity, stock):
    with connection() as conn:
        conn.execute("UPDATE ventas SET producto=?,categoria=?,precio=?,cantidad=?,stock=?,total=? WHERE id=?",
            (product, category, float(price), int(quantity), int(stock), round(float(price) * int(quantity), 2), int(sale_id)))


def delete_sale(sale_id):
    with connection() as conn:
        conn.execute("DELETE FROM ventas WHERE id=?", (int(sale_id),))


initialize_database()

"""Genera el dataset didáctico determinista con 120 ventas y la base SQLite."""
import csv
from pathlib import Path

from database import CSV_PATH, DB_PATH, connection, initialize_database

products = [
    ("Arroz 1 kg", "Abarrotes", 29.50), ("Frijol 1 kg", "Abarrotes", 38.00),
    ("Aceite 1 L", "Abarrotes", 48.00), ("Leche 1 L", "Lácteos", 27.50),
    ("Queso 400 g", "Lácteos", 68.00), ("Agua 1.5 L", "Bebidas", 18.00),
    ("Jugo 1 L", "Bebidas", 32.00), ("Jabón", "Limpieza", 22.00),
    ("Detergente", "Limpieza", 55.00), ("Manzana 1 kg", "Frutas y verduras", 42.00),
    ("Plátano 1 kg", "Frutas y verduras", 25.00), ("Pasta 200 g", "Abarrotes", 16.00),
]
CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["fecha", "producto", "categoria", "precio", "cantidad", "stock"])
    writer.writeheader()
    for month in range(1, 13):
        for i in range(10):
            product, category, price = products[(month * 3 + i) % len(products)]
            quantity = 1 + ((month + i * 2) % 8)
            stock = (month * 2 + i * 3) % 35
            writer.writerow({"fecha": f"2025-{month:02d}-{(i * 2 + 1):02d}", "producto": product,
                "categoria": category, "precio": f"{price:.2f}", "cantidad": quantity, "stock": stock})

# Elimina una BD anterior para reconstruir la demostración desde el CSV original.
if DB_PATH.exists():
    DB_PATH.unlink()
initialize_database()
print(f"Dataset creado: {CSV_PATH} (120 registros)")
print(f"Base SQLite creada: {DB_PATH}")

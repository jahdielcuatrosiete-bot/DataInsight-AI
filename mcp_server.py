"""Servidor MCP con seis herramientas para DataInsight AI (SDK MCP v1.x)."""
from pathlib import Path
import sqlite3
from contextlib import closing

from mcp.server.fastmcp import FastMCP
from sklearn.linear_model import LinearRegression
import pandas as pd

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "datainsight.db"
mcp = FastMCP("DataInsight AI Ventas e Inventario")


def read_rows():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute("SELECT * FROM ventas ORDER BY id")]


def latest_inventory(rows):
    """Devuelve la existencia más reciente registrada para cada producto."""
    latest = {}
    for row in rows:
        latest[row["producto"]] = row
    return list(latest.values())


@mcp.tool()
def consultar_productos(limite: int = 100) -> list[dict]:
    """Consulta el catálogo sin repetir productos, hasta el límite indicado."""
    return latest_inventory(read_rows())[:max(1, min(int(limite), 500))]


@mcp.tool()
def obtener_stock_bajo(umbral: int = 10) -> list[dict]:
    """Devuelve productos cuya existencia actual es igual o menor al umbral."""
    return [r for r in latest_inventory(read_rows()) if int(r["stock"]) <= int(umbral)]


@mcp.tool()
def buscar_producto(nombre: str) -> list[dict]:
    """Busca coincidencias de producto por nombre, ignorando mayúsculas."""
    term = nombre.casefold().strip()
    return [r for r in latest_inventory(read_rows()) if term in r["producto"].casefold()]


@mcp.tool()
def calcular_ventas_totales() -> dict:
    """Suma los ingresos de las ventas registradas."""
    rows = read_rows()
    return {"ingresos_mxn": round(sum(float(r["total"]) for r in rows), 2), "registros": len(rows)}


@mcp.tool()
def obtener_estadisticas() -> dict:
    """Devuelve cantidad de ventas, productos distintos, promedio y stock bajo."""
    rows = read_rows()
    if not rows:
        return {"registros": 0, "mensaje": "No hay datos."}
    return {"registros": len(rows), "productos_distintos": len({r["producto"] for r in rows}),
        "promedio_por_venta_mxn": round(sum(float(r["total"]) for r in rows) / len(rows), 2),
        "productos_con_stock_bajo": sum(int(r["stock"]) <= 10 for r in latest_inventory(rows))}


@mcp.tool()
def predecir_ventas(mes_num: int = 1) -> dict:
    """Estima ventas mensuales usando regresión lineal sobre los datos guardados."""
    rows = read_rows()
    if not rows:
        return {"error": "No hay ventas para entrenar el modelo."}
    frame = pd.DataFrame(rows)
    frame["periodo"] = pd.to_datetime(frame["fecha"]).dt.to_period("M").astype(str)
    frame["mes"] = pd.factorize(frame["periodo"], sort=True)[0] + 1
    monthly = frame.groupby("mes")["total"].sum().reset_index()
    if len(monthly) < 2:
        return {"error": "Se requieren ventas de al menos dos meses."}
    model = LinearRegression().fit(monthly[["mes"]], monthly["total"])
    estimate = float(model.predict(pd.DataFrame({"mes": [max(1, int(mes_num))]}))[0])
    return {"mes": int(mes_num), "estimacion_mxn": round(max(0, estimate), 2),
        "coeficiente": round(float(model.coef_[0]), 4), "intercepto": round(float(model.intercept_), 4)}


if __name__ == "__main__":
    mcp.run(transport="stdio")

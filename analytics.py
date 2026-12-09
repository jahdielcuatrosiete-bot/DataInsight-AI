"""Operaciones funcionales y análisis para DataInsight AI."""
from functools import reduce
from dataclasses import dataclass


@dataclass
class Sale:
    """Clase que representa una venta individual."""
    product: str
    category: str
    price: float
    quantity: int
    stock: int

    def total(self) -> float:
        return self.price * self.quantity


class SalesAnalytics:
    """Agrupa las ventas y ofrece transformaciones funcionales."""
    def __init__(self, records: list[dict]):
        self.records = records

    @staticmethod
    def total_puro(price: float, quantity: int) -> float:
        return round(price * quantity, 2)

    @staticmethod
    def es_stock_bajo(record: dict, threshold: int = 10) -> bool:
        return int(record["stock"]) <= threshold

    @staticmethod
    def promedio_puro(values: list[float]) -> float:
        return sum(values) / len(values) if values else 0.0

    def preparar_registros(self) -> list[dict]:
        # map() transforma los registros; lambda transforma campos del registro.
        transformed = list(map(lambda r: {**r, "total_calculado": self.total_puro(float(r["precio"]), int(r["cantidad"]))}, self.records))
        # Segunda transformación con map(): normaliza nombres.
        normalized = list(map(lambda r: {**r, "producto": str(r["producto"]).strip().title()}, transformed))
        # filter() se usa dos veces para separar ventas válidas y productos con poco stock.
        valid = list(filter(lambda r: float(r["precio"]) > 0 and int(r["cantidad"]) > 0, normalized))
        low_stock = list(filter(lambda r: self.es_stock_bajo(r, 10), valid))
        # reduce() suma montos y unidades; lambda expresa la acumulación.
        self._low_stock_count = len(low_stock)
        self._units = reduce(lambda acc, r: acc + int(r["cantidad"]), valid, 0)
        self._computed_total = reduce(lambda acc, r: acc + r["total_calculado"], valid, 0.0)
        return valid

    def total_ventas(self) -> float:
        # Llamada anidada: total puro dentro de reduce.
        return reduce(lambda acc, r: acc + self.total_puro(float(r["precio"]), int(r["cantidad"])), self.records, 0.0)

    def categorias(self) -> list[str]:
        return list(map(lambda r: str(r["categoria"]).strip(), self.records))

    def registros_con_stock_bajo(self) -> list[dict]:
        return list(filter(lambda r: self.es_stock_bajo(r), self.records))

    @staticmethod
    def generar_productos(records: list[dict]):
        for record in records:
            yield record["producto"]

    @staticmethod
    def generar_totales(records: list[dict]):
        for record in records:
            yield round(float(record["precio"]) * int(record["cantidad"]), 2)

    def muestra_perezosa(self) -> tuple[object, object]:
        # next() consume el primer elemento de cada generador bajo demanda.
        names = self.generar_productos(self.records)
        totals = self.generar_totales(self.records)
        first_name = next(names, "Sin productos")
        first_total = next(totals, 0.0)
        return first_name, first_total

    def resumen_anidado(self) -> float:
        # Segunda llamada anidada: una función usa el resultado de otra.
        return round(self.total_ventas() / max(1, len(self.records)), 2)

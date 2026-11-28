
from abc import ABC, abstractmethod


def _validar_subtotal(subtotal: float) -> None:
    """Valida que el subtotal sea numérico y no negativo."""
    if isinstance(subtotal, bool) or not isinstance(subtotal, (int, float)):
        raise TypeError("El subtotal debe ser numérico.")
    if subtotal < 0:
        raise ValueError("El subtotal no puede ser negativo.")


class EstrategiaVenta(ABC):

    @abstractmethod
    def calcular_total(self, subtotal: float) -> float:
        pass


class VentaDetalle(EstrategiaVenta):
    """Venta al detalle: aplica 18% de ITBIS."""

    def calcular_total(self, subtotal: float) -> float:
        _validar_subtotal(subtotal)
        itbis = subtotal * 0.18
        return round(subtotal + itbis, 2)


class VentaMayorista(EstrategiaVenta):
    """Venta mayorista: 15% de descuento y 18% de ITBIS."""

    def calcular_total(self, subtotal: float) -> float:
        _validar_subtotal(subtotal)
        con_descuento = subtotal * 0.85
        itbis = con_descuento * 0.18
        return round(con_descuento + itbis, 2)


class VentaExenta(EstrategiaVenta):
    """Venta exenta de ITBIS."""

    def calcular_total(self, subtotal: float) -> float:
        _validar_subtotal(subtotal)
        return round(subtotal, 2)


class ProcesadorVenta:

    def __init__(self, estrategia: EstrategiaVenta):
        self._validar_estrategia(estrategia)
        self._estrategia = estrategia

    @staticmethod
    def _validar_estrategia(estrategia) -> None:
        if not isinstance(estrategia, EstrategiaVenta):
            raise TypeError(
                "La estrategia debe ser una instancia de EstrategiaVenta."
            )

    def cambiar_estrategia(self, estrategia: EstrategiaVenta) -> None:
        self._validar_estrategia(estrategia)
        self._estrategia = estrategia

    def procesar_venta(
        self,
        producto: str,
        cantidad: int,
        precio_unitario: float,
        stock_actual: int
    ) -> dict:

        if isinstance(cantidad, bool) or not isinstance(cantidad, int):
            raise TypeError("La cantidad debe ser un número entero.")

        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        if isinstance(precio_unitario, bool) or not isinstance(
            precio_unitario, (int, float)
        ):
            raise TypeError("El precio unitario debe ser numérico.")

        if precio_unitario < 0:
            raise ValueError("El precio unitario no puede ser negativo.")

        if isinstance(stock_actual, bool) or not isinstance(stock_actual, int):
            raise TypeError("El stock actual debe ser un número entero.")

        if stock_actual < 0:
            raise ValueError("El stock actual no puede ser negativo.")

        if cantidad > stock_actual:
            raise ValueError(
                f"Stock insuficiente para '{producto}'. "
                f"Disponible: {stock_actual}"
            )

        subtotal = cantidad * precio_unitario
        total_final = self._estrategia.calcular_total(subtotal)
        nuevo_stock = stock_actual - cantidad

        return {
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
            "total_cobrar": total_final,
            "stock_restante": nuevo_stock
        }


if __name__ == "__main__":

    procesador = ProcesadorVenta(VentaDetalle())

    print("1. Venta Detalle:",
          procesador.procesar_venta("Taladro Percutor", 2, 3500.0, 20))

    procesador.cambiar_estrategia(VentaMayorista())

    print("2. Venta Mayorista:",
          procesador.procesar_venta("Taladro Percutor", 10, 3500.0, 18))

    procesador.cambiar_estrategia(VentaExenta())

    print("3. Venta Exenta:",
          procesador.procesar_venta("Taladro Percutor", 5, 3500.0, 8))

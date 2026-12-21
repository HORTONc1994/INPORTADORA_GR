from abc import ABC, abstractmethod

# Constantes de negocio: un solo lugar para cambiar tasas y descuentos
TASA_ITBIS = 0.18
FACTOR_DESCUENTO_MAYORISTA = 0.85   # equivale a 15 % de descuento por volumen


# Validaciones reutilizables (Extract Method): cada función tiene un solo propósito

def _exigir_tipo_entero(valor, nombre: str) -> None:
    """Exige un entero (no bool)."""
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise TypeError(f"{nombre} debe ser un número entero.")


def _exigir_no_negativo(valor, nombre: str) -> None:
    """Exige un valor mayor o igual que cero."""
    if valor < 0:
        raise ValueError(f"{nombre} no puede ser negativo.")


def _exigir_positivo(valor, nombre: str) -> None:
    """Exige un valor mayor que cero."""
    if valor <= 0:
        raise ValueError(f"{nombre} debe ser mayor que cero.")


_TIPOS_NUMERICOS = (int, float)   # tipos exactos: excluye bool y subclases


def _exigir_numero(valor, nombre: str) -> None:
    """Exige un número (int o float, no bool) mayor o igual que cero."""
    # Camino rápido: el caso válido (el más frecuente) se resuelve sin llamadas extra
    if type(valor) in _TIPOS_NUMERICOS and valor >= 0:
        return
    # Camino lento: valida paso a paso para lanzar exactamente el mismo error
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise TypeError(f"{nombre} debe ser numérico.")
    _exigir_no_negativo(valor, nombre)


# 1. Interfaz Estrategia para el cálculo de ventas en INPORTADORA_GR

class EstrategiaVenta(ABC):

    @abstractmethod
    def calcular_total(self, subtotal: float) -> float:
        pass

# 2. Estrategias Concretas según el tipo de cliente/venta

class VentaDetalle(EstrategiaVenta):
    """Venta estándar al detalle: aplica 18% de ITBIS sin descuento."""

    def calcular_total(self, subtotal: float) -> float:
        _exigir_numero(subtotal, "El subtotal")
        itbis = subtotal * TASA_ITBIS
        return round(subtotal + itbis, 2)

class VentaMayorista(EstrategiaVenta):
    """Venta al por mayor: aplica 15% de descuento por volumen + 18% ITBIS."""

    def calcular_total(self, subtotal: float) -> float:
        _exigir_numero(subtotal, "El subtotal")
        con_descuento = subtotal * FACTOR_DESCUENTO_MAYORISTA
        itbis = con_descuento * TASA_ITBIS
        return round(con_descuento + itbis, 2)

class VentaExenta(EstrategiaVenta):
    """Venta con comprobante gubernamental o régimen especial exento de ITBIS."""

    def calcular_total(self, subtotal: float) -> float:
        _exigir_numero(subtotal, "El subtotal")
        return round(subtotal, 2)

# 3. Contexto: Módulo de Procesamiento de Ventas y Control de Stock

class ProcesadorVenta:

    def __init__(self, estrategia: EstrategiaVenta):
        self.cambiar_estrategia(estrategia)

    def cambiar_estrategia(self, estrategia: EstrategiaVenta) -> None:
        if not isinstance(estrategia, EstrategiaVenta):
            raise TypeError("La estrategia debe ser una instancia de EstrategiaVenta.")
        self._estrategia = estrategia

    @staticmethod
    def _validar_venta(cantidad, precio_unitario, stock_actual) -> None:
        # Camino rápido: si todos los datos son válidos, se comprueban en una sola expresión
        if (type(cantidad) is int and cantidad > 0
                and type(precio_unitario) in _TIPOS_NUMERICOS and precio_unitario >= 0
                and type(stock_actual) is int and stock_actual >= 0):
            return
        # Camino lento: mismas validaciones, en el mismo orden y con los mismos mensajes
        _exigir_tipo_entero(cantidad, "La cantidad")
        _exigir_positivo(cantidad, "La cantidad")
        _exigir_numero(precio_unitario, "El precio unitario")
        _exigir_tipo_entero(stock_actual, "El stock actual")
        _exigir_no_negativo(stock_actual, "El stock actual")

    def procesar_venta(self, producto: str, cantidad: int, precio_unitario: float, stock_actual: int) -> dict:
        self._validar_venta(cantidad, precio_unitario, stock_actual)
        if cantidad > stock_actual:
            raise ValueError(f"Stock insuficiente para '{producto}'. Disponible: {stock_actual}")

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


# --- Ejecución de prueba para evidencia en consola ---
if __name__ == "__main__":
    procesador = ProcesadorVenta(VentaDetalle())
    print("1. Venta Detalle:", procesador.procesar_venta("Taladro Percutor", 2, 3500.0, 20))

    procesador.cambiar_estrategia(VentaMayorista())
    print("2. Venta Mayorista:", procesador.procesar_venta("Taladro Percutor", 10, 3500.0, 18))

    procesador.cambiar_estrategia(VentaExenta())
    print("3. Venta Exenta:", procesador.procesar_venta("Taladro Percutor", 5, 3500.0, 8))

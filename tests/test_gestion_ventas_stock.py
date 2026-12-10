"""Pruebas del componente 'Módulo de Procesamiento de Ventas y Control de Stock'
(src/gestion_ventas_stock.py) de INPORTADORA_GR. Patrón intervenido: Strategy.
Herramienta: unittest (biblioteca estándar de Python).
Un caso de prueba (CP) por cada caso de uso, con escenarios correctos,
datos inválidos y situaciones límite.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from gestion_ventas_stock import (
    EstrategiaVenta, VentaDetalle, VentaMayorista, VentaExenta, ProcesadorVenta,
)

PRODUCTO = "Taladro Percutor"


class CP01VentaDetalle(unittest.TestCase):
    """CP-01: Registrar venta al detalle (pruebas unitarias)."""

    def test_total_con_itbis_18(self):                      # correcto
        self.assertEqual(VentaDetalle().calcular_total(7000.0), 8260.0)

    def test_subtotal_cero(self):                           # límite
        self.assertEqual(VentaDetalle().calcular_total(0), 0.0)

    def test_redondeo_a_dos_decimales(self):                # límite
        self.assertEqual(VentaDetalle().calcular_total(0.01), 0.01)

    def test_subtotal_negativo_rechazado(self):             # inválido
        with self.assertRaises(ValueError):
            VentaDetalle().calcular_total(-100.0)


class CP02VentaMayorista(unittest.TestCase):
    """CP-02: Registrar venta mayorista (pruebas unitarias)."""

    def test_descuento_15_mas_itbis_18(self):               # correcto
        self.assertEqual(VentaMayorista().calcular_total(35000.0), 35105.0)

    def test_subtotal_cero(self):                           # límite
        self.assertEqual(VentaMayorista().calcular_total(0), 0.0)

    def test_subtotal_negativo_rechazado(self):             # inválido
        with self.assertRaises(ValueError):
            VentaMayorista().calcular_total(-1.0)


class CP03VentaExenta(unittest.TestCase):
    """CP-03: Registrar venta exenta (pruebas unitarias)."""

    def test_total_igual_a_subtotal(self):                  # correcto
        self.assertEqual(VentaExenta().calcular_total(17500.0), 17500.0)

    def test_redondeo(self):                                # límite
        self.assertEqual(VentaExenta().calcular_total(10.456), 10.46)

    def test_subtotal_negativo_rechazado(self):             # inválido
        with self.assertRaises(ValueError):
            VentaExenta().calcular_total(-5.0)


class CP04ValidarStock(unittest.TestCase):
    """CP-04: Validar stock y descontar inventario (integración)."""

    def test_descuenta_stock(self):                         # correcto
        r = ProcesadorVenta(VentaDetalle()).procesar_venta(PRODUCTO, 2, 3500.0, 20)
        self.assertEqual(r, {"producto": PRODUCTO, "cantidad": 2, "subtotal": 7000.0,
                             "total_cobrar": 8260.0, "stock_restante": 18})

    def test_stock_insuficiente(self):                      # inválido
        with self.assertRaisesRegex(ValueError, "Stock insuficiente"):
            ProcesadorVenta(VentaDetalle()).procesar_venta(PRODUCTO, 21, 3500.0, 20)

    def test_limite_cantidad_igual_a_stock(self):           # límite
        r = ProcesadorVenta(VentaDetalle()).procesar_venta(PRODUCTO, 20, 100.0, 20)
        self.assertEqual(r["stock_restante"], 0)

    def test_cantidad_cero_rechazada(self):                 # inválido
        with self.assertRaises(ValueError):
            ProcesadorVenta(VentaDetalle()).procesar_venta(PRODUCTO, 0, 3500.0, 20)

    def test_cantidad_negativa_rechazada(self):             # inválido
        with self.assertRaises(ValueError):
            ProcesadorVenta(VentaDetalle()).procesar_venta(PRODUCTO, -5, 3500.0, 20)

    def test_precio_negativo_rechazado(self):               # inválido
        with self.assertRaises(ValueError):
            ProcesadorVenta(VentaDetalle()).procesar_venta(PRODUCTO, 1, -3500.0, 20)

    def test_stock_negativo_rechazado(self):                # inválido
        with self.assertRaises(ValueError):
            ProcesadorVenta(VentaDetalle()).procesar_venta(PRODUCTO, 1, 3500.0, -1)

    def test_cantidad_de_tipo_incorrecto(self):             # inválido
        with self.assertRaises(TypeError):
            ProcesadorVenta(VentaDetalle()).procesar_venta(PRODUCTO, "2", 3500.0, 20)


class CP05CambiarEstrategia(unittest.TestCase):
    """CP-05: Cambiar el tipo de venta en ejecución (integración)."""

    def test_secuencia_detalle_mayorista_exenta(self):      # correcto
        p = ProcesadorVenta(VentaDetalle())
        self.assertEqual(p.procesar_venta(PRODUCTO, 2, 3500.0, 20)["total_cobrar"], 8260.0)
        p.cambiar_estrategia(VentaMayorista())
        self.assertEqual(p.procesar_venta(PRODUCTO, 10, 3500.0, 18)["total_cobrar"], 35105.0)
        p.cambiar_estrategia(VentaExenta())
        self.assertEqual(p.procesar_venta(PRODUCTO, 5, 3500.0, 8)["total_cobrar"], 17500.0)

    def test_estrategias_cumplen_la_interfaz(self):         # correcto
        for e in (VentaDetalle(), VentaMayorista(), VentaExenta()):
            self.assertIsInstance(e, EstrategiaVenta)

    def test_interfaz_abstracta_no_instanciable(self):      # límite
        with self.assertRaises(TypeError):
            EstrategiaVenta()

    def test_estrategia_nula_en_constructor(self):          # inválido
        with self.assertRaises(TypeError):
            ProcesadorVenta(None)

    def test_estrategia_invalida_al_cambiar(self):          # inválido
        p = ProcesadorVenta(VentaDetalle())
        with self.assertRaises(TypeError):
            p.cambiar_estrategia("mayorista")


if __name__ == "__main__":
    unittest.main(verbosity=2)

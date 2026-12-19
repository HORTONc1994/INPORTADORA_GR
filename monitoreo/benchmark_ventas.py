"""Monitoreo de rendimiento de ProcesadorVenta.procesar_venta (INPORTADORA_GR).

Indicadores medidos (solo biblioteca estándar de Python):
  1. Tiempo de respuesta por venta (media, mediana y percentil 95, en microsegundos)
  2. Rendimiento: ventas procesadas por segundo
  3. Llamadas a funciones por venta (cProfile)
  4. Memoria máxima usada (tracemalloc)

Uso:  python monitoreo/benchmark_ventas.py [etiqueta]
"""
import cProfile
import os
import pstats
import statistics
import sys
import time
import tracemalloc

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from gestion_ventas_stock import (  # noqa: E402
    ProcesadorVenta, VentaDetalle, VentaExenta, VentaMayorista,
)

VENTAS = 200_000     # ventas por repetición
REPETICIONES = 5     # se reporta la mediana para reducir el ruido
MUESTRA = 20_000     # ventas cronometradas una por una (para media y p95)


def escenario(procesador, n):
    """Mezcla de ventas al detalle, mayoristas y exentas con datos válidos."""
    estrategias = [VentaDetalle(), VentaMayorista(), VentaExenta()]
    for i in range(n):
        procesador.cambiar_estrategia(estrategias[i % 3])
        procesador.procesar_venta("Taladro Percutor", 1 + i % 5, 3500.0, 100)


def medir_rendimiento():
    tiempos = []
    for _ in range(REPETICIONES):
        p = ProcesadorVenta(VentaDetalle())
        t0 = time.perf_counter()
        escenario(p, VENTAS)
        tiempos.append(time.perf_counter() - t0)
    return statistics.median(tiempos)


def medir_latencia():
    p = ProcesadorVenta(VentaDetalle())
    muestras = []
    for _ in range(MUESTRA):
        t0 = time.perf_counter_ns()
        p.procesar_venta("Taladro Percutor", 2, 3500.0, 100)
        muestras.append((time.perf_counter_ns() - t0) / 1000)
    muestras.sort()
    return (statistics.mean(muestras), statistics.median(muestras),
            muestras[int(len(muestras) * 0.95)])


def medir_llamadas(n=1000):
    p = ProcesadorVenta(VentaDetalle())
    perfil = cProfile.Profile()
    perfil.enable()
    escenario(p, n)
    perfil.disable()
    return pstats.Stats(perfil).total_calls / n


def medir_memoria(n=20_000):
    p = ProcesadorVenta(VentaDetalle())
    tracemalloc.start()
    escenario(p, n)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico / 1024


def main():
    etiqueta = sys.argv[1] if len(sys.argv) > 1 else "medicion"
    total = medir_rendimiento()
    media, mediana, p95 = medir_latencia()
    llamadas = medir_llamadas()
    memoria = medir_memoria()
    print(f"=== MONITOREO procesar_venta · {etiqueta} ===")
    print(f"Ventas por repetición ........ {VENTAS:,} (mediana de {REPETICIONES} repeticiones)")
    print(f"Tiempo total ................. {total:.3f} s")
    print(f"Rendimiento .................. {VENTAS / total:,.0f} ventas/s")
    print(f"Tiempo por venta (media) ..... {media:.2f} µs")
    print(f"Tiempo por venta (mediana) ... {mediana:.2f} µs")
    print(f"Tiempo por venta (p95) ....... {p95:.2f} µs")
    print(f"Llamadas a funciones por venta {llamadas:.1f}")
    print(f"Memoria máxima ............... {memoria:.1f} KiB")


if __name__ == "__main__":
    main()

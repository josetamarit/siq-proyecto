"""Módulo 2 · sesión 12: curva de carga del recurso."""

from siq025 import cronograma
from siq025.contexto import calcular, herramienta, salida


@herramienta
def curva_carga() -> dict:
    """Cuánto recurso (personas) hace falta cada día y cuánto baja el pico usando la holgura.

    No alarga el proyecto ni lo modifica. Guarda la gráfica en `salidas/` y devuelve la ruta.
    """
    return calcular(cronograma.curva_carga, salida("carga"))

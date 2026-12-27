"""Módulo 2 · sesión 11: aceleración del proyecto como programa lineal."""

from siq025 import planificacion
from siq025.contexto import calcular, herramienta


@herramienta
def acelerar(plazo: int) -> dict:
    """Qué actividades recortar, y cuántos días, para acabar en `plazo` días con el menor coste.

    Solo lo propone: no cambia el proyecto. Puede haber otros recortes con el mismo coste.
    """
    return calcular(planificacion.acelerar, plazo)

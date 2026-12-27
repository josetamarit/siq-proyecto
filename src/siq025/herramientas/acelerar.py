"""Módulo 2 · sesión 11: aceleración del proyecto como programa lineal."""

from siq025 import planificacion
from siq025.contexto import calcular, herramienta


@herramienta
def acelerar(plazo: int, fijas: list[str] | None = None) -> dict:
    """Qué actividades recortar, y cuántos días, para acabar en `plazo` días con el menor coste.

    En `fijas` van las actividades que ya no se pueden recortar porque están hechas o en marcha.
    Solo lo propone: no cambia el proyecto. Puede haber otros recortes con el mismo coste.
    """
    return calcular(planificacion.acelerar, plazo, fijas=fijas)

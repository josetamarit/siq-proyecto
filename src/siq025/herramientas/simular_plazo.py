"""Módulo 2 · sesión 12: riesgo de plazo con PERT y Monte Carlo."""

from siq025 import simulacion
from siq025.contexto import calcular, herramienta


@herramienta
def simular_plazo(plazo: int, n: int = 20_000, semilla: int = 1) -> dict:
    """Probabilidad de acabar el proyecto en `plazo` días si las duraciones son inciertas.

    Usa las duraciones optimista y pesimista de cada actividad. Devuelve el resultado de `n`
    simulaciones, el de PERT y en qué parte de las simulaciones es crítica cada actividad.
    """
    return calcular(simulacion.simular_plazo, plazo, n=n, semilla=semilla)

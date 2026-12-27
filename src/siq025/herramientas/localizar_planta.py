"""Módulo 2 · sesión 9: localización y tamaño de plantas nuevas."""

from siq025 import abastecimiento
from siq025.contexto import calcular, herramienta


@herramienta
def localizar_planta() -> dict:
    """Qué candidatas construir (localización y tamaño) con el menor coste total:
    construcción, mantenimiento y transporte."""
    return calcular(abastecimiento.localizar_planta)

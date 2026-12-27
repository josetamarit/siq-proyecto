"""Módulo 2 · sesión 11: diagrama de Gantt."""

from siq025.contexto import calcular, herramienta, salida
from siq025.cronograma import cronograma as dibujar


@herramienta
def cronograma() -> dict:
    """Dibuja el diagrama de Gantt del proyecto, con las actividades críticas en otro color.

    Guarda la imagen en `salidas/` y devuelve la ruta y el calendario de cada actividad.
    """
    return calcular(dibujar, salida("gantt"))

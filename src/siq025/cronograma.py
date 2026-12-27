"""Cronograma: el diagrama de Gantt, con matplotlib."""

from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.patches import Patch

from siq025.modelo import Proyecto
from siq025.planificacion import camino_critico

CRITICA, NORMAL, HOLGURA = "#eb6834", "#2a78d6", "#dddddd"


def _ejes(ancho: float, alto: float):
    # Figure en lugar de pyplot: el servidor no abre ventanas ni guarda figuras en memoria
    fig = Figure(figsize=(ancho, alto), layout="constrained")
    ax = fig.add_subplot()
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    return fig, ax


def _guardar(fig: Figure, ruta: Path) -> str:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, dpi=150)
    return str(ruta)


def cronograma(p: Proyecto, ruta: Path) -> dict:
    """Dibuja el Gantt en `ruta`: cada actividad lo antes posible y su holgura detrás."""
    if not p.actividades:
        raise ValueError("El proyecto no tiene actividades")
    r = camino_critico(p)
    acts = r["actividades"]
    fig, ax = _ejes(11, 1.4 + 0.36 * len(acts))
    for fila, a in enumerate(p.actividades):
        v = acts[a.id]
        ax.barh(fila, v["holgura"], left=v["ef"], height=0.28, color=HOLGURA)
        ax.barh(fila, a.duracion, left=v["es"], height=0.62,
                color=NORMAL if v["holgura"] else CRITICA)
    ax.set_yticks(range(len(acts)), [f"{a.id} · {a.nombre or a.id}" for a in p.actividades])
    ax.invert_yaxis()
    ax.set_xlim(0, max(r["duracion"], 1))
    ax.set_xlabel(f"Tiempo ({p.unidad_tiempo})")
    ax.grid(axis="x", color="#eeeeee")
    ax.set_title(f"{p.nombre}: {r['duracion']} {p.unidad_tiempo}", loc="left")
    fig.legend(handles=[Patch(color=CRITICA, label="Crítica"), Patch(color=NORMAL, label="Con holgura"),
                        Patch(color=HOLGURA, label="Holgura")],
               loc="outside lower right", ncols=3, frameon=False)
    calendario = {j: [v["es"], v["ef"]] for j, v in acts.items()}
    return {"fichero": _guardar(fig, ruta), "duracion": r["duracion"], "calendario": calendario,
            "criticas": r["criticas"],
            "resumen": f"Gantt guardado en {ruta.name}: {r['duracion']} {p.unidad_tiempo}, "
                       f"críticas {', '.join(r['criticas'])}."}

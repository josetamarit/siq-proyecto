"""Cronograma: el diagrama de Gantt y la curva de carga del recurso."""

from pathlib import Path

import pulp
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


def _carga(p: Proyecto, inicio: dict[str, int], duracion: int) -> list[float]:
    """Recurso total de cada día si cada actividad empieza en `inicio`."""
    return [sum(a.recurso for a in p.actividades if inicio[a.id] <= t < inicio[a.id] + a.duracion)
            for t in range(duracion)]


def _nivelar(p: Proyecto, acts: dict, duracion: int) -> dict[str, int]:
    """Inicios que dejan el pico más bajo posible sin alargar el proyecto."""
    m = pulp.LpProblem("curva_carga", pulp.LpMinimize)
    # z[j, t] = 1 si j empieza el día t; solo existen los días que permite su holgura
    dias = {j: range(v["es"], v["ls"] + 1) for j, v in acts.items()}
    z = {j: m.add_variable_dict(f"z_{n}", (list(dias[j]),), cat="Binary")
         for n, j in enumerate(acts)}
    pico = m.add_variable("pico", lowBound=0)
    inicio = {j: pulp.lpSum(t * z[j][t] for t in dias[j]) for j in acts}
    m += pico
    for a in p.actividades:
        m += pulp.lpSum(z[a.id].values()) == 1
        for i in a.precedentes:
            m += inicio[a.id] >= inicio[i] + acts[i]["ef"] - acts[i]["es"]
    for t in range(duracion):
        m += pulp.lpSum(a.recurso * z[a.id][k] for a in p.actividades for k in dias[a.id]
                        if k <= t < k + a.duracion) <= pico
    m.solve(pulp.HiGHS(msg=False))
    # entre las soluciones con ese pico, la que menos retrasa las actividades
    m += pico <= pico.value() + 1e-6
    m.setObjective(pulp.lpSum(inicio.values()))
    m.solve(pulp.HiGHS(msg=False))
    return {j: next(t for t in dias[j] if z[j][t].value() > 0.5) for j in acts}


def _tramos(carga: list[float]) -> list[dict]:
    """Junta los días seguidos con la misma carga."""
    tramos = []
    for t, c in enumerate(carga):
        if tramos and tramos[-1]["recurso"] == c:
            tramos[-1]["hasta"] = t + 1
        else:
            tramos.append({"desde": t, "hasta": t + 1, "recurso": c})
    return tramos


def curva_carga(p: Proyecto, ruta: Path) -> dict:
    """Recurso necesario cada día, empezando lo antes posible y usando la holgura para bajar el pico."""
    if not any(a.recurso and a.duracion for a in p.actividades):
        raise ValueError("Ninguna actividad del proyecto usa recurso")
    r = camino_critico(p)
    acts, dur, u = r["actividades"], r["duracion"], p.unidad_tiempo
    antes = _carga(p, {j: v["es"] for j, v in acts.items()}, dur)
    inicio = _nivelar(p, acts, dur)
    despues = _carga(p, inicio, dur)
    retrasos = {j: inicio[j] - acts[j]["es"] for j in acts if inicio[j] > acts[j]["es"]}

    fig, ax = _ejes(11, 4)
    ax.stairs(antes, range(dur + 1), color=NORMAL, linewidth=2, label="Lo antes posible")
    if retrasos:  # si no se mueve nada, las dos curvas serían la misma
        ax.stairs(despues, range(dur + 1), color=CRITICA, linewidth=2, linestyle="--",
                  label="Usando la holgura")
    ax.set_xlim(0, dur)
    ax.set_ylim(0, max(antes) * 1.15)
    ax.set_xlabel(f"Tiempo ({u})")
    ax.set_ylabel("Recurso por día")
    ax.grid(axis="y", color="#eeeeee")
    ax.set_title(f"{p.nombre}: curva de carga", loc="left")
    fig.legend(loc="outside lower right", ncols=2, frameon=False)

    cambios = ", ".join(f"{j} {n}" for j, n in retrasos.items())
    if max(despues) < max(antes):
        nivelado = f"Usando la holgura baja a {max(despues):g}, retrasando {cambios} ({u})."
    else:
        nivelado = "Con la holgura que hay no se puede bajar."
    resumen = f"Pico de {max(antes):g} a partir del día {antes.index(max(antes))}. {nivelado}"
    modelo = (
        "Variables: z_jt = 1 si j empieza el día t, entre su ES y su LS; P, el pico.\n"
        "Formulación (PLE): min P s.a. sum_t z_jt = 1 (cada j), inicio_j >= inicio_i + d_i "
        "(i precede a j), recurso de las actividades activas <= P (cada día).\n"
        f"Lectura: {resumen}"
    )
    return {"fichero": _guardar(fig, ruta), "pico": max(antes), "pico_nivelado": max(despues),
            "retrasos": retrasos, "carga": _tramos(antes), "carga_nivelada": _tramos(despues),
            "modelo": modelo, "resumen": resumen}

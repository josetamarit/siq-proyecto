"""Planificación del proyecto: camino crítico y aceleración, con PuLP."""

import pulp

from siq025.modelo import Proyecto


def camino_critico(p: Proyecto) -> dict:
    """Duración mínima, holguras y actividades críticas (CPM)."""
    d = {a.id: a.duracion for a in p.actividades}
    m = pulp.LpProblem("camino_critico", pulp.LpMinimize)
    s = m.add_variable_dict("s", (list(d),), lowBound=0)
    T = m.add_variable("T", lowBound=0)
    m += T
    for a in p.actividades:
        for i in a.precedentes:
            m += s[a.id] >= s[i] + d[i]
        m += T >= s[a.id] + d[a.id]
    m.solve(pulp.HiGHS(msg=False))
    duracion = round(T.value())
    # ES: cada actividad lo antes posible; LS: lo más tarde sin alargar el proyecto
    m += T <= duracion
    m.setObjective(pulp.lpSum(s.values()))
    m.solve(pulp.HiGHS(msg=False))
    es = {j: round(s[j].value()) for j in d}
    m.sense = pulp.LpMaximize
    m.solve(pulp.HiGHS(msg=False))
    ls = {j: round(s[j].value()) for j in d}
    acts = {j: {"es": es[j], "ef": es[j] + d[j], "ls": ls[j], "lf": ls[j] + d[j],
                "holgura": ls[j] - es[j]} for j in d}
    criticas = sorted((j for j in d if acts[j]["holgura"] == 0),
                      key=lambda j: (es[j], acts[j]["ef"]))
    u = p.unidad_tiempo
    holguras = ", ".join(f"{j} {v['holgura']}" for j, v in acts.items() if v["holgura"])
    resumen = (f"Duración mínima {duracion} {u}. Camino crítico: {' -> '.join(criticas)}. "
               f"Con holgura: {holguras or 'ninguna'}.")
    modelo = (
        "Variables: s_j >= 0, inicio de la actividad j; T, fin del proyecto.\n"
        "Formulación (PL): min T s.a. s_j >= s_i + d_i (i precede a j), "
        "T >= s_j + d_j.\n"
        "ES: min sum_j s_j con T <= duración; LS: max sum_j s_j con T <= duración.\n"
        f"Lectura: {resumen}"
    )
    return {"duracion": duracion, "actividades": acts, "criticas": criticas,
            "modelo": modelo, "resumen": resumen}


def _recortar(p: Proyecto, dias: dict[str, int]) -> Proyecto:
    """Copia del proyecto con las duraciones reducidas en `dias`."""
    q = p.model_copy(deep=True)
    for a in q.actividades:
        a.duracion -= dias.get(a.id, 0)
    return q


def acelerar(p: Proyecto, plazo: int, fijas: list[str] | None = None) -> dict:
    """Días que hay que recortar en cada actividad para acabar en `plazo` con el menor coste.

    Las actividades de `fijas` (ya hechas o en marcha) se quedan como están.
    """
    if not p.actividades:
        raise ValueError("El proyecto no tiene actividades")
    fijas = fijas or []
    if raras := set(fijas) - {a.id for a in p.actividades}:
        raise ValueError(f"No existen estas actividades: {', '.join(sorted(raras))}")
    u = p.unidad_tiempo
    d = {a.id: a.duracion for a in p.actividades}
    maximo = {a.id: 0 if a.id in fijas else a.reduccion_max for a in p.actividades}
    # coste_reduccion es lo que cuesta recortar todos los días posibles: aquí hace falta el de uno
    k = {a.id: a.coste_reduccion / a.reduccion_max if a.reduccion_max else 0 for a in p.actividades}
    tope = camino_critico(_recortar(p, maximo))["duracion"]
    if plazo < tope:
        raise ValueError(f"No se puede acabar en {plazo} {u}: "
                         f"recortando todo lo posible, el proyecto dura {tope}")

    m = pulp.LpProblem("acelerar", pulp.LpMinimize)
    s = m.add_variable_dict("s", (list(d),), lowBound=0)
    r = m.add_variable_dict("r", (list(d),), lowBound=0)
    m += pulp.lpSum(k[j] * r[j] for j in d)
    for a in p.actividades:
        m += r[a.id] <= maximo[a.id]
        for i in a.precedentes:
            m += s[a.id] >= s[i] + d[i] - r[i]
        m += s[a.id] + d[a.id] - r[a.id] <= plazo
    m.solve(pulp.HiGHS(msg=False))

    dias = {j: round(r[j].value()) for j in d if r[j].value() > 0.5}
    despues = camino_critico(_recortar(p, dias))
    coste = round(sum(k[j] * n for j, n in dias.items()), 2)
    normal = sum(a.coste for a in p.actividades)
    recortes = ", ".join(f"{j} {n} (a {k[j]:g} {p.moneda}/día)" for j, n in dias.items())
    resumen = (f"Acabar en {despues['duracion']} {u} cuesta {coste:g} {p.moneda} más. "
               f"Días recortados: {recortes or 'ninguno'}. "
               f"Actividades críticas después: {', '.join(despues['criticas'])}.")
    modelo = (
        "Variables: s_j >= 0, inicio de la actividad j; r_j >= 0, días que se recorta.\n"
        "Formulación (PL): min sum_j k_j r_j s.a. s_j >= s_i + d_i - r_i (i precede a j), "
        "s_j + d_j - r_j <= plazo, r_j <= reducción máxima_j; k_j = coste de recortar un día.\n"
        f"Lectura: {resumen}"
    )
    return {"duracion": despues["duracion"], "coste": coste, "coste_total": normal + coste,
            "recortes": dias, "criticas": despues["criticas"], "modelo": modelo,
            "resumen": resumen}

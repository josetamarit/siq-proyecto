"""Riesgo de plazo: PERT con el camino crítico y Monte Carlo con toda la red."""

from graphlib import TopologicalSorter
from statistics import NormalDist

import numpy as np

from siq025.modelo import Actividad, Proyecto


def _tres_duraciones(a: Actividad) -> tuple[int, int, int]:
    """Optimista, más probable y pesimista; si faltan, la duración se toma como segura."""
    opt = a.duracion if a.duracion_opt is None else a.duracion_opt
    pes = a.duracion if a.duracion_pes is None else a.duracion_pes
    if not opt <= a.duracion <= pes:
        raise ValueError(f"{a.id}: tiene que ser duracion_opt <= duracion <= duracion_pes")
    return opt, a.duracion, pes


def _sortear(azar: np.random.Generator, opt: int, m: int, pes: int, n: int) -> np.ndarray:
    """`n` duraciones de una beta entre opt y pes, con la media y la desviación que usa PERT."""
    if opt == pes:
        return np.full(n, float(m))
    media = (opt + 4 * m + pes) / 6
    # en una escala de 0 a 1, la media es x y la desviación 1/6: de ahí salen los parámetros
    x = (media - opt) / (pes - opt)
    suma = 36 * x * (1 - x) - 1
    return opt + (pes - opt) * azar.beta(x * suma, (1 - x) * suma, n)


def _orden(p: Proyecto) -> list[str]:
    return list(TopologicalSorter({a.id: a.precedentes for a in p.actividades}).static_order())


def pert(p: Proyecto) -> tuple[list[str], float, float]:
    """Camino más largo con las duraciones medias, y su media y desviación típica."""
    prec = {a.id: a.precedentes for a in p.actividades}
    media, var = {}, {}
    for a in p.actividades:
        opt, m, pes = _tres_duraciones(a)
        media[a.id] = (opt + 4 * m + pes) / 6
        var[a.id] = ((pes - opt) / 6) ** 2
    fin = {}
    for j in _orden(p):
        fin[j] = max((fin[i] for i in prec[j]), default=0) + media[j]
    # hacia atrás desde la última en acabar, siempre por el precedente que la hace esperar
    camino = [max(fin, key=fin.get)]
    while prec[camino[0]]:
        camino.insert(0, max(prec[camino[0]], key=fin.get))
    return camino, sum(media[j] for j in camino), sum(var[j] for j in camino) ** 0.5


def simular_plazo(p: Proyecto, plazo: int, n: int = 20_000, semilla: int = 1) -> dict:
    """Probabilidad de acabar en `plazo` con duraciones inciertas (Monte Carlo) y según PERT."""
    if not p.actividades:
        raise ValueError("El proyecto no tiene actividades")
    if not 100 <= n <= 1_000_000:
        raise ValueError("El número de simulaciones debe estar entre 100 y 1000000")
    prec = {a.id: a.precedentes for a in p.actividades}
    sucesoras = {j: [k for k in prec if j in prec[k]] for j in prec}
    azar = np.random.default_rng(semilla)
    d = {a.id: _sortear(azar, *_tres_duraciones(a), n) for a in p.actividades}
    orden = _orden(p)
    ef, ls = {}, {}
    for j in orden:
        ef[j] = np.max([ef[i] for i in prec[j]], axis=0) + d[j] if prec[j] else d[j]
    total = np.max(list(ef.values()), axis=0)
    for j in reversed(orden):
        lf = np.min([ls[k] for k in sucesoras[j]], axis=0) if sucesoras[j] else total
        ls[j] = lf - d[j]
    critica = {j: round(float(np.mean(ls[j] + d[j] - ef[j] < 1e-9)), 3) for j in prec}

    prob = float(np.mean(total <= plazo))
    p50, p80, p90 = (round(float(x), 1) for x in np.percentile(total, [50, 80, 90]))
    camino, mu, sigma = pert(p)
    prob_pert = NormalDist(mu, sigma).cdf(plazo) if sigma else float(mu <= plazo)
    u = p.unidad_tiempo
    resumen = (f"Probabilidad de acabar en {plazo} {u}: {100 * prob:.1f} % con {n} simulaciones "
               f"({100 * prob_pert:.1f} % según PERT). Duración media {total.mean():.1f} {u}; "
               f"con un 80 % de seguridad, {p80:g} {u}.")
    modelo = (
        "Variables: d_j, duración aleatoria de j: una beta entre la optimista o y la pesimista p, "
        "con media (o + 4m + p)/6 y desviación (p - o)/6; las actividades son independientes.\n"
        "Monte Carlo: se sortean todas las d_j, se recalcula el camino crítico de toda la red y se "
        "cuenta cuántas veces T <= plazo.\n"
        f"PERT: suma medias y varianzas ((p - o)/6)^2 solo en {' -> '.join(camino)} "
        f"(media {mu:.1f}, desviación {sigma:.1f}) y usa la normal.\n"
        f"Lectura: {resumen}"
    )
    return {"plazo": plazo, "probabilidad": round(prob, 4),
            "media": round(float(total.mean()), 2), "desviacion": round(float(total.std()), 2),
            "percentiles": {"50": p50, "80": p80, "90": p90}, "criticidad": critica,
            "pert": {"camino": camino, "media": round(mu, 2), "desviacion": round(sigma, 2),
                     "probabilidad": round(prob_pert, 4)},
            "modelo": modelo, "resumen": resumen}

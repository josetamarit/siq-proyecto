"""Abastecimiento: transporte, cierre y localización de plantas, con PuLP."""

import pulp

from siq025.modelo import Proyecto


def _leer_envios(x: dict) -> tuple[dict, str]:
    """Los envíos que no son cero, en un diccionario origen -> destino y en una frase."""
    flujos = {}
    for (i, j), v in x.items():
        if v.value() > 1e-6:
            flujos.setdefault(i, {})[j] = round(v.value(), 6)
    return flujos, "; ".join(f"{i}->{j}: {q:g}" for i, f in flujos.items() for j, q in f.items())


def transporte(p: Proyecto) -> dict:
    """Envíos de coste mínimo desde los orígenes hasta los destinos."""
    ab = p.abastecimiento
    if ab is None:
        raise ValueError("El proyecto no tiene datos de abastecimiento")
    plantas = {o.id: o.capacidad for o in ab.origenes}
    clientes = {d.id: d.demanda for d in ab.destinos}
    c = ab.coste_transporte
    m = pulp.LpProblem("transporte", pulp.LpMinimize)
    x = m.add_variable_dict("x", (list(plantas), list(clientes)), lowBound=0)
    m += pulp.lpSum(c[i][j] * x[i, j] for i in plantas for j in clientes)
    for i in plantas:
        m += pulp.lpSum(x[i, j] for j in clientes) <= plantas[i]
    for j in clientes:
        m += pulp.lpSum(x[i, j] for i in plantas) >= clientes[j]
    if not m.solve(pulp.HiGHS(msg=False)).has_solution:
        raise ValueError("Problema de transporte infactible (capacidad insuficiente)")
    coste = round(pulp.value(m.objective), 6)
    flujos, envios = _leer_envios(x)
    modelo = (
        "Variables: x_ij >= 0, unidades enviadas del origen i al destino j.\n"
        "Formulación (PL): min sum_ij c_ij x_ij s.a. sum_j x_ij <= capacidad_i (cada origen), "
        "sum_i x_ij >= demanda_j (cada destino), x_ij >= 0.\n"
        f"Lectura: coste mínimo {coste:g} {p.moneda}; flujos no nulos: {envios}."
    )
    return {
        "coste": coste,
        "flujos": flujos,
        "modelo": modelo,
        "resumen": f"Coste mínimo de transporte: {coste:g} {p.moneda}, con los envíos {envios}.",
    }


def cerrar_plantas(p: Proyecto, n_plantas: int, con_coste_fijo: bool = False) -> dict:
    """Qué `n_plantas` dejar abiertas, y sus envíos, con el menor coste."""
    ab = p.abastecimiento
    if ab is None:
        raise ValueError("El proyecto no tiene datos de abastecimiento")
    plantas = {o.id: o.capacidad for o in ab.origenes}
    if not 1 <= n_plantas <= len(plantas):
        raise ValueError(f"n_plantas debe estar entre 1 y {len(plantas)}")
    clientes = {d.id: d.demanda for d in ab.destinos}
    c = ab.coste_transporte
    fijo = {o.id: o.coste_fijo if con_coste_fijo else 0 for o in ab.origenes}
    m = pulp.LpProblem("cerrar_plantas", pulp.LpMinimize)
    x = m.add_variable_dict("x", (list(plantas), list(clientes)), lowBound=0)
    y = m.add_variable_dict("y", (list(plantas),), cat="Binary")  # 1 si sigue abierta
    m += (pulp.lpSum(c[i][j] * x[i, j] for i in plantas for j in clientes)
          + pulp.lpSum(fijo[i] * y[i] for i in plantas))
    for i in plantas:
        m += pulp.lpSum(x[i, j] for j in clientes) <= plantas[i] * y[i]  # cerrada: no envía nada
    for j in clientes:
        m += pulp.lpSum(x[i, j] for i in plantas) >= clientes[j]
    m += pulp.lpSum(y[i] for i in plantas) == n_plantas
    if not m.solve(pulp.HiGHS(msg=False)).has_solution:
        raise ValueError(f"Con n_plantas = {n_plantas} no se cubre la demanda")
    coste = round(pulp.value(m.objective), 6)
    abiertas = [i for i in plantas if y[i].value() > 0.5]
    flujos, envios = _leer_envios(x)
    fijos = "con costes fijos" if con_coste_fijo else "sin costes fijos"
    resumen = (f"Con {n_plantas} planta(s) abierta(s), {', '.join(abiertas)}, el coste mínimo es "
               f"{coste:g} {p.moneda} ({fijos}), con los envíos {envios}.")
    modelo = (
        "Variables: x_ij >= 0, unidades enviadas de la planta i al destino j; "
        "y_i binaria, 1 si la planta i sigue abierta.\n"
        "Formulación (PL entera): min sum_ij c_ij x_ij"
        + (" + sum_i F_i y_i" if con_coste_fijo else "")
        + " s.a. sum_j x_ij <= capacidad_i y_i (cada planta), "
        "sum_i x_ij >= demanda_j (cada destino), "
        f"sum_i y_i = {n_plantas}, x_ij >= 0, y_i en {{0, 1}}.\n"
        f"Lectura: {resumen}"
    )
    return {"coste": coste, "plantas_abiertas": abiertas, "flujos": flujos,
            "modelo": modelo, "resumen": resumen}


def localizar_planta(p: Proyecto) -> dict:
    """Qué candidatas construir, y sus envíos, con el menor coste total."""
    ab = p.abastecimiento
    if ab is None or not ab.candidatos:
        raise ValueError("El proyecto no tiene candidatas para construir plantas")
    capacidad = {k.id: k.capacidad for k in ab.candidatos}
    fijo = {k.id: k.coste + k.mantenimiento for k in ab.candidatos}
    clientes = {d.id: d.demanda for d in ab.destinos}
    c = ab.coste_transporte
    m = pulp.LpProblem("localizar_planta", pulp.LpMinimize)
    x = m.add_variable_dict("x", (list(capacidad), list(clientes)), lowBound=0)
    y = m.add_variable_dict("y", (list(capacidad),), cat="Binary")  # 1 si se construye
    m += (pulp.lpSum(fijo[k] * y[k] for k in capacidad)
          + pulp.lpSum(c[k][j] * x[k, j] for k in capacidad for j in clientes))
    for k in capacidad:
        m += pulp.lpSum(x[k, j] for j in clientes) <= capacidad[k] * y[k]
    for j in clientes:
        m += pulp.lpSum(x[k, j] for k in capacidad) >= clientes[j]
    for lugar in {k.localizacion: None for k in ab.candidatos}:  # un tamaño como mucho en cada una
        m += pulp.lpSum(y[k.id] for k in ab.candidatos if k.localizacion == lugar) <= 1
    if not m.solve(pulp.HiGHS(msg=False)).has_solution:
        raise ValueError("Ni construyendo en todas las localizaciones se cubre la demanda")
    coste = round(pulp.value(m.objective), 6)
    elegidas = [k for k in capacidad if y[k].value() > 0.5]
    coste_fijo = round(sum(fijo[k] for k in elegidas), 6)
    flujos, envios = _leer_envios(x)
    resumen = (f"Se construye {', '.join(elegidas)}: coste mínimo {coste:g} {p.moneda} "
               f"({coste_fijo:g} de construcción y mantenimiento y {coste - coste_fijo:g} de "
               f"transporte), con los envíos {envios}.")
    modelo = (
        "Variables: x_kj >= 0, unidades enviadas de la candidata k al destino j; "
        "y_k binaria, 1 si se construye la candidata k.\n"
        "Formulación (PL entera): min sum_k F_k y_k + sum_kj c_kj x_kj, con "
        "F_k = construcción_k + mantenimiento_k, s.a. sum_j x_kj <= capacidad_k y_k "
        "(cada candidata), sum_k x_kj >= demanda_j (cada destino), sum_k y_k <= 1 "
        "(tamaños de la misma localización), x_kj >= 0, y_k en {0, 1}.\n"
        f"Lectura: {resumen}"
    )
    return {"coste": coste, "candidatas": elegidas, "coste_fijo": coste_fijo, "flujos": flujos,
            "modelo": modelo, "resumen": resumen}

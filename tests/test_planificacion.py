from itertools import product
from pathlib import Path

import pytest

from siq025.modelo import cargar
from siq025.planificacion import acelerar, camino_critico

PROYECTOS = Path(__file__).parent.parent / "proyectos"


def test_camino_critico_del_ejemplo():
    r = camino_critico(cargar(PROYECTOS / "ejemplo.yaml"))
    assert r["duracion"] == 38
    assert r["criticas"] == ["B", "D", "E", "F"]
    assert r["actividades"]["A"]["holgura"] == 3
    assert r["actividades"]["C"]["holgura"] == 9


@pytest.mark.parametrize("ruta", sorted(PROYECTOS.glob("*.yaml")), ids=lambda r: r.stem)
def test_precedencias(ruta):
    p = cargar(ruta)
    if not p.actividades:
        pytest.skip("sin actividades")
    r = camino_critico(p)
    a = r["actividades"]
    for act in p.actividades:
        for i in act.precedentes:
            assert a[act.id]["es"] >= a[i]["ef"]  # no empieza antes de que acabe i
        assert a[act.id]["lf"] <= r["duracion"]
    assert r["criticas"]  # siempre hay alguna crítica


def test_acelerar_del_ejemplo():
    r = acelerar(cargar(PROYECTOS / "ejemplo.yaml"), 25)
    assert r["duracion"] == 25
    assert r["coste"] == pytest.approx(390)
    assert r["recortes"] == {"A": 2, "B": 5, "D": 5, "E": 3}


def test_acelerar_gana_a_todas_las_combinaciones():
    """Con la red del ejemplo y recortes de hasta 2 días, probar los 729 casos no mejora el PL."""
    p = cargar(PROYECTOS / "ejemplo.yaml")
    for a in p.actividades:
        if a.reduccion_max:
            por_dia = a.coste_reduccion / a.reduccion_max
            a.reduccion_max = min(a.reduccion_max, 2)
            a.coste_reduccion = por_dia * a.reduccion_max
    mejor = {}
    for dias in product(*(range(a.reduccion_max + 1) for a in p.actividades)):
        fin, coste = {}, 0
        for a, n in zip(p.actividades, dias):  # en el ejemplo están en orden
            fin[a.id] = max((fin[i] for i in a.precedentes), default=0) + a.duracion - n
            coste += n * a.coste_reduccion / a.reduccion_max if n else 0
        dura = max(fin.values())
        mejor[dura] = min(coste, mejor.get(dura, coste))
    for plazo in range(min(mejor), 39):
        barato = min(c for dura, c in mejor.items() if dura <= plazo)
        assert acelerar(p, plazo)["coste"] == pytest.approx(barato, abs=0.01)


def test_acelerar_sin_prisa_y_sin_solucion():
    p = cargar(PROYECTOS / "ejemplo.yaml")
    r = acelerar(p, 38)
    assert (r["coste"], r["recortes"]) == (0, {})
    with pytest.raises(ValueError, match="el proyecto dura"):
        acelerar(p, 5)


def test_acelerar_no_toca_las_fijas():
    p = cargar(PROYECTOS / "ejemplo.yaml")
    r = acelerar(p, 34, fijas=["A", "B"])
    assert not {"A", "B"} & set(r["recortes"])
    assert r["coste"] > acelerar(p, 34)["coste"]  # con menos donde elegir, sale más caro
    with pytest.raises(ValueError, match="No existen"):
        acelerar(p, 34, fijas=["Z"])

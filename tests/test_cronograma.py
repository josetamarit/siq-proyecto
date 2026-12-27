from pathlib import Path

import pytest

from siq025.cronograma import cronograma, curva_carga
from siq025.modelo import Actividad, Proyecto, cargar

PROYECTOS = Path(__file__).parent.parent / "proyectos"


@pytest.mark.parametrize("ruta", sorted(PROYECTOS.glob("*.yaml")), ids=lambda r: r.stem)
def test_cronograma(ruta, tmp_path):
    p = cargar(ruta)
    if not p.actividades:
        pytest.skip("sin actividades")
    r = cronograma(p, tmp_path / "salidas" / "gantt.png")
    assert Path(r["fichero"]).read_bytes().startswith(b"\x89PNG")
    assert max(fin for _, fin in r["calendario"].values()) == r["duracion"]
    for a in p.actividades:
        inicio, fin = r["calendario"][a.id]
        assert fin - inicio == a.duracion


def test_cronograma_sin_actividades(tmp_path):
    with pytest.raises(ValueError, match="actividades"):
        cronograma(Proyecto(nombre="Vacío"), tmp_path / "gantt.png")
    assert not (tmp_path / "gantt.png").exists()


def dia_a_dia(tramos):
    return [t["recurso"] for t in tramos for _ in range(t["desde"], t["hasta"])]


def test_curva_carga_del_ejemplo(tmp_path):
    r = curva_carga(cargar(PROYECTOS / "ejemplo.yaml"), tmp_path / "carga.png")
    assert r["pico"] == 11
    assert r["pico_nivelado"] == 9  # C espera a que acabe D
    assert r["retrasos"] == {"C": 7}
    assert Path(r["fichero"]).exists()


@pytest.mark.parametrize("ruta", sorted(PROYECTOS.glob("*.yaml")), ids=lambda r: r.stem)
def test_nivelar_no_cambia_el_trabajo_ni_el_plazo(ruta, tmp_path):
    p = cargar(ruta)
    if not p.actividades:
        pytest.skip("sin actividades")
    r = curva_carga(p, tmp_path / "carga.png")
    antes, despues = dia_a_dia(r["carga"]), dia_a_dia(r["carga_nivelada"])
    assert len(antes) == len(despues)
    assert sum(antes) == sum(despues) == sum(a.recurso * a.duracion for a in p.actividades)
    assert max(despues) == r["pico_nivelado"] <= r["pico"]


def test_nivelar_respeta_las_precedencias(tmp_path):
    p = Proyecto(nombre="Cadena", actividades=[
        Actividad(id="X", duracion=4, recurso=5), Actividad(id="Y", duracion=6, precedentes=["X"]),
        Actividad(id="B", duracion=2, recurso=5), Actividad(id="C", duracion=2, precedentes=["B"])])
    r = curva_carga(p, tmp_path / "carga.png")
    assert (r["pico"], r["pico_nivelado"]) == (10, 5)
    assert r["retrasos"] == {"B": 4, "C": 4}  # C no usa recurso, pero va después de B


def test_nivelar_no_alarga_el_proyecto(tmp_path):
    p = Proyecto(nombre="Justo", actividades=[
        Actividad(id="X", duracion=4, recurso=5), Actividad(id="Y", duracion=1, precedentes=["X"]),
        Actividad(id="B", duracion=3, recurso=5)])
    r = curva_carga(p, tmp_path / "carga.png")  # B solo tiene 2 días de holgura y harían falta 4
    assert r["pico"] == r["pico_nivelado"] == 10

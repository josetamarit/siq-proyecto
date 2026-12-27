from pathlib import Path

import pytest

from siq025.modelo import Actividad, Proyecto, cargar
from siq025.simulacion import simular_plazo

PROYECTOS = Path(__file__).parent.parent / "proyectos"


def test_pert_del_ejemplo():
    r = simular_plazo(cargar(PROYECTOS / "ejemplo.yaml"), 42)["pert"]
    assert r["camino"] == ["B", "D", "E", "F"]
    assert r["media"] == pytest.approx(39.67, abs=0.01)
    assert r["desviacion"] == pytest.approx(2.17, abs=0.01)
    assert r["probabilidad"] == pytest.approx(0.86, abs=0.01)


def test_monte_carlo_del_ejemplo():
    r = simular_plazo(cargar(PROYECTOS / "ejemplo.yaml"), 42)
    # A y C tienen margen de sobra: casi siempre manda B-D-E-F, y PERT acierta
    assert r["criticidad"]["B"] > 0.99
    assert r["probabilidad"] == pytest.approx(r["pert"]["probabilidad"], abs=0.02)


def test_dos_caminos_iguales_retrasan_mas_de_lo_que_dice_pert():
    p = Proyecto(nombre="Paralelo", actividades=[
        Actividad(id=i, duracion=10, duracion_opt=4, duracion_pes=16) for i in "AB"])
    r = simular_plazo(p, 10)
    assert r["pert"]["probabilidad"] == 0.5  # PERT solo mira un camino
    assert r["probabilidad"] == pytest.approx(0.25, abs=0.02)  # tienen que acabar los dos


def test_sin_incertidumbre():
    p = Proyecto(nombre="Fijo", actividades=[
        Actividad(id="A", duracion=3), Actividad(id="B", duracion=4, precedentes=["A"])])
    assert simular_plazo(p, 7)["probabilidad"] == 1
    assert simular_plazo(p, 6)["probabilidad"] == 0


def test_en_serie_monte_carlo_coincide_con_pert():
    """Con un solo camino, PERT no se deja nada: y las dos cuentas coinciden."""
    p = Proyecto(nombre="Serie", actividades=[
        Actividad(id=f"A{i}", duracion=10, duracion_opt=8, duracion_pes=12,
                  precedentes=[f"A{i - 1}"] if i else []) for i in range(9)])
    r = simular_plazo(p, 92)
    assert r["media"] == pytest.approx(r["pert"]["media"], abs=0.1)
    assert r["desviacion"] == pytest.approx(r["pert"]["desviacion"], abs=0.05)
    assert r["probabilidad"] == pytest.approx(r["pert"]["probabilidad"], abs=0.02)


def test_duraciones_mal_ordenadas():
    p = Proyecto(nombre="Mal", actividades=[Actividad(id="A", duracion=3, duracion_opt=5)])
    with pytest.raises(ValueError, match="A: "):
        simular_plazo(p, 4)

from pathlib import Path

from siq025.modelo import cargar, guardar

EJEMPLO = Path(__file__).parent.parent / "proyectos" / "ejemplo.yaml"
PROPIO = EJEMPLO.with_name("linea-esmaltado.yaml")


def test_carga_el_ejemplo():
    p = cargar(EJEMPLO)
    assert len(p.actividades) == 6
    assert p.actividades[2].precedentes == ["A", "B"]


def test_guardar_y_volver_a_cargar(tmp_path):
    p = cargar(EJEMPLO)
    guardar(p, tmp_path / "copia.yaml")
    assert cargar(tmp_path / "copia.yaml") == p


def test_carga_mi_proyecto():
    p = cargar(PROPIO)
    assert p.nombre == "Puesta en marcha de una línea de esmaltado"
    assert len(p.actividades) == 15
    assert len(p.abastecimiento.origenes) == 3
    assert len(p.abastecimiento.destinos) == 4
    assert len(p.abastecimiento.candidatos) == 6

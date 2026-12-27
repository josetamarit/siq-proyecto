from pathlib import Path

import pytest

from siq025.cronograma import cronograma
from siq025.modelo import Proyecto, cargar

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

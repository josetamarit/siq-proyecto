# siq-proyecto

**Autor:** José Tamarit Fernández

Proyecto de la asignatura SIQ025 (Gestión de código y planificación de la producción).

Es un servidor MCP para planificar proyectos industriales hablando con el asistente de VS Code. El asistente entiende la pregunta y elige la herramienta. Las cuentas las hace el servidor, con programación lineal (PuLP y HiGHS) y con simulación.

## Mi proyecto

Una azulejera de Castellón monta una línea de esmaltado nueva en su planta de Onda. Son 15 actividades, tres proveedores de esmalte que sirven a cuatro plantas y tres municipios donde se podría abrir un almacén. Los datos están en [`proyectos/linea-esmaltado.yaml`](proyectos/linea-esmaltado.yaml). De dónde sale cada uno, y cuáles son supuestos míos, lo cuento en [`proyectos/linea-esmaltado.md`](proyectos/linea-esmaltado.md).

![Diagrama de Gantt de la línea de esmaltado](salidas/linea-esmaltado-gantt.png)

El proyecto dura 93 días y lo marcan las licencias y la obra. La compra de la línea (E) va casi igual de justa: si se retrasa más de dos días, retrasa todo el proyecto. PERT no ve ese segundo camino: da un 75 % de probabilidad de acabar en 105 días, y al simular toda la red baja al 70 %.

La mayor carga son 11 personas a la vez, cuando la formación de los operarios coincide con las pruebas en vacío. No se puede repartir mejor sin alargar el proyecto, porque las pruebas solo tienen un día de margen.

## Cómo ejecutarlo

Hace falta [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pytest
```

Para usarlo desde el chat, abre la carpeta en VS Code e inicia el servidor `siq025`, que está en `.vscode/mcp.json`. Después, por ejemplo: «Carga el proyecto linea-esmaltado y dime cuánto dura».

## Herramientas

| Herramienta | Para qué sirve |
|---|---|
| `cargar_proyecto` | Abrir un proyecto de `proyectos/`, o crearlo vacío |
| `ver_proyecto` | Ver todos los datos |
| `validar_proyecto` | Buscar ciclos, precedentes que no existen y capacidad que no llega |
| `modificar_actividad` | Crear o cambiar una actividad; si el resultado no es válido, no guarda nada |
| `transporte` | Repartir los envíos con el menor coste |
| `cerrar_plantas` | Decidir qué orígenes se quedan abiertos |
| `localizar_planta` | Decidir dónde construir y de qué tamaño |
| `camino_critico` | Duración, holguras y actividades críticas |
| `acelerar` | Qué recortar para llegar a un plazo gastando lo mínimo |
| `cronograma` | Diagrama de Gantt |
| `curva_carga` | Personas por día y cuánto baja el pico usando la holgura |
| `simular_plazo` | Probabilidad de llegar a un plazo, con PERT y con Monte Carlo |

Las gráficas se guardan en `salidas/`.

## Cómo está organizado

`src/siq025/modelo.py` describe los datos y los valida. Los cálculos están en `abastecimiento.py`, `planificacion.py`, `cronograma.py` y `simulacion.py`, y no saben nada del servidor: se pueden usar y probar por separado. En `herramientas/` hay un fichero por herramienta, que solo llama al cálculo.

Los tests comparan los resultados con el ejemplo del curso (`proyectos/ejemplo.yaml`), que tiene solución conocida, y se repiten con mi proyecto.

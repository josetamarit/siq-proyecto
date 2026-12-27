# De dónde salen los datos de `linea-esmaltado.yaml`

Una azulejera de Castellón con cuatro plantas (Onda, L'Alcora, Vila-real y Nules) monta una línea de esmaltado nueva en la de Onda. La empresa es inventada. He buscado apoyo para los datos que se pueden consultar y, para el resto, he fijado una regla y la he aplicado siempre igual.

## Datos con fuente

| Dato | Valor | Fuente |
|---|---|---|
| Espera de las licencias (D) | un mes, unos 22 días laborables | Una fábrica de azulejos de más de 75 t/día necesita autorización ambiental integrada (RDL 1/2016, anejo 1, epígrafe 3.5). Si la modificación no es sustancial, puede hacerse cuando el órgano competente no se opone en un mes (art. 10.2). La Ley 6/2014 de la Generalitat fija el mismo mes para la licencia ambiental (art. 63.7) |
| Distancias entre municipios | de 5,2 a 35,7 km | Ruta por carretera entre centros urbanos con OSRM y OpenStreetMap, consultada el 27/12/2026 |
| Coste del camión | 1,52 €/km vacío y 1,79 €/km cargado | Observatorio de costes del Ministerio de Transportes, primer trimestre de 2026, vehículo articulado de carga general. Lo he leído citado en trans.info, no en el informe original |

## Supuestos

**Duraciones.** Son días laborables. La línea tarda 40 días en llegar (ocho semanas) y la impresora 25 (cinco semanas). No he encontrado plazos publicados por los fabricantes, así que son las dos cifras que habría que confirmar primero con una oferta.

**Optimista y pesimista.** No son simétricas. La licencia no puede bajar del mes de espera, y sube a dos si piden documentación. Las pruebas con esmalte pueden irse al doble, porque cada corrección de tono obliga a volver a cocer.

**Coste de cada actividad.** Personas × días × tarifa, más lo que haya que comprar o alquilar.

| Personal | €/persona y día | Actividades |
|---|---|---|
| Ingeniería | 320 | A, B, C, D, E, F, O y dos personas en N |
| Programación de autómatas | 360 | K |
| Montaje y electricidad | 264 | H, I, J, M |
| Obra civil | 224 | G |
| Operarios de planta | 200 | L y cuatro personas en N |

Compras y alquileres: 407 200 € la línea, 372 000 € la impresora, 43 496 € los materiales de obra, 22 160 € los de la instalación eléctrica y el aire, 6 656 € la grúa y los medios de montaje, 2 664 € el técnico del fabricante de la impresora, 6 280 € las licencias y el cuadro de autómatas, 2 960 € las tasas y el proyecto visado, 1 920 € el esmalte y las piezas de prueba y 680 € el organismo de control.

**Reducción.** Con dos horas más al día y algún sábado se recorta, como mucho, el 25 % de la duración, redondeando hacia abajo. Cada día recortado cuesta el 75 % de la mano de obra de un día, que es el recargo que supongo para las horas extra. Hay tres excepciones:

- D y O no se reducen: dependen de la Administración y del organismo de control.
- E baja hasta 5 días, a 3 000 € cada uno, por prioridad en el taller y transporte urgente.
- F baja hasta 5 días, a 2 500 € cada uno, por el mismo motivo.

En el YAML, `coste_reduccion` es el coste de recortar todos los días posibles, no el de uno.

**Abastecimiento.** Todo va por semana. Tres proveedores de esmalte sirven a las cuatro plantas, que gastan 110 t. Los proveedores pueden dar 185 t, y 115 t si falla el más grande. El coste fijo de cada uno es lo que cuesta mantenerlo homologado: ensayos, auditoría y muestras.

**Transporte.** 4 €/t de carga y descarga más los kilómetros. Un camión de 24 t va cargado y vuelve vacío, así que cada kilómetro cuesta (1,52 + 1,79) / 24 = 0,138 €/t. Dentro del mismo municipio cuento 3 km.

**Almacén nuevo.** El pequeño (S) mueve 60 t por semana y cuesta 450 000 €; el grande (L), 95 t y 620 000 €. Reparto la inversión en 10 años de 50 semanas para sumarla con el transporte, que también es semanal. En L'Alcora el suelo abarata la inversión un 10 % y en Vila-real la encarece un 5 %. El grande carga con muelle, y por eso la manipulación baja de 4 a 3 €/t.

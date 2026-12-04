---
id: ADR-027
titulo: En Inglés se programa solo el NRC, sin liga con el club de conversación
estado: aceptado
fecha: 2026-12-03
fuentes: [C256, C242, C52]
temas: [idiomas, nrc, matricula]
---
# ADR-027 · En Inglés se programa solo el NRC, sin liga con el club de conversación

## Contexto
El ADR-019 unía el NRC teórico y el del club de conversación con una liga (TA y PA en SSASECT y SSADETL), y así se probó en TEST en el periodo 202656 (NRC 10010 a 10013 y 10024). El 03/12/2026 el usuario informó que, **por decisión interna de la USS**, los NRC de Inglés se crean **solo como NRC, sin ligas**, igual que en Computación y Emprendimiento (C256). La hoja de NRC de producción del verano 202721 ya trae los NRC de Basic I sin NRC de club (C242).

## Decisión
- Cada curso de Inglés se programa con **su NRC**, sin liga y sin NRC de club ligado. No se llenan «Liga» en SSASECT ni «Conector de liga» en SSADETL.
- Se sigue el mismo recorrido que en los otros dos centros: crear el NRC, horario, docente, fórmula (SHAGCOM), asistencia, matrícula, notas y pase a historia.

## Alternativas descartadas
- **Teórico y club unidos por una liga (ADR-019):** la USS decidió no usarla.

## Consecuencias
- El alumno se matricula en un solo NRC; no hace falta el sobrepaso de «Enlaces» (SFAROVR) ni poner «Ligas» en Fatal en SOATERM por Inglés.
- Lo probado con ligas en TEST (NRC 10010 a 10013 y 10024, diagrama `07-ligas-teorico-y-club`, `centros/idiomas/pruebas-test.md`) queda como historia y debe marcarse así en `centros/idiomas/datos.json` y en los diagramas.
- Falta saber cómo se dicta y registra el club de conversación (si existe aparte o forma parte del NRC). Ver U27.

## Criterio de salida
Que la USS vuelva a pedir el club como NRC aparte o con liga.

## Relacionado
- Reemplaza a [ADR-019](ADR-019-ligas-ingles.md). · [ADR-006](ADR-006-partes-de-periodo.md)

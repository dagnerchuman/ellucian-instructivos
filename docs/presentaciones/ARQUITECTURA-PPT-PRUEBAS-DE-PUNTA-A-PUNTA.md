# Arquitectura de los PPT: pruebas de punta a punta de los tres centros

Elaborado por: Dagner Anibal Chuman Lluen · borrador para aprobar, 03/12/2026 (C256)

Este documento dice **qué PPT y qué afiches se van a hacer, con qué plantilla, con qué datos y cómo**, antes de generar ninguno. Cuando lo apruebes, se construyen en el orden de la sección 10.

---

## 1. Qué se pide

- Hacer los PPT **de todos los procesos desde 0**, empezando por **un PPT de prueba de punta a punta por centro**: Emprendimiento, Computación (Centro de Informática) e Inglés.
- Usar como base la plantilla **`docs/presentaciones/ppts-ellucian/Ppt. USS 2026.pptx`**.
- **Inglés va sin ligas**, solo con su NRC, igual que los otros dos centros. Es una decisión interna de la USS: ya quedó como **ADR-027**, que reemplaza al ADR-019 (C256).

## 2. Lo que hay hoy (revisado a fondo)

### 2.1 La plantilla `Ppt. USS 2026.pptx`
Formato 16:9 (13,33 × 7,5 pulgadas), con 9 diapositivas. Cada una es **una imagen de fondo a pantalla completa**; los textos van encima.

| N.º | Qué es | Para qué la usaremos |
|---|---|---|
| 1 | Morado liso con el lema «Transforma tu mundo en la U / más retadora del país» | Portada alternativa |
| 2 a 5 | Foto de un campus arriba y banda morada abajo con el lema | **Portada** del PPT (una foto distinta por centro) |
| 6 | Morado con rayas en diagonal, con los cuadros «Título» y «Subtítulo» | **Divisor de fase** |
| 7 | Blanco, logo USS arriba a la izquierda y líneas moradas a la derecha | **Contenido** (pasos con captura) |
| 8 | Igual que la 7, con líneas verdes | **Contenido** alterno (resultado, dudas, glosario) |
| 9 | Verde, con logo USS y direcciones de los campus | **Cierre** |

**Área útil en las diapositivas de contenido (7 y 8):** de x 0,3 a 11,0 pulgadas (a la derecha están las líneas) y de y 0,95 a 7,2 (el logo USS ocupa la esquina de arriba a la izquierda).

**Diferencias con los PPT anteriores (temas 1 a 4):**
- Aquellos usan otro diseño: morado con los logos USS y Ellucian, foto de estudiantes, título en verde y pie «Elaborado por:».
- La plantilla 2026 **no trae el logo de Ellucian ni el pie de autor**: se agregarían encima (el logo de Ellucian se toma del PPT 4).

### 2.2 El generador actual (`documentos-uss/scripts/pptx/ussdeck.py`)
- Está hecho para la plantilla anterior, la del tema 2: usa sus diapositivas 1, 3, 5, 6, 7 y 23.
- **No sirve tal cual** para la 2026, que tiene otras diapositivas y otra geometría. Hay que ajustarlo (sección 7).
- Sus piezas sí se reutilizan: texto enriquecido, tarjetas, flechas, tablas nativas, marcadores numerados y `finalize()`, que hace que el PPT abra sin «reparar».

### 2.3 Los datos de cada prueba (fuente única: `centros/<centro>/datos.json`, ADR-002)

| Centro | Prueba | Pasos | Capturas anotadas | Estado |
|---|---|---|---|---|
| Emprendimiento | NRC **10047**: ESGE 00117 «Emprendimiento I», sección C, 202656, parte P06; alumno de prueba S00912627 | **17**, en 4 fases | **69**, con cuadros numerados (`anotadas/`) | Completa (C222 a C252) |
| Computación | NRC **10045**: ESEC 00701 «Google», 202656, parte X07 | **14**, en 3 fases | **66** | Completa (C180 a C190) |
| Inglés | — | — | **0** | **Sin hacer.** Lo de TEST 202656 (NRC 10010 a 10041) se hizo **con ligas** y ya no aplica (ADR-027) |

Cada paso de `datos.json` ya trae lo que necesita una diapositiva:
- `codigo`: la página de Banner;
- `accion`, `dato`, `quien` y `resultado`;
- `cita`: el instructivo y la diapositiva, y la C## del registro;
- `nota`;
- `tabla`: Campo, Valor, Quién lo pone y Nota;
- `capturas`: archivo, texto y los **cuadros numerados**.

**Los PPT se generan desde ahí. No se reescribe nada a mano.**

Para el **periodo**, las capturas de la Capacidad 1 del 202721 están en `centros/comun/diagramas/01-capacidad-1-periodo-202721/capturas` (25).

## 3. Decisión de diseño

- **Dirección:** institucional de la USS, con foto en la portada y diapositivas blancas y limpias para el trabajo en Banner. Nada de efectos: es una guía de operación.
- **Color:**
  - morado USS #7030A0 (oscuro #5C2193) y verde #4EA72E / #92D050, de la plantilla;
  - **un color de acento por centro**: Inglés #7030A0, Informática #0E8A5F y Emprendimiento #C2501C (skill `documentos-uss`).
- **Letra:** la de la plantilla. Títulos en mayúsculas, como en los temas 1 a 4.
- **Regla de las capturas:**
  - la captura real de TEST, ya anotada, ocupa unos **dos tercios** de la diapositiva;
  - los números de los cuadros coinciden con los pasos del panel derecho;
  - **sin pie de foto debajo de la captura**: el texto va en el panel (regla de la casa).
- **Siglas con su significado entre paréntesis** la primera vez que aparecen, más una diapositiva de glosario (ADR-004 y ADR-017).

## 4. Catálogo de diapositivas (los únicos tipos que se usan)

| Tipo | Base | Contenido |
|---|---|---|
| **A. Portada** | 2 a 5 | Título «PRUEBA DE PUNTA A PUNTA», centro, NRC y periodo; logos USS y Ellucian; «Elaborado por: Dagner Anibal Chuman Lluen» |
| **B. Mapa del recorrido** | 7 | Flujo con flechas: las fases y sus páginas (SSASECT › SIAASGN › … › SHACRSE), el paso marcado con el color del centro y «quién lo hace» debajo |
| **C. Ficha del caso** | 8 | Tarjetas: curso, sección, parte y fechas, horario, aula, docente, alumno de prueba y fórmula de notas |
| **D. Divisor de fase** | 6 | «FASE 1 · ABRIR Y PREPARAR EL NRC» y, en el subtítulo, qué se logra en la fase |
| **E. Paso con captura** | 7 | Título «N.º · PÁGINA · acción» (ej. «3 · SSASECT (Programar NRC) · asignar el docente»). Captura a la izquierda (≈ 7,2 in de ancho). A la derecha: los pasos numerados igual que los cuadros, un recuadro «Quién lo hace», el resultado en verde y la cita abajo (instructivo y diapositiva, C##) |
| **E2. Paso con dos capturas** | 7 | Antes y después, o dos pestañas de la misma página; mismo panel |
| **F. Tabla de campos** | 8 | Solo si el paso tiene más de 6 campos: tabla nativa pequeña (Campo, Valor, Quién lo pone) |
| **G. Resultado** | 8 | Lo que quedó probado, con una marca por fase y el dato final (ej. «Nota 17 en SHACRSE») |
| **H. Dudas** | 8 | Separadas en «Para Ellucian» y «Para la USS», con su E## o U## (ADR-017) |
| **I. Glosario** | 8 | Siglas y páginas usadas en el PPT |
| **J. Cierre** | 9 | La diapositiva verde de la plantilla, sin cambios |

## 5. Estructura de cada PPT

Las **mismas fases** en los tres centros, para que se puedan comparar. Si un centro no tiene un paso, la diapositiva dice por qué.

| Fase | Pasos (páginas) | Emprendimiento 10047 | Computación 10045 | Inglés (nuevo) |
|---|---|---|---|---|
| 0 · Antes del NRC | Periodo y parte abiertos (SOATERM), curso en la malla (SMAAREA) | 5 | 5 | por hacer |
| 1 · Abrir y preparar el NRC | SSASECT crear, horario, docente y cupo; SIAASGN carga | 1, 2, 3, 4, 8 | 1, 2, 3, 4 | por hacer, **sin liga** |
| 2 · Evaluación y asistencia | SHAGCOM fórmula; SOAATRK regla de asistencia | 6, 7 | 6, 7 | Fórmula Idiomas A1-B1: CI 55 y PO 45 con subcomponentes (C254) |
| 3 · Alumno y matrícula | GOAMTCH crear, SAAQUIK admitir, SFAREGS matricular | 9, 10, 11 | 8 (alumno ya existía) | por hacer |
| 4 · Clases | Docente principal; Autoservicio: pasar lista e ingresar notas | 12, 13, 14 | 9, 10 | por hacer |
| 5 · Cierre | SFASLST nota final, (baja DD), SHRROLL pase a historia, SHACRSE nota en la historia | 15, 16, 17 | 11, 12, 13, 14 | por hacer |

**Cantidad estimada de diapositivas:**
- **Emprendimiento:** unas **30**. Son 1 portada, 1 mapa, 1 ficha, 6 divisores, unas 17 de pasos (una por paso; la segunda captura del paso va en E2 si es necesaria), y una de resultado, una de dudas, una de glosario y el cierre.
- **Computación:** unas **27**.
- **Inglés:** unas **30**, cuando esté hecha la prueba.

Con 69 capturas no entran todas: en cada paso se eligen **las que muestran el dato clave y el resultado**. Las demás siguen en el sitio (guía del NRC).

### «Hoy en SEUSS / En Ellucian / Resultado» (ADR-017)
- En cada **divisor de fase**, una línea «Hoy en SEUSS» con lo que hace hoy el centro.
- En cada **paso**, la cita del instructivo (En Ellucian) y el resultado en verde.

Lo de SEUSS sale solo de lo que dijiste tú (`registro.md`). Donde no haya nada, **no se inventa**: la línea se omite.

## 6. El caso de Inglés: falta hacer la prueba

No hay ninguna prueba de Inglés sin liga ni capturas. Propuesta, igual que el 10047:
- **Curso:** Basic I en TEST (en 202656 es `ESEP 02456`; confirmar si se usa el código de producción `ESEP 06083`, C242).
- **El NRC:** uno nuevo, **sin liga**, con su parte I del periodo, horario, aula `SAUVIR` / `SALA-VIRT`, docente `100582059` y un cupo.
- **La fórmula:** la de Idiomas A1-B1 de producción (CI 55 y PO 45 con subcomponentes, C254).
- **Alumno de prueba:** uno nuevo o uno que ya exista (como S00912627 en Emprendimiento), y de ahí de punta a punta hasta SHACRSE.

**¿Quién la hace?**
- **(a)** La hago yo en TEST con el navegador (skill `workflow-pruebas-test`), con capturas anotadas como las de los otros centros.
- **(b)** O tú la haces y me mandas las capturas.

## 7. Cómo se construye (sin escribir datos a mano)

1. **Plantilla:** se usa `docs/presentaciones/ppts-ellucian/Ppt. USS 2026.pptx`. Según el ADR-023, los entregables van en `docs/presentaciones/`, así que se propone mover ahí la carpeta (los 5 PPT y la plantilla).
2. **Ajustar `ussdeck.py`** a la plantilla 2026:
   - el nuevo mapa de diapositivas base: portada 2 a 5, divisor 6, contenido 7 y 8, cierre 9;
   - la nueva área útil;
   - agregar el logo de Ellucian y el pie de autor.
   El modo anterior se mantiene para no romper los PPT ya hechos.
3. **Un solo generador para los tres centros:** `documentos-uss/fuentes/build_pruebas.py <centro>`. Lee `centros/<centro>/datos.json` (pasos, fases, capturas `anotadas/`, citas) y arma los tipos A a J. Si cambia un dato, se regenera y el PPT coincide con el sitio.
4. **Nombre del archivo:** en mayúsculas.
   - `PRUEBA DE PUNTA A PUNTA - EMPRENDIMIENTO - CENTROS EMPRESARIALES.pptx`
   - `PRUEBA DE PUNTA A PUNTA - CENTRO DE INFORMÁTICA - CENTROS EMPRESARIALES.pptx`
   - `PRUEBA DE PUNTA A PUNTA - INGLÉS - CENTROS EMPRESARIALES.pptx`
5. **Revisión (`ciclo-de-la-ia`):**
   - `validate.py` de la skill pptx;
   - convertir a PDF y revisar cada diapositiva como imagen: que nada se corte ni se tape con las líneas de la derecha, y que los números de los cuadros coincidan con el panel;
   - corregir y volver a revisar.
   - **Ojo:** en esta Mac no está LibreOffice, que es lo que convierte el PPT a imagen. Hay que instalarlo (`brew install --cask libreoffice`, con tu permiso). Si no, la revisión visual la haces tú en PowerPoint.

## 8. Afiches por fase (al final)

Cuando estén los tres PPT, se hace **un afiche por fase**: 6 afiches, de la fase 0 a la 5 de la sección 5. Son para imprimir y pegar junto a la computadora de quien opera Banner, como el afiche «Términos de Banner» del 26/10.

**Un afiche por fase, con los tres centros juntos.** Las páginas y el orden son los mismos en los tres; lo que cambia es el dato. Así se imprimen 6 hojas y no 18.

**Contenido de cada afiche (A4 vertical, una hoja):**
1. **Encabezado:** «FASE 2 · EVALUACIÓN Y ASISTENCIA», con los logos USS y Ellucian.
2. **Franja de las 6 fases**, con la del afiche resaltada, para que se sepa qué va antes y qué va después.
3. **Los pasos de la fase**, uno debajo del otro y unidos por flechas. Cada paso lleva:
   - la página con su significado, por ejemplo «SHAGCOM (Definición de componentes calificables)»;
   - quién lo hace;
   - los campos clave en el orden de la pantalla (C87);
   - **una captura chica anotada**, la que muestra el dato clave.
4. **«En cada centro»:** tres columnas con el color de cada centro y el dato real de la prueba. Por ejemplo, en la fase 2:
   - Emprendimiento: la fórmula de Emprendimiento I;
   - Computación: VIG_11 con ATTRGRD y 70 % de asistencia;
   - Inglés: CI 55 y PO 45.
5. **«Ojo»:** 2 o 3 errores que ya pasaron en TEST, con su C##. Por ejemplo: «Debe configurar los controles del libro de calificaciones en SHAEGBC» (C91), o el docente que no es el principal y ve el libro solo de lectura (C250).
6. **Pie:** «Elaborado por: Dagner Anibal Chuman Lluen», la fecha y la fuente (instructivo y diapositiva).

**Cómo se hace:**
- Con el mismo pipeline de PDF de los afiches anteriores (`documentos-uss/scripts/pdf/common.py`).
- Un generador nuevo, `documentos-uss/fuentes/afiche/build_afiche_fase.py <fase>`, que lee los mismos `datos.json` que los PPT. Así el afiche, el PPT y el sitio dicen lo mismo.
- La revisión es la misma: abrirlo, verlo como imagen y corregir.

**Cómo quedó la muestra (fase 1, 04/12/2026):** el «En cada centro» va dentro de cada paso (tres líneas con el color del centro), así el dato queda junto a su captura. Los pasos van en dos columnas. Inglés muestra sus códigos confirmados (ESEP, partes I01 a I12, MI03-01 y MI03-02) y «Mismo paso» donde falta su prueba sin liga (C257).

**Nombre y carpeta:** `docs/afiches/FASE 2 - EVALUACIÓN Y ASISTENCIA - AFICHE - CENTROS EMPRESARIALES.pdf`. Si te sirve para mandarlo por WhatsApp, también en PNG.

## 9. Lo que cambia en la base por el ADR-027 (Inglés sin ligas)

Ya está hecho: el **ADR-027** (aceptado), el **ADR-019** marcado como reemplazado y la entrada **C256** en el registro.

Falta, y se haría junto con el PPT de Inglés:
- `centros/idiomas/datos.json`: el bloque `ligas` pasa a «historia»; los NRC 10010 a 10041 se marcan «probados con liga, ya no aplica».
- `centros/idiomas/pruebas-test.md`: reescribir los bloques 1 y 3 sin liga.
- La skill `centro-idiomas` y la guía de casuísticas.
- El diagrama `07-ligas-teorico-y-club`: se archiva o se marca como historia, y se regeneran los diagramas.

## 10. Orden de trabajo propuesto

1. ~~Muestra de cada tipo (A a J) con el 10047~~: aprobada el 04/12/2026 («Aprobado, sigue»).
2. ~~PPT completo de **Emprendimiento** (10047)~~: hecho, 30 diapositivas.
3. ~~PPT de **Computación** (10045)~~: hecho, 27 diapositivas.
4. **Inglés: para otro momento** (04/12/2026, el usuario: «ya teniendo computacion como ejemplo es más que suficiente. es lo mismo para todos»). El PPT de Computación sirve de modelo para los tres centros; cuando se retome, falta la prueba sin liga en TEST (sección 6) y agregar `idiomas` a `CENTROS` en `build_pruebas.py`.
5. Actualizar la base por el ADR-027 (sección 9).
6. ~~**Afiches por fase**~~: hechos los 6 el 04/12/2026 (sección 8). Plan original: primero el de la fase 1 como muestra, para que apruebes el diseño, y después los demás.
7. Después, los temas que faltan con la misma arquitectura: **5 Inscripción, 6 Tutoría, 7 Jefatura, 8 Docente (asistencia y notas) y 9 Finanzas**.

## 11. Para aprobar

1. ¿Está bien el **catálogo de diapositivas** (sección 4) y las **fases comunes** a los tres centros (sección 5)?
2. ¿Una diapositiva por paso, unas **30 por PPT**, o lo quieres más resumido?
3. ~~**Inglés:** ¿quién hace la prueba y con qué código?~~ Queda para otro momento (paso 4 de la sección 10).
4. ¿**Muevo** `ppts-ellucian/` a `docs/presentaciones/` (ADR-023)?
5. ¿**Instalo LibreOffice** para revisar las diapositivas como imágenes?
6. **Afiches:** ¿uno por fase con los tres centros juntos (6 hojas) o uno por fase y por centro (18)? ¿También en PNG?

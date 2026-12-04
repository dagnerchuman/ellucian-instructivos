# Preguntas frecuentes de operación: NRC de producción del verano 202721

Respuestas cortas para el asistente IA y para cualquier agente, tomadas de la hoja «NRC VERANO 202721 CENTROS EMPRESARIALES» tal como estaba el **04/12/2026** (C258; la primera lectura, del 25/11, es C242). El usuario la sigue llenando mientras se carga la data de producción, así que es una foto de ese día. Se leen las pestañas «NRC PROD-EMPRENDIMIENTO», «NRC PROD-COMPUTACION», «PROPUESTA NRC PROD-IDIOMAS» (ya con NRC) y «FÓRMULAS CALIFICACIÓN»; las que empiezan con «0» son copias viejas. Cada pregunta es un fragmento de la base del asistente. Si la respuesta no está aquí ni en el registro, se dice «No lo sé» (ruta de escape).

Tema de este archivo: los NRC, cursos, códigos, partes y horarios de producción en 202721. Las fórmulas de calificación están en `ref-preguntas-frecuentes-formulas-de-calificacion.md`; el periodo 202721 tal como está en TEST, en `ref-preguntas-frecuentes-periodo-202721.md`. Desde el 04/12/2026 el NRC base de cada centro, su parte y su fórmula también están en `centros/<centro>/datos.json › produccion_202721` (los usan los afiches).

### ¿Qué NRC hay en producción en 202721?
Según la hoja de NRC de producción del 04/12/2026 (C258), hay **109 NRC** en el periodo `202721`, del `1002` al `1111`, en una sola numeración para los tres centros (el periodo es uno solo, ADR-026):
- **Emprendimiento:** 15 NRC, parte `P02`: `1002`, `1006`, `1009` y `1010` (Emprendimiento I); `1011` a `1014` y `1016` (II); `1017` a `1021` y `1023` (III).
- **Computación:** 24 NRC, parte `X02`: 4 de Computación II y III (`CMEMC13`) y 20 de ProTech XP (`CMEMC38`), del `1033` al `1111`.
- **Idiomas:** 70 NRC, partes `I03` e `I04`, del `1004` al `1106`, **solo NRC, sin liga** (ADR-027): la columna LIGA está vacía.

Todos cobran («COBRA: SI»). Emprendimiento ya trae el docente por nombre, sin su código; Computación e Idiomas, sin docente. Emprendimiento y Computación van en `SAUVIR` / `SALA-VIRT`; para Idiomas la hoja no trae aula.

### ¿Qué NRC y horarios tiene Emprendimiento en 202721?
Programa `MMEMM01`, departamento `EMEM`, parte `P02`, aula `SAUVIR` / `SALA-VIRT` y HT 4 (C242, sin cambios el 04/12, C258). Todos son de dos días por semana, 2 horas cada día:
- **Emprendimiento I** (`ESGE 00499`, regla `MM01-01`): `1002` sección E, Lun y Jue 15:30–17:30 · `1006` F, Mar y Vie 19:00–21:00 · `1009` G, Mié y Sáb 09:00–11:00 · `1010` H, Mar y Vie 16:00–18:00.
- **Emprendimiento II** (`ESGE 00500`, regla `MM01-02`): `1011` F, Lun y Jue 09:00–11:00 · `1012` G, Mar y Vie 15:30–17:30 · `1013` H, Mié y Vie 19:00–21:00 · `1014` I, Mar y Sáb 09:00–11:00 · `1016` J, Lun y Vie 16:00–18:00.
- **Emprendimiento III** (`ESGE 00501`, regla `MM01-03`): `1017` G, Lun y Jue 19:00–21:00 · `1018` H, Mar y Vie 15:30–17:30 · `1019` I, Mié y Vie 19:00–21:00 · `1020` J, Mar y Sáb 09:00–11:00 · `1021` K, Lun y Vie 16:00–18:00 · `1023` L, Mar y Jue 09:00–11:00.

Desde el 04/12 la hoja trae el docente de cada NRC por nombre, todavía sin su código (ID); en algunos NRC hay dos docentes, uno por día (C258).

### ¿Qué NRC y horarios tiene Computación en 202721?
Departamento `EMCI`, parte `X02`, aula `SAUVIR` / `SALA-VIRT`, HT 10.5 y HP 0 (hoja del 04/12/2026, C258). La materia es `ESEP`, aunque son del departamento `EMCI`.
- **Computación II** (`ESEP 06629`, programa `CMEMC13`, regla `MC13-03`): `1003` sección B, Lun, Mié y Vie 19:00–22:30 · `1007` C, Mar, Jue y Sáb 19:00–22:30.
- **Computación III** (`ESEP 06630`, `CMEMC13`, regla `MC13-04`): `1008` C, Lun, Mié y Vie 19:00–22:30 · `1024` D, Mar, Jue y Sáb 08:00–11:30.
- **ProTech XP** (programa `CMEMC38`, regla `MC38-01`): Ofimática Word 365 (`ESEP 02492`): `1033` D, `1034` E, `1035` F y `1036` G · Ofimática Excel 365 (`02493`): `1037` a `1040` · Diseño con Canva (`02494`): `1041`, `1092`, `1094`, `1096` y `1098` · Microsoft Excel Asociado (`02496`): `1101` y `1103` · Diseño Web (`02498`): `1107` · AutoCAD 2D (`02497`): `1108` · AutoCAD 3D (`02499`): `1109` · Talleres de certificación internacional Word (`02511`): `1110` y Excel (`02512`): `1111`.
- Los horarios son de tres días por semana (Lun, Mié y Vie o Mar, Jue y Sáb), de 08:00 a 11:30 o de 19:00 a 22:30; los dos talleres de certificación, dos días de 08:00 a 11:30.

Frente al 25/11 (C242): Computación II y III pasaron de `ESEP 05023` y `05024` a `06629` y `06630` (U59), las horas de 19:00–22:00 a 19:00–22:30, y los cursos ProTech dejaron de ser propuesta, con materia `ESEP` y no `ESEC`, todos en `X02` (U60).

### ¿Qué NRC y horarios tiene Idiomas en 202721?
Programa `IMEMI03`, departamento `EMID`, HT 8, **solo NRC, sin liga** (ADR-027). La pestaña «PROPUESTA NRC PROD-IDIOMAS» ya trae **70 NRC** (04/12/2026, C258); la de producción vieja empieza con «0»:
- En `I03`: Basic I (`ESEP 06083`, regla `MI03-01`): `1004`, `1015`, `1022` y `1025` a `1031` (10) · Basic II (`06084`): `1032` y `1042` a `1055` (15) · Intermediate I (`06086`, regla `MI03-02`): `1069` a `1078` (10) · Intermediate II (`06087`): `1079` a `1088` (10).
- En `I04`: Basic III (`06085`): `1056` a `1068` (13) · Intermediate III (`06088`): `1089` a `1106`, intercalados con NRC de Computación (12).
- Cada sección tiene clases dos o tres días y una sesión extra entre paréntesis (sábado, domingo o miércoles). Ejemplo, `1004` sección E: Lun, Mié y Vie 14:00–16:00 (sábado 11:00–13:00).

La hoja no trae aula ni docente para Idiomas.

### ¿Qué códigos de curso nuevos se usan en producción y cuáles eran los de TEST?
En producción no se usan los cursos de TEST (C242, C258):

| Curso | En TEST | En producción 202721 |
|---|---|---|
| Emprendimiento I, II y III | `ESGE 00117`, `00118` y `00119` (HT 1, HP 2) | `ESGE 00499`, `00500` y `00501` (HT 4) |
| Basic I, II y III | `ESEP 02456`, `02457` y `02458` (HT 4, HP 3) | `ESEP 06083`, `06084` y `06085` (HT 8) |
| Intermediate I, II y III | `ESEP 02693`, `02721` y `02997` (HT 4, HP 3) | `ESEP 06086`, `06087` y `06088` (HT 8) |
| Computación II y III | No se vieron | `ESEP 06629` y `06630` (HT 10.5, HP 0) |
| Ofimática Word 365 y Excel 365 | `ESEC 00650`, `00678` y `00679` | `ESEP 02492` y `02493` |
| Diseño con Canva y Excel Asociado | `ESEC 00680` y `00682` | `ESEP 02494` y `02496` |
| AutoCAD 2D y 3D, Diseño Web | No se vieron; Diseño Web era `ESEC 00684` | `ESEP 02497`, `02499` y `02498` |
| Talleres de certificación Word y Excel | No se vieron | `ESEP 02511` y `02512` |

En producción todos los cursos de Computación van con la materia `ESEP`; en TEST usaban `ESEC` (U18).

### ¿Qué parte de periodo usa cada centro en 202721?
En la hoja de producción (C258):
- **Idiomas:** `I03` para Basic I y II e Intermediate I y II; `I04` para Basic III e Intermediate III.
- **Computación:** `X02`, todos sus cursos.
- **Emprendimiento:** `P02`.

Fechas de esas partes en 202721, tal como se vieron en TEST (C238): `P02` del 03-FEB al 11-ABR-2027 (10 semanas), `X02` del 01-FEB al 27-MAR (8), `I03` del 01-FEB al 31-MAR (9) e `I04` del 01-FEB al 30-ABR (13). Que sean las de producción lo confirma cada jefatura (U58).

# Preguntas frecuentes de pregrado (Manual Maestro v7): programación del NRC y evaluación

Preguntas frecuentes de **pregrado** para el asistente IA, tomadas del **Manual Maestro v7.1** de Registros Académicos de la USS (Ing. Elías Josué Dávila Bustamante, 25/11/2026; 45 procesos y 331 capturas de los instructivos), leído el 03/12/2026 (C255). **No son datos de los centros:** sirven para que el asistente responda preguntas generales de Banner (qué página, en qué orden, qué no confundir). Si la pregunta es de un centro, manda lo confirmado en el registro y en `centros/<centro>/datos.json`; los valores de aquí (códigos, notas mínimas, ejemplos) se dicen como «en pregrado» o «de ejemplo». Cita: «Manual Maestro v7, proceso <nombre>». Cada pregunta es un fragmento de la base del asistente (C197). Lo de procesos masivos, admisión y cierre está en `ref-preguntas-pregrado-procesos-y-cierre.md`.

### ¿Liga, lista cruzada, varias reuniones o NRC separados? ¿Cómo elijo?
Tabla de decisión del manual (panel «Novedades v7»):

| Situación | Qué usar | Páginas |
|---|---|---|
| Teoría y práctica del **mismo curso** deben inscribirse juntas | **Liga** | SSASECT (campo Liga) + SSADETL |
| Varios NRC de **distintos programas** comparten clase, docente, aula y horario | **Lista cruzada** | SSAXLST + SSASECT + SSAXMTI |
| Un **mismo grupo** tiene clases en días u horas distintos | **Varias reuniones** en el mismo NRC | SSASECT |
| Dos grupos con **nota mínima o evaluación distinta** | **NRC independientes** | SSASECT + SCACRSE/SCRGMOD + SHAGCOM |

Liga, lista cruzada y «Socio de integración» son campos distintos de SSASECT: no se intercambian sus códigos. En los centros, la liga ya se usa en Inglés (NRC teórico y club, ADR-019).

### ¿Cómo pongo dos horarios a un mismo grupo?
En **un solo NRC**, no en otro (manual, «Un grupo, varios horarios, un solo NRC» y proceso «Programar horarios»):
1. SSASECT › periodo y NRC › **Instructor y horas de reunión › Fechas de reunión**.
2. Una **fila por cada franja**: días, fechas, hora de inicio y fin, tipo de reunión. Si cada franja tiene otro docente, use otro **indicador de sesión** (01, 02).
3. **Créditos y ubicación de reunión**: edificio y aula **en cada fila**; asignar el aula en una fila no la copia a las demás.
4. Guardar, salir y **volver a consultar** el NRC: deben estar todas las filas y ningún NRC nuevo.

En la hoja de control colaborativa, la fila que solo agrega un horario deja **Grupo/sección y NRC vacíos** y sigue a cargo de quien creó el NRC.

### ¿Cómo se arma una lista cruzada (SSAXLST y SSAXMTI)?
Para NRC de varios programas que se dictan juntos (proceso «Crear listas cruzadas de NRC»):
1. Defina qué NRC comparten **clase, docente, horario y aula**, y elija **un NRC de referencia** por lista. Teoría y cada práctica con horario distinto van en **listas distintas**.
2. **SSASECT**: cree los NRC. Solo el de **referencia** lleva reuniones, aula y docente; los secundarios, todavía no.
3. **SSAXLST**: periodo + un **código de dos caracteres** libre › Ir. Si el código ya existe, no lo use. Ponga el **cupo máximo total** de la lista (no el de un programa) y agregue primero el NRC de referencia › Guardar.
4. **SSASECT** de cada NRC secundario › campo **Lista cruzada** = el mismo código › Guardar.
5. En ese NRC secundario › **Instructor y horas de reunión › Menú relacionado › «Consulta de definición de lista cruzada (SSAXMTI)»** › Ir › clic en la fila del NRC de referencia › **Seleccionar**: se copian horario, aula y docente › Guardar. Repita en cada secundario.
6. Verifique en SSAXLST que estén todos los NRC y el cupo, y cada NRC en SSASECT.

Cuidados: si agrega todos los NRC directo en SSAXLST, hay que escribir a mano las reuniones de cada uno (la copia solo funciona por SSASECT). El **cupo total de la lista puede bloquear la matrícula** aunque un NRC aún muestre vacantes. Si SSAXMTI no aparece: entre desde el NRC secundario, revise que esté en la lista y que la referencia ya tenga horario. Ejemplo del manual, **ficticio**: código `BT`, NRC 10121 (referencia, teoría), 10122 y 10123 de tres programas, miércoles 08:00 a 11:20.

### ¿Cómo se configura una liga teoría-práctica con dos prácticas (AP1 y AP2)?
Proceso «Configurar ligas entre teoría y práctica»:
1. **SSASECT** › cada NRC › Información de curso › campo **Liga** (dos caracteres): la teoría con su código (el instructivo usa `TE`; el manual, de ejemplo, `AT`) y las prácticas con el suyo (`PR` o `AP`). Guardar y volver a consultar.
2. **SSADETL** › NRC de teoría › bloque **Correquisitos y ligas de sección** › la liga de la práctica que exige › Guardar.
3. **SSADETL** › cada NRC de práctica › la liga de la teoría › Guardar. Si AP1 y AP2 son **alternativas**, no las obligue entre sí.
4. Pruebe en TEST: solo teoría (debe fallar), teoría + AP1 y teoría + AP2.

La liga no asegura el cobro: créditos y reglas financieras se revisan aparte. Con varias teorías o prácticas paralelas, las ligas compartidas pueden permitir combinaciones no deseadas.

### ¿Qué revisa el manual al crear un NRC en SSASECT?
Proceso «Crear NRC y programar sección» (fuente: «Guía crear NRC», Registros):
- Antes: SCACRSE (curso, tipos de horario, créditos vigentes) y SOATERM (periodo, parte y fechas). **No cambiar la secuencia inicial de NRC** de un periodo en uso.
- Crear: periodo › **Crear NRC** (el campo muestra `ADD` hasta guardar) › materia, curso, sección libre, campus, estatus, tipo de horario, método educativo, modo de calificar, sesión y parte de periodo.
- **Socio de integración**: en las pruebas de pregrado se observó `OPLMS`, pero el manual pide **no tomarlo como valor universal**.
- Cupo en **Información de ingreso › Detalles de ingreso**; docente válido en **SIAINST** para el periodo; con varios docentes, porcentajes y **un solo principal**.
- Crear el NRC **no lo deja listo para matricular**; los cambios posteriores del catálogo **no siempre pasan** a los NRC ya creados.

Lo probado en los centros está en `01-creacion-nrc.md`: los NRC de prueba 10044 y 10045 de Computación se crearon con socio de integración `OPLMS` en TEST (C151).

### ¿Por qué el manual pide NRC separados cuando la nota mínima es 14 y 11?
Según el manual, en pregrado **FACSA** aprueba con **14** y las demás facultades con **11**. No se mezclan en un solo NRC aunque compartan docente u horario: un NRC por criterio, revisando la nota mínima y el modo de calificar en **SCACRSE/SCRGMOD** y los componentes en **SHAGCOM** en cada NRC por separado. **Para los centros no aplica tal cual**: Computación aprueba con 11 (ADR-009) y las fórmulas de cada centro están en `ref-preguntas-frecuentes-formulas-de-calificacion.md`.

### ¿Qué advierte el manual sobre SHAGCOM?
Proceso «SHAGCOM · Configurar componentes de evaluación del NRC» (base: *Faculty Grade Entry Handbook 9.5* de Ellucian):
- Revise primero los componentes existentes; **no duplique** ni borre uno que ya tenga notas sin autorización.
- Los pesos deben sumar el 100 % (o la base aprobada); revise la relación entre **Marked Out Of** y **Weight**.
- **Debe aprobar** (Must Pass) e **Incluido en** (parcial/final) se marcan **solo** si el esquema lo exige. Must Pass **no equivale** a la nota mínima del curso (11 o 14): esa viene de otras reglas.
- Subcomponentes, solo si el esquema los tiene.
- Guarde, salga y **vuelva a consultar**; pruebe el cálculo en TEST, nunca con notas reales.
- Si no guarda: escala, campos obligatorios, pesos y notas previas. No toque otro NRC para sortear un permiso.

Lo hecho en los centros: C91 a C98 (TEST) y C254 (bases y subcomponentes en PROD 202721).

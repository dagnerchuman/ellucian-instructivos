# Preguntas frecuentes de pregrado (Manual Maestro v7): admisión, cambios del alumno, matrícula y cierre

Preguntas frecuentes de **pregrado** para el asistente IA, segunda parte del **Manual Maestro v7.1** de Registros Académicos (Ing. Elías Josué Dávila Bustamante, 25/11/2026), leído el 03/12/2026 (C255). **No son datos de los centros:** sirven para responder preguntas generales de Banner; si la pregunta es de un centro, manda lo confirmado en el registro. Cita: «Manual Maestro v7, proceso <nombre>». Cada pregunta es un fragmento de la base del asistente (C197). La programación del NRC, las listas cruzadas y SHAGCOM están en `ref-preguntas-pregrado-programacion-nrc.md`.

### ¿En qué orden va el cierre académico del periodo?
Proceso «Ejecutar cierre académico», todo en **GJAPCTL** con impresora `DATABASE` y revisando el `.lis` de cada uno en **GJIREVO**:
1. **SHRROLL**: pasa las notas a historia (01 periodo). Antes, actas completas.
2. **SHRRPTS**: marca los repetidos. 01 periodo, 02 nivel, 03 **R** (solo reporte) o **U** (actualiza), 04 incluir transferencias, 05 a 08 población, 09 solo repetidos Y/N, 10 restablecer indicador Y/N. Corra **R** y revise antes de **U**.
3. **SHRCGPA**: PGA. 01 periodo, 02 alumnos **A** todos, **R** historias trasladadas, **C** archivo colector; 03 a 05 población. Se ve en SHATERM.
4. **SHRASTD**: estado académico. 01 periodo, 02 actualizar estado, 03 cuadro de honor, 04 **A** auditar o **U** actualizar. Las reglas deben existir antes.
5. **SHRPREV**: solo si se usan estados secundarios o combinados (02 y 03 Y/N, 04 A/U; primero A).

Errores típicos: cerrar con notas pendientes, saltar los repetidos y calcular el PGA sobre notas incompletas. Para los centros, el paso a historia de un NRC ya se probó (C121, C252); repetidos y PGA de los centros siguen en duda (U54).

### ¿Cómo corrijo una nota ya pasada a historia?
Según dónde esté la nota (proceso «Corregir calificaciones e historia»):
- Aún en el NRC: **SFASLST** (o el libro del docente).
- Ya en historia: **SHATCKN**, con **motivo de cambio** de **STVGCHG**; crea una secuencia nueva y **no borra** la anterior. Se comprueba en **SHACRSE**. El acta o resolución va fuera de Banner.
- Luego se recalculan PGA y CAPP si corresponde.

### ¿SAAMAPP y SARBDSN hacen lo mismo?
No (procesos «SAAMAPP» y «SARBDSN»):
- **SAAMAPP**, *Captura masiva de admisión*: pestañas **Buscar** (periodo, tipo de admisión, estatus, nivel, programa), **Actualizar** (estatus o decisión autorizados) y **Resultados**. Cambia campos de muchas solicitudes a la vez.
- **SARBDSN**: aplica las **reglas de decisión** de **SAADCSN** a una población, en GJAPCTL (01 periodo obligatorio; 11 aplicar actualización Y/N; los demás son filtros).
- En ambos casos, guardar la decisión no prueba que exista el alumno: se valida en **SGASTDN**. **SAAQUIK** es captura rápida, no el ingreso formal por decisión (SAAADMS › SAADCRV).

### ¿Cómo cambio estado, tipo o programa de un alumno?
Procesos «Actualizar estado», «Cambio de programa» y «Actualización masiva»:
- **Sin** inscripción en el periodo: **SGASTDN**. **Con** inscripción: **SFAREGS**. Códigos en STVSTST (estado) y STVSTYP (tipo).
- En Currículos, **Reemplazar** cambia el programa e **Insertar** agrega un currículo a la par; no son lo mismo. No cambie el programa con NRC inscritos del plan anterior sin resolverlos.
- Estado del alumno (SGASTDN) ≠ estado académico calculado (SHRASTD).
- **SGAMSTU**: cambio masivo en tres momentos (Buscar, Actualizar, Resultados); no todo campo de búsqueda es editable.
- **Reingreso**: nueva vigencia en SGASTDN sin tocar la historia; si vuelve a otro programa, puede requerir decisión de admisión.

### ¿Qué tipos de retiro hay y en qué página?
Proceso «Retirar cursos»: **parcial** en SFAREGS (estatus de retiro en los NRC indicados), **total** en SFAREGS (mínimo de horas en 0 y «Eliminar todos los NRC», según la guía) y **masivo** con **SFAMREG**. Borrar el NRC **no es** lo mismo que darle estatus de retiro. Las fechas de cada estatus están en SFARSTS y el cambio de créditos puede afectar el cobro.

### ¿Qué son los sobrepasos y cuándo se usan?
Permisos para pasar un error **Fatal** de la inscripción (proceso «Gestionar sobrepasos»): **STVROVR** define el código, **SFAROVR** lo habilita por periodo y **SFASRPO** lo asigna por alumno y NRC o curso. Se reintenta en SFAREGS. El manual insiste: **no es la primera solución**; primero se busca la causa (SOATERM, SFARSTS, SFAMHRS, prerrequisitos).

### ¿Qué controla la matrícula de un periodo?
Varias páginas, no un solo check (proceso «Revisar controles de matrícula»): **SOATERM** (controles y severidad Fatal, Alerta o No verificar), **SFAESTS** y **SFARSTS** (fechas por estatus, como RW, DW o WL), **SFAMHRS** (mínimo y máximo de horas). La **planificación** del Autoservicio (habilitada en SOATERM) no reserva cupo ni inscribe.

### ¿Retención por persona o por plan?
Proceso «Configurar y asignar retenciones»: **STVHLDD** define el tipo y qué servicios bloquea; **SOAHOLD** la pone a la **persona**; **SGASTDN** permite ponerla a un **plan** concreto. Las de Finanzas usan TTVRHLD, TGAHOLD y TGPHOLD. No se liberan retenciones de otra área sin su permiso.

### ¿CAPP individual o masivo: ONLINE o BATCH?
- **Individual** (proceso «CAPP individual»): **SMARQCM** › ID › periodo › **Copiar desde registro de alumno** (el currículo) › Herramientas › **Enviar para procesamiento**; con el número de solicitud, el detalle en **SMICRLT**. Código predefinido de SMADFLT: **ONLINE**. Una solicitud ya procesada no se edita.
- **Masivo**: **SMRBCMP** en GJAPCTL con 02 modo **P** (población) y 19 = **BATCH**.
- Abrir SMARQCM sin procesar **no** es CAPP ejecutado.

### ¿Qué parámetros de SFPPROJ mostró el manual?
Capturas de TEST de pregrado: 01 periodo, 11 currículo **A** (todos) o **P** (principal), 12 incluir solo cursos ofrecidos **N**, 13 prerrequisitos **Y**, 14 correquisitos **Y**, 15 campus `SCH` (verifica requisitos, no filtra). Va **después** del CAPP y se valida en **SFAPROJ**. Lo de apagar el check de SOACTRL es nota del consultor, no del instructivo (ver U55).

### ¿Cómo se registran las convalidaciones?
Proceso «Registrar convalidaciones»: **SHATRNS** (institución y periodo de origen), **SHATAEQ** (curso, nota y equivalente USS) y **SHATATR/SHATATC** (tablas de articulación); institución en STVSBGI y SOABGTA. Se valida en SHACRSE y con CAPP (SMICRLT). Registrar la convalidación no es lo mismo que una **equivalencia** de malla (SCADETL o SMAAREA).

### ¿Otros procesos del manual?
- **SOAFOLK**: tutor o representante legal (opcional; no es el contacto de emergencia).
- **SHADEGR**: registro del grado, solo después de validar CAPP y requisitos no académicos.
- **GJIREVO**: si el `.lis` no aparece, el proceso puede seguir corriendo; un número de job **no** prueba que el resultado esté bien.

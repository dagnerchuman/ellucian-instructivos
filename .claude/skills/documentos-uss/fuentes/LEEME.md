# Generadores originales de los entregables (septiembre de 2026)

Estos son los scripts con los que se hicieron los PDF, PPTX y Excel de `references/entregables.md`. Se guardan como **memoria del contenido**: cada uno tiene en listas de Python los datos, textos, citas y tablas de su entregable.

**Aviso:** se escribieron en una carpeta temporal de la sesión (`scratchpad/uss/...`).
- Algunos importan `ussdeck` y `pptlib`: usa las versiones portables de `../scripts/pptx/`.
- Otros importan `common`: usa la versión nueva de `../scripts/pdf/`, que tiene `explicar()` y el glosario. El `capp/common.py` de aquí es la versión antigua.
- Otros leen la plantilla `programacion.pptx`, que no está en el repositorio (se la pide al usuario).
- Para regenerar, ajusta las rutas y los `sys.path`.

| Archivo | Entregable |
|---|---|
| `build0.py` | 0. FLUJO GENERAL (PPTX) |
| `build21.py` | 2.1 PROGRAMACIÓN DE ASIGNATURAS: correquisitos, prerrequisitos y restricciones |
| `build3.py` | 3. DOCENTES |
| `build4.py` | 4. ADMISIÓN |
| `resumen/build_resumen.py` | RESUMEN DE PROCESOS BANNER (TEMAS 1 A 4), en PDF |
| `antes/build_antes.py` | PERIODO ACADÉMICO: ANTES Y DESPUÉS (supuesto S01 por corregir) |
| `valid/build_valid.py`, `valid/new_sections.py` | VALIDACIÓN DE LA MIGRACIÓN (PDF) |
| `valid/build_xlsx.py` | PLANILLA DE REVISIÓN: MIGRACIÓN R2 (Excel) |
| `capp/build_capp.py` | CAPP EXPLICADO |
| `capp/build_ejec.py` | MIGRACIÓN R2: LO QUE ENTIENDO |
| `capp/build_notas.py` | NOTAS DE LA REUNIÓN: RESPUESTAS |
| `capp/build_ing_inf.py` | Versión anterior de INGLÉS, INFORMÁTICA Y EMPRENDIMIENTO. La vigente es `../scripts/pdf/ejemplo_centros.py` |
| `diag/build_diagrama.py` | DIAGRAMA DE INICIO A FIN (PDF A3) |
| `build_ppts.py` | PPTX de validación, CAPP, lo que entiendo y diagrama |
| `build_pruebas.py` | PRUEBA DE PUNTA A PUNTA de cada centro, con la plantilla USS 2026 (`emprendimiento`, `computacion`; `--muestra` para una diapositiva de cada tipo) |
| `reunion28/build_reunion28.py` | RESUMEN DE LA REUNIÓN 28-09 |
| `build_guia_ia.py` | GUÍA DE ACTIVACIÓN DEL ASISTENTE IA (dos páginas A4, C259). Usa la captura de Ajustes sin credenciales de `docs/fuentes/guia-asistente/ajustes.png`. Salida en `docs/capacitacion/`. |
| `afiche/build_afiche_fase.py` | AFICHE de una FASE de la prueba de punta a punta (A4, los tres centros juntos): pasos con captura chica, cada campo con su valor («Periodo: 202721», los 10 parámetros de SHRROLL) en `CAMPOS` y el número de su cuadro, el dato de cada centro y «Ojo» con C##. Capturas y campos de la prueba en TEST; el dato de cada centro, de producción 202721 (`datos.json › produccion_202721`, NRC base 1002, 1033 y 1004; C258). Fases `0` a `5` (la 0 no tiene prueba: usa las diapositivas de los instructivos 1.1.1, 1.1.2 y 1.1.4). Los pasos de cada fase y sus «Ojo» se editan en `AFICHE`. Salida en `docs/afiches/` |
| `afiche/build_afiche.py` | TÉRMINOS DE BANNER - AFICHE PARA ESTUDIAR (una hoja A4, 35 términos en el orden del flujo). Sin banda morada (26/10). Corre tal cual: `python3 build_afiche.py [--general] "<salida>.pdf"`; los PDF están en `docs/afiches/` |
| `casos/casos_data.py`, `casos/build_pdf.py`, `casos/build_pptx.py` | CASUÍSTICAS PARA LAS PRUEBAS INTEGRALES (PDF + PPTX con los mismos datos) |
| `flujo-nrc/build_flujo_nrc.py` | FLUJO DEL NRC - PERIODO, CURSO, DOCENTE, FÓRMULA Y ALUMNO (PDF de 9 págs., 28/10; actualizado con C146 y C147). Usa `scripts/pdf/common.py` y el CSS de `ejemplo_centros.py`; cada paso lleva el recorte de su diapositiva (`visor_instructivos/diapositivas/…/recortes/`). Corre tal cual; salida en `docs/capacitacion/` |
| `ruta/build_ruta.py` | RUTA DE APRENDIZAJE - INSCRIPCIÓN, NRC Y PROGRAMAS (PPTX de 18 diap. y su PDF). Usa como plantilla `docs/presentaciones/2. PROGRAMACIÓN DE ASIGNATURAS.pptx` (la «Ppt USS 2026»); corre tal cual. Salida en `docs/presentaciones/` |
| `preguntas/build_preguntas.py`, `preguntas/leer_respuestas.py` | PREGUNTAS PARA ELLUCIAN (Word con recuadro de respuesta por pregunta). Toma los textos del registro por código. Corre tal cual: `python3 build_preguntas.py "<salida>.docx"`; el lector devuelve las respuestas escritas en Word. Salida en `docs/dudas/` |

# Documentos

Entregables y documentos del proyecto, ordenados por tipo. Los generadores de los PDF, Word y PPTX están en `.claude/skills/documentos-uss/fuentes/`.

| Carpeta | Qué hay |
|---|---|
| [`dudas/`](dudas/README.md) | **Preguntas para Ellucian y la USS** en Word, con un recuadro de respuesta por pregunta. Se responden en Word y se devuelven para alimentar el registro |
| `afiches/` | Afiches para estudiar los términos de Banner (Centros Empresariales y general) y los afiches por fase de la prueba de punta a punta, con los tres centros (fases 0 a 5; `build_afiche_fase.py`). PDF, una hoja A4 |
| `capacitacion/` | Dossier de capacitación de las capacidades 1, 5 y 7, la actividad práctica de periodos académicos y «Flujo del NRC» en PDF (periodo, curso o NRC, docente, fórmula, alumno y cambio de sección, con la lámina de cada paso; reunión del 29/10) y «Prerrequisito y correquisito: lo resuelto» en PDF (acreditaciones en la matrícula de pregrado, 30/10). [`guia-git/`](capacitacion/guia-git/README.md): **guía de Git y GitHub** en 12 archivos (clonar, ramas y checkout, commit, push, pull, merge a `main`, pull request, conflictos, deshacer y el flujo del proyecto, 30/10) |
| `arquitectura/` | Arquitectura operativa y scripts avanzados de los centros (22/10) y la skill de Computación exportada a PDF. La versión vigente de la skill es `.claude/skills/centro-computacion/SKILL.md` |
| `presentaciones/` | Presentaciones PPTX: «PRUEBA DE PUNTA A PUNTA» de Emprendimiento (10047) y Computación (10045), hechas con `build_pruebas.py` sobre la plantilla `ppts-ellucian/Ppt. USS 2026.pptx`, y su arquitectura en `ARQUITECTURA-PPT-PRUEBAS-DE-PUNTA-A-PUNTA.md`; «2. Programación de asignaturas» (plantilla anterior de los generadores) y «Ruta de aprendizaje: inscripción, NRC y programas» en PPTX y PDF (repaso para el jefe del Centro de Informática, 27/10) |
| `fuentes/guia-operativa-excel/` | Hojas de la guía operativa descargadas en CSV (crear el NRC, persona, admisión, matrícula, notas). Son la fuente de las guías de `arquitectura-centros-empresariales/references/` |
| `fuentes/banner-test/` | Exportaciones de páginas de Banner TEST que manda el usuario (por ejemplo, SMAPRLE con los 44 programas de Computación, C150) |
| `fuentes/banner-test/capturas/` | Capturas de TEST que manda el usuario, con los datos de alumnos difuminados y un índice por página y entrada del registro (C199 a C212) |
| `propuesta-usuarios-finales/` | Borrador interno de la propuesta de usuarios finales para Pedro Pérez Martinto. **Todavía no se envía**: ver el aviso al inicio del archivo |

**Publicación:** el sitio (https://centros-empresariales-ellucian.vercel.app) se publica desde la rama `main`. Si estos documentos llegan a `main`, quedan visibles en el sitio; la propuesta de usuarios finales no debe ir sin confirmarlo con el usuario ([ADR-016](../conocimiento/decisiones/ADR-016-confidencialidad-y-publicacion.md)).

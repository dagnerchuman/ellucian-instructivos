# Herramientas

| Herramienta | Para qué | Uso |
|---|---|---|
| `diagramas/` | Genera los diagramas paso a paso, la galería y la base local del Asistente IA (HTML, PNG, SVG y conocimiento recuperable) | `bash herramientas/diagramas/instalar_archify.sh` y luego `python3 herramientas/diagramas/generar.py` |
| `validar_conocimiento.py` | Revisa la base de conocimiento: enlaces, ADR, manifest, `datos.json`, espejo de skills y datos sensibles | `python3 herramientas/validar_conocimiento.py` (`--estricto` cuenta los avisos como error) |
| `verificar_pdf_centros.swift` | Comprueba que los ocho afiches y la guía enlazados desde Centros abran en A4, tengan las páginas previstas y que la guía enlace a Centros y Groq | En macOS, desde la raíz del repositorio, `swift herramientas/verificar_pdf_centros.swift` |
| `sincronizar_skills.py` | Mantiene iguales `.claude/skills` (Claude Code) y `.agents/skills` (Antigravity) | `--check` revisa · `--desde claude` o `--desde agents` copia en espejo |
| `diapositivas.py` | Convierte los instructivos PPTX del visor en imágenes WebP (`visor_instructivos/diapositivas/`, ADR-022) | `python3 herramientas/diapositivas.py` |
| `videos/pilotos/` | Piloto de video «Creación del NRC» hecho con HyperFrames (skills en `.agents/skills`) | Se abre con las skills de HyperFrames; su estado guarda rutas absolutas, por eso no se mueve |

**Solo código.** Los datos de entrada (por ejemplo, los CSV de la guía operativa) van en `docs/fuentes/` (ADR-023).

## diagramas/
| Archivo | Qué hace |
|---|---|
| `generar.py` | Orquesta todo: escribe la especificación, la valida y compila con `archify finalize`, exporta las imágenes y arma los índices |
| `generar_conocimiento_asistente.py` | Genera el índice local del asistente desde el registro, datos de los centros, referencias operativas y ADR aceptados; no usa red ni contiene claves |
| `plantillas.py` | Los diagramas de cada centro (6 flujos base, ligas si las hay y un diagrama por cada script que aplica) y el comparativo. Reglas: un solo flujo, un código por paso y el glosario `TERMINOS` |
| `centro.py` | Lee `datos.json` y arma los textos cortos. Un `null` se muestra como «por confirmar» |
| `indices.py` | `centros/README.md`, `centros/index.html` y la ficha `README.md` de cada centro |
| `exportar.mjs` | Usa el menú «Exportar» del HTML (Playwright y Chromium) para sacar el PNG claro, el PNG oscuro y el SVG |
| `instalar_archify.sh` | Descarga Archify en una versión fija a `diagramas/.archify/`, que no se sube al repositorio |

**Requisitos:**
- Python 3;
- Node 18 o más;
- Playwright con Chromium. Para la prueba en navegador de Archify, define `ARCHIFY_CHROME` con la ruta de Chrome si no la encuentra solo.

**Archify:** © tt-a1i y Cocoon AI, licencia MIT, <https://github.com/tt-a1i/archify>. Se usa sin cambios.

El detalle (reglas de diseño, cómo agregar un diagrama, qué hacer si falla) está en la skill `workflow-diagramas-archify`.

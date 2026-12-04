# Presentaciones PPTX

Parte de la skill `documentos-uss` (el mapa está en su `SKILL.md`).

## Plantilla USS 2026 (la vigente desde el 04/12/2026, C257)
- **Plantilla:** `docs/presentaciones/ppts-ellucian/Ppt. USS 2026.pptx` (o `USS_PPT_2026`). Sus 9 diapositivas son imágenes de fondo: 1 morado, 2 a 5 foto del campus, 6 título con rayas, 7 contenido con líneas moradas, 8 con líneas verdes, 9 cierre verde.
- **`scripts/pptx/uss2026.py`:** `Deck().nueva('titulo' | 'contenido' | 'contenido2' | 'cierre' | n)` copia el fondo y se dibuja encima con formas nativas (`texto`, `caja`, `circulo`, `flecha`, `imagen`, `etiqueta`, `titulo_contenido`, `pie`); `guardar()` quita las 9 originales y pone el autor.
- **Geometría:** área útil x 0,45–11,6 in (las líneas empiezan en 11,83); el título va a la derecha del logo USS, desde x 1,9.
- **Pruebas de punta a punta:** `fuentes/build_pruebas.py <centro> [--muestra]` arma el PPT desde `centros/<centro>/datos.json › demostraciones[0].ejemplo_prueba_2` (pasos, tablas y capturas anotadas). Por centro solo se escribe en `CENTROS`: en qué fase va cada paso, la ficha y, si hace falta, el texto de una fase (`logros`). Hoy: `emprendimiento` (10047, 30 diapositivas) y `computacion` (10045, 27). Arquitectura: `docs/presentaciones/ARQUITECTURA-PPT-PRUEBAS-DE-PUNTA-A-PUNTA.md`.
- **Revisión visual sin LibreOffice:** una copia del deck por diapositiva y `qlmanage -t -s 1400` (Quick Look cambia Calibri por una letra con serifa).

## Presentaciones PPTX (plantilla anterior)
En `scripts/pptx/`:
- **`ussdeck.py`:** arma la estructura desde la plantilla.
  - `build_structure`, `build_cover`, `build_div`, `set_flow_boxes`, `finalize`, `to_pdf`.
  - Diapositivas base: portada = slide1, flujo = slide5, texto = slide3, divisor = slide6, configuración = slide7, cierre = slide23.
- **`pptlib.py`:** piezas nativas y editables.
  - Texto enriquecido; tablas nativas `a:tbl` con tamaño de letra automático (`fit_sz`).
  - Tarjetas, chevrones y conectores (polilínea `custGeom` con flecha).
  - Clase `Slide`.

**Requisitos:**
- **La plantilla del usuario no está en el repositorio.** Pídela o usa `USS_PPT_TEMPLATE`.
- Los scripts de la skill `pptx`, que se detectan solos.

**Geometría de la plantilla:**
- Título en y 0,24 M EMU.
- Área útil de y 0,9 M a 5,85 M.
- Logo USS abajo a la izquierda (y 6,15 M) y logo Ellucian abajo a la derecha (x 10,2 M).

**Para que abra sin «reparar»,** `finalize()` ya hace lo siguiente:
- limpia con `clean.py`;
- quita `xml:space`;
- da `creationId` únicos;
- escribe `[Content_Types].xml` primero en el zip;
- no incluye entradas de carpeta;
- reemplaza el pie «Elaborado por: …» por el autor.

**Después de generar:**
- Valida con `validate.py` de la skill pptx.
- Convierte a PDF (`to_pdf`) y revisa los PNG.
- Avisa al usuario de que no se pudo abrir en PowerPoint real.

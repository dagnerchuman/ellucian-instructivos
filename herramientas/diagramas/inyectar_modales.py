"""Inyecta guías operativas interactivas directamente en el modal (Pasaporte semántico) de los diagramas Archify.

Al hacer clic sobre cualquier nodo del flujo en el navegador, el contenedor 
despliega la ficha operativa completa en Vista Dividida (Flujo BPM arriba + Guía abajo al 100% de ancho)
o en modo flotante/lateral, manteniendo siempre visible y responsivo el diagrama BPM.
"""
# ======================= BLOQUE 1: imports y constantes (reemplaza las 5 primeras líneas de import) =======================
import html
import json
import os
import re
from pathlib import Path
import sys
from urllib.parse import quote
from guias_operativas import obtener_guia, GUIAS_BASE, GUIAS_SCRIPTS
from diapositivas_pasos import INSTRUCTIVOS, SIN_LAMINA, para as diapositivas_del_paso
from plantillas import (TITULOS, CAPACIDADES, DEMOSTRACIONES, RECORRIDOS_COMUNES, PRUEBAS, guia_casuistica_de,
                        guia_demostracion, guia_recorrido, guia_recorrido_comun, slug_prueba)
from centro import Centro

# "plantillas": la guía de las casuísticas sale de plantillas.py (CASOS + EXTRA_CASOS) y pisa a GUIAS_SCRIPTS.
# "curada": manda GUIAS_SCRIPTS y solo se generan los nodos que le falten.
PRIORIDAD_CASUISTICAS = "plantillas"
SIN_GUIA_ESPERADO = ("tres-centros", "recorrido-completo")
ADVERTENCIAS = []

CENTROS_NAV = [
    ("idiomas", "Centro de Idiomas", "#8b5cf6"),
    ("computacion", "Centro de Computación", "#10b981"),
    ("emprendimiento", "Centro de Emprendimiento", "#f59e0b"),
    ("comun", "Los tres centros (común)", "#7030A0"),
]
RE_SCRIPT = re.compile(r"script-(\d{2}(?:-[a-z])?)-", re.I)
RE_PREFIJO = re.compile(r"^[a-z]+-\d{2}-")


# ==============================================================================
# ASSETS EXTERNOS (Separación estricta de arquitectura: CSS y JS independientes)
# ==============================================================================
ASSETS_DIR = Path(__file__).resolve().parent / "assets"

def _cargar_asset(nombre: str) -> str:
    ruta = ASSETS_DIR / nombre
    if not ruta.exists():
        raise FileNotFoundError(f"Asset no encontrado: {ruta}")
    return ruta.read_text(encoding="utf-8")


def _icono(nombre: str, tam: int) -> str:
    """Glifo lucide escrito por icons.mjs de design-taste-frontend (assets/icons); no se dibuja a mano."""
    svg = _cargar_asset(f"icons/ui-{nombre}.svg").strip()
    return svg.replace(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24"',
        f'<svg xmlns="http://www.w3.org/2000/svg" class="ic" data-icon="ui:{nombre}" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="{tam}" height="{tam}"', 1)

CSS_MODAL = _cargar_asset("modal_guia.css")
_JS_LOGIC = _cargar_asset("modal_guia.js")
HTML_AI = _cargar_asset("asistente_ia_snippet.html")
CSS_ZOOM = _cargar_asset("zoom_imagen.css")
_JS_ZOOM = _cargar_asset("zoom_imagen.js")
# El asistente (asistente_ia.css y asistente_ia.js) se carga como archivo, igual que su base: si cambia, ninguna
# página cambia y no hay que regenerar nada (C234). Lo que va dentro de la página es lo propio de cada diagrama.
ASSETS_EXTERNOS = ("asistente_ia.css", "asistente_ia.js", "asistente_conocimiento.js", "asistente_diapositivas.js")

JS_SCRIPT_TEMPLATE = f"""<style>
/* ASISTENTE CCEE: bloque generado */
__CSS__
</style>
<link rel="stylesheet" href="__HOJA_ASISTENTE__">
<style>
{CSS_ZOOM}
</style>
{HTML_AI}
<script src="__KNOWLEDGE_SCRIPT__"></script>
<script src="__DIAPOS_SCRIPT__"></script>
<script>
{_JS_ZOOM}
{_JS_LOGIC}
</script>
<script src="__CODIGO_ASISTENTE__"></script>"""

# ======================= BLOQUE 2: resolución de la guía (reemplaza obtener_guia_para_slug) =======================
def detectar_script(slug):
    """'computacion-09-script-18-b-tiene-deuda' → '18-B' (antes fallaba: buscaba 'script-18-B' en minúsculas)."""
    m = RE_SCRIPT.search(slug)
    return m.group(1).upper() if m else None


def ids_nodos_en_html(contenido):
    """Ids de los nodos del SVG, en orden. Llamar DESPUÉS de quitar la inyección previa: el JS también
    contiene la cadena data-node-id=" y contaminaría la lista."""
    ids = []
    for m in re.finditer(r'<g\b[^>]*\bdata-node-id="([^"]+)"', contenido):
        if m.group(1) not in ids:
            ids.append(m.group(1))
    return ids


def _guia_curada(slug, id_centro, sid):
    try:
        g = obtener_guia(slug, id_centro)
    except Exception:
        g = None
    if g:
        return g
    if sid:
        for k, v in GUIAS_SCRIPTS.items():
            if str(k).upper() == sid:
                return v
        return None
    limpio = RE_PREFIJO.sub("", slug)  # quita "<centro>-NN-"
    if limpio in GUIAS_BASE:
        return GUIAS_BASE[limpio]
    if slug in GUIAS_BASE:
        return GUIAS_BASE[slug]
    for k, v in GUIAS_BASE.items():
        if k in limpio:
            return v
    return None


def _normalizar(info):
    """Garantiza campo, tipo y detalle en cada fila (la tabla siempre pinta 6 columnas).
    No toca 'ejemplo': si falta, el JS lo deduce de 'valor'."""
    out = dict(info)
    filas = []
    for it in out.get("instrucciones") or []:
        f = dict(it)
        for k, defecto in (("campo", "—"), ("tipo", "Acción"), ("detalle", "—")):
            if not f.get(k):
                f[k] = defecto
        f.setdefault("valor", "")
        filas.append(f)
    out["instrucciones"] = filas
    return out


def _validar_y_ordenar(guia, ids_nodos, slug, orden_propio=False):
    """Deja solo nodos que existen en el SVG y los ordena como el recorrido (c0, c1… cr). Así el botón
    «Siguiente» nunca apunta a un paso sin nodo y el stepper no se queda trabado.
    Con `orden_propio`, conserva el orden de la guía: en las demostraciones es el de `datos.json › pasos`,
    y un id sin número (`dm`, SMAAREA) no se va al final (C177)."""
    if not ids_nodos:
        return {k: _normalizar(v) for k, v in guia.items()}
    fuera = [k for k in guia if k not in ids_nodos]
    if fuera:
        ADVERTENCIAS.append(f"{slug}: nodos de la guía que no existen en el diagrama (se descartan): {fuera}")
    validas = [k for k in guia if k in ids_nodos]
    if guia and not validas:
        ADVERTENCIAS.append(f"{slug}: ningún nodo de la guía coincide con el diagrama; ids del diagrama: {ids_nodos}")
    elif validas:
        faltan = [n for n in ids_nodos if n not in guia]
        if faltan:
            ADVERTENCIAS.append(f"{slug}: nodos del diagrama sin guía: {faltan}")
    elif not any(s in slug for s in SIN_GUIA_ESPERADO):
        ADVERTENCIAS.append(f"{slug}: sin guía operativa; se verá el pasaporte nativo de Archify")

    def orden(k):
        m = re.search(r"(\d+)$", k)
        return (int(m.group(1)) if m else 10 ** 6, ids_nodos.index(k))

    if orden_propio:
        return {k: _normalizar(guia[k]) for k in validas}
    return {k: _normalizar(guia[k]) for k in sorted(validas, key=orden)}


def obtener_guia_para_slug(slug, id_centro="", ids_nodos=None):
    """Guía {id_de_nodo: ficha} del flujo, validada contra los nodos reales del SVG."""
    sid = detectar_script(slug)
    if RE_PREFIJO.sub("", slug) in RECORRIDOS_COMUNES:  # recorridos comunes de la Capacidad 1 (C238)
        return _validar_y_ordenar(guia_recorrido_comun(RE_PREFIJO.sub("", slug)), ids_nodos, slug, orden_propio=True)
    if RE_PREFIJO.sub("", slug) == "recorrido-completo" and id_centro in ("idiomas", "computacion", "emprendimiento"):
        return _validar_y_ordenar(guia_recorrido(Centro(id_centro)), ids_nodos, slug)
    if RE_PREFIJO.sub("", slug).startswith("demostracion-"):
        return _validar_y_ordenar(guia_demostracion(Centro(id_centro), RE_PREFIJO.sub("", slug)), ids_nodos, slug,
                                  orden_propio=True)
    guia = dict(_guia_curada(slug, id_centro, sid) or {})
    if sid:  # casuísticas: se completan (o se imponen) desde plantillas.py
        generada = guia_casuistica_de(id_centro, sid)
        for nid, info in generada.items():
            curada = guia.get(nid)
            if PRIORIDAD_CASUISTICAS == "plantillas" or not (curada and curada.get("instrucciones")):
                guia[nid] = info
    return _validar_y_ordenar(guia, ids_nodos, slug)


# ======================= BLOQUE 3: navegación (reemplaza construir_navegacion_flujos) =======================
def _listar_flujos(carpeta_diagramas):
    flujos = []
    if not carpeta_diagramas.is_dir():
        return flujos
    for s in sorted(p for p in carpeta_diagramas.glob("[0-9][0-9]-*") if p.is_dir()):
        htmls = sorted(s.glob("*.html"))
        if htmls:
            flujos.append((s, htmls[0]))
    return flujos


def _destino_en_centro(c_id, carpeta_actual, carpeta_centros):
    """Mismo flujo (por slug, no por número) en otro centro; si no existe, su primer flujo; si no, el índice.
    Antes se comparaba la carpeta completa «NN-slug» y, al cambiar la numeración (p. ej. por Ligas),
    caía siempre en el primer flujo: de ahí los saltos raros."""
    flujos = _listar_flujos(carpeta_centros / c_id / "diagramas")
    slug_actual = carpeta_actual.name[3:]
    for s, h in flujos:
        if s.name[3:] == slug_actual:
            return f"../../../{c_id}/diagramas/{s.name}/{h.name}"
    if flujos:
        s, h = flujos[0]
        return f"../../../{c_id}/diagramas/{s.name}/{h.name}"
    return f"../../../index.html#sec-{c_id}"


def _html_nav_bottom(flujo_ant, flujo_sig, url_centros):
    return ""


def construir_navegacion_flujos(ruta_html):
    """Barra superior, tarjetas inferiores y datos de anterior/siguiente.
    Ruta esperada: centros/<centro>/diagramas/NN-slug/<archivo>.html"""
    carpeta_diagrama = ruta_html.parent
    carpeta_centros = ruta_html.parents[3]
    nombre = ruta_html.parents[2].name
    nombres = {c[0]: c for c in CENTROS_NAV}
    id_centro = nombre if nombre in nombres else "comun"
    _, nombre_centro, color_centro = nombres[id_centro]
    url_centros = f"../../../index.html#sec-{id_centro}"

    opciones_centros = []
    for c_id, c_nom, _ in CENTROS_NAV:
        if c_id == id_centro:
            destino = f"../{carpeta_diagrama.name}/{ruta_html.name}"
        else:
            destino = _destino_en_centro(c_id, carpeta_diagrama, carpeta_centros)
        sel = ' selected="selected"' if c_id == id_centro else ""
        opciones_centros.append(f'<option value="{destino}"{sel}>{html.escape(c_nom)}</option>')
    select_centros = "\n            ".join(opciones_centros)

    flujos = []
    for s, h in _listar_flujos(carpeta_diagrama.parent):
        slug_s = s.name[3:]
        flujos.append({
            "num": int(s.name[:2]), "slug": slug_s,
            "titulo": TITULOS.get(slug_s, slug_s.replace("-", " ").capitalize()),
            "cap": CAPACIDADES.get(slug_s, ""),
            "url": f"../{s.name}/{h.name}",
            "is_curr": s.resolve() == carpeta_diagrama.resolve(),
        })
    curr_idx = next((i for i, f in enumerate(flujos) if f["is_curr"]), 0)
    total = len(flujos)
    flujo_ant = flujos[curr_idx - 1] if curr_idx > 0 else None
    flujo_sig = flujos[curr_idx + 1] if curr_idx < total - 1 else None

    opciones_flujos = []
    for f in flujos:
        sel = ' selected="selected"' if f["is_curr"] else ""
        opciones_flujos.append(f'<option value="{f["url"]}"{sel}>{f["num"]:02d}. {html.escape(f["titulo"])}</option>')
    select_flujos = "\n          ".join(opciones_flujos)

    chevron_izq = _icono("chevron-left", 13)
    chevron_der = _icono("chevron-right", 13)
    if flujo_ant:
        t = html.escape(flujo_ant["titulo"])
        btn_prev = (f'<a href="{flujo_ant["url"]}" class="flow-btn-top prev" title="Flujo anterior: {flujo_ant["num"]:02d}. {t}">'
                    f'{chevron_izq}<span class="flow-btn-num">{flujo_ant["num"]:02d}</span><span class="flow-btn-txt">{t}</span></a>')
    else:
        btn_prev = (f'<span class="flow-btn-top prev disabled" title="Primer flujo de este centro">{chevron_izq}'
                    '<span class="flow-btn-txt">Inicio</span></span>')
    if flujo_sig:
        t = html.escape(flujo_sig["titulo"])
        btn_next = (f'<a href="{flujo_sig["url"]}" class="flow-btn-top next primary" title="Siguiente flujo: {flujo_sig["num"]:02d}. {t}">'
                    f'<span class="flow-btn-num">{flujo_sig["num"]:02d}</span><span class="flow-btn-txt">{t}</span>{chevron_der}</a>')
    else:
        btn_next = ('<span class="flow-btn-top next disabled" title="Último flujo de este centro">'
                    f'<span class="flow-btn-txt">Fin</span>{chevron_der}</span>')

    nav_top = f'''<!-- === FLOW NAV TOP === -->
    <nav class="flow-nav-top" aria-label="Navegación entre flujos">
      <div class="flow-nav-left">
        <a href="{url_centros}" class="btn-flow-centros" title="Volver a la galería principal de Centros Empresariales">
          {_icono("arrow-left", 14)}
          <span>Volver a Centros</span>
        </a>
        <span class="flow-nav-sep">/</span>
        <div class="flow-nav-select-wrap flow-nav-select-center-wrap">
          <span class="flow-center-dot" style="position:absolute; left:0.65rem; top:50%; transform:translateY(-50%); z-index:2; pointer-events:none; background:{color_centro};"></span>
          <select class="flow-nav-select flow-nav-select-center" onchange="if(this.value) window.location.href=this.value" title="Cambiar a otro Centro Empresarial">
            {select_centros}
          </select>
          <span class="flow-nav-select-arrow">▾</span>
        </div>
        <span class="flow-nav-sep">/</span>
        <div class="flow-nav-select-wrap">
          <select class="flow-nav-select" onchange="if(this.value) window.location.href=this.value" title="Cambiar a otro flujo del centro">
            {select_flujos}
          </select>
          <span class="flow-nav-select-arrow">▾</span>
        </div>
      </div>
      <div class="flow-nav-right">
        {btn_prev}
        <span class="flow-nav-counter">Flujo <strong>{curr_idx + 1}</strong> de {total}</span>
        {btn_next}
      </div>
    </nav>
    <!-- === /FLOW NAV TOP === -->'''

    return {
        "nav_top": nav_top,
        "nav_bottom": _html_nav_bottom(flujo_ant, flujo_sig, url_centros),
        "flujo_ant": flujo_ant,
        "flujo_sig": flujo_sig,
        "url_centros": url_centros,
    }


# ======================= BLOQUE 4: inyección (reemplaza inyectar_en_html e inyectar_todos) =======================
# Lo que pone esta versión se quita tal como se puso, sin comerse el espacio de alrededor: así reinyectar una página
# da lo mismo, byte a byte, que compilarla de nuevo con Archify (C234). Las demás reglas quedan para páginas con
# inyecciones de versiones anteriores. Cada regla lleva un texto que debe estar en la página para probarla: las de
# formatos viejos recorrían 1,3 MB de HTML por página aunque ese formato ya no estuviera (0,3 s cada página).
_LIMPIEZA = [
    ("<!-- === ANTES DEL NRC === -->",
     r'<!-- === ANTES DEL NRC === -->\n.*?<!-- === /ANTES DEL NRC === -->\n'
     r'(?:<script>window\.__PRUEBA_GUIA = .*?</script>\n)?    (?=<script id="archify-i18n-data")', 1),
    ("<!-- === FLOW NAV TOP === -->",
     r'<!-- === FLOW NAV TOP === -->\n.*?<!-- === /FLOW NAV TOP === -->\n    (?=<div class="header")', 1),
    ("ASISTENTE CCEE INTEGRADO START",
     r'<!-- === ASISTENTE CCEE INTEGRADO START === -->\n.*?<!-- === ASISTENTE CCEE INTEGRADO END === -->\n(?=</body>)', 1),
    ("ASISTENTE CCEE INTEGRADO START",
     r"\s*<!-- === ASISTENTE CCEE INTEGRADO START === -->.*?<!-- === ASISTENTE CCEE INTEGRADO END === -->", 0),
    ("ASISTENTE IA CENTROS EMPRESARIALES USS · BASE LOCAL + GROQ",
     r"\s*<script\b(?![^>]*\bsrc=)[^>]*>(?:(?!</script>).)*?ASISTENTE IA CENTROS EMPRESARIALES USS · BASE LOCAL \+ GROQ"
     r"(?:(?!</script>).)*?</script>", 0),
    ("/* === DISEÑO RESPONSIVO", r"\s*<style>\s*/\* === (?:DISEÑO RESPONSIVO|GUÍA OPERATIVA).*?</script>", 0),
    ("/* === GUÍA OPERATIVA", r"\s*<style>\s*/\* === (?:DISEÑO RESPONSIVO|GUÍA OPERATIVA).*?</script>", 0),
    ("DISEÑO ULTRA-PREMIUM",
     r'\s*<style>(?:(?!</style>).)*?ASISTENTE IA CENTROS EMPRESARIALES USS · DISEÑO ULTRA-PREMIUM(?:(?!</style>).)*?</style>', 0),
    ("asistente_", r'\s*<script src="[^"]*asistente_(?:conocimiento|diapositivas|ia)\.js"></script>', 0),
    ("<!-- === FLOW NAV TOP === -->", r"\s*<!-- === FLOW NAV TOP === -->.*?<!-- === /FLOW NAV TOP === -->", 0),
    ("<!-- === FLOW NAV BOTTOM === -->", r"\s*<!-- === FLOW NAV BOTTOM === -->.*?<!-- === /FLOW NAV BOTTOM === -->", 0),
    ("<!-- === ANTES DEL NRC === -->", r"\s*<!-- === ANTES DEL NRC === -->.*?<!-- === /ANTES DEL NRC === -->", 0),
    ("<!-- === INICIO DEL FLUJO === -->", r"<!-- === INICIO DEL FLUJO === -->.*?<!-- === /INICIO DEL FLUJO === -->\n(?:    )?", 0),
    # Va después de «Antes del NRC», fuera de sus marcas: sin esto, reinyectar la página la duplicaba.
    ("window.__PRUEBA_GUIA = ", r"\s*<script>window\.__PRUEBA_GUIA = .*?</script>", 0),
    ("<!-- === ASISTENTE IA CENTROS EMPRESARIALES USS",
     r"\s*<!-- === ASISTENTE IA CENTROS EMPRESARIALES USS.*?<!-- === /ASISTENTE IA CENTROS EMPRESARIALES USS === -->", 0),
    # Residuos previos en etiquetas de nodos o flechas.
    ('data-step-state="', r'\s+data-step-state="[^"]*"', 0),
    ('data-ultimo-escogido="', r'\s+data-ultimo-escogido="[^"]*"', 0),
    ('data-step-edge="', r'\s+data-step-edge="[^"]*"', 0),
]
_LIMPIEZA = [(marca, re.compile(patron, re.DOTALL), veces) for marca, patron, veces in _LIMPIEZA]


def _limpiar_inyeccion_previa(contenido):
    for marca, patron, veces in _LIMPIEZA:
        if marca in contenido:
            contenido = patron.sub("", contenido, count=veces)
    return contenido


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import diapositivas  # noqa: E402  (herramientas/diapositivas.py)

RAIZ_REPO = Path(__file__).resolve().parents[2]
VISOR = RAIZ_REPO / "visor_instructivos" / "index.html"


def _sin_tildes(texto):
    import unicodedata
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


GENERICAS = {"horario", "formulario", "docente", "ubicacion", "pestana", "consulta", "proceso"}
COMILLAS = r"[\'‘’\"“”«»]([^\'‘’\"“”«»]{3,60})[\'‘’\"“”«»]"


def _claves_fila(fila):
    """Frases de una fila de la guía que pueden aparecer en el texto de la lámina."""
    campo = _sin_tildes(re.sub(r"\s*\(.*?\)", "", fila.get("campo", "")).strip())
    claves = [campo] if len(campo) >= 4 and campo not in GENERICAS else []
    if campo in GENERICAS:
        claves.append(campo + ":")  # «Horario: Se ingresa…»: el genérico cuenta solo si el paso empieza por él (C177)
    claves += [_sin_tildes(c) for c in re.findall(r"«([^»]{4,})»", fila.get("valor", ""))]
    if "guardado" in campo:
        claves.append("guard")  # «Guardar la información», «Guarde la información»
    return claves


def _puntaje(clave, linea):
    """3: la lámina la nombra entre comillas · 2: al inicio del paso · 1: más adelante · 0: no aparece."""
    texto = _sin_tildes(linea["texto"])
    pos = texto.find(clave)
    if pos == -1 or (clave.endswith(":") and pos > 0):
        return 0
    if any(clave == _sin_tildes(c).strip() for c in re.findall(COMILLAS, linea["texto"])):
        return 3
    return 2 if pos < 40 else 1


def _marcas(filas, lineas, sin_marca=()):
    """{índice de fila: número de la lámina} cuando el campo de la guía es el de un paso numerado."""
    marcas = {}
    numeradas = [l for l in lineas if l["num"]]
    for i, fila in enumerate(filas):
        if fila.get("campo") in sin_marca:
            continue
        mejor = (0, None)
        usados = set(marcas.values())
        for clave in _claves_fila(fila):
            for linea in numeradas:
                p = _puntaje(clave, linea)
                if not (p >= 2 or len(clave) >= 14):
                    continue
                # A igual puntaje gana el paso que ninguna otra fila tomó todavía.
                if p > mejor[0] or (p == mejor[0] and mejor[1] in usados and linea["num"] not in usados):
                    mejor = (p, linea["num"])
        if mejor[1]:
            marcas[str(i)] = mejor[1]
    return marcas


def _resolver_diapositivas(guia, carpeta_html, slug):
    """Cambia {"instructivo", "n"} por rutas relativas al HTML (recorte, completa y visor)."""
    slug_limpio = RE_PREFIJO.sub("", slug)
    for paso, info in guia.items():
        lista = info.get("diapositivas") or diapositivas_del_paso(slug_limpio, paso, info)
        if not lista:
            pantalla = (info.get("pantalla") or "").strip()
            if pantalla in SIN_LAMINA:
                info["sin_lamina"] = SIN_LAMINA[pantalla]
            elif pantalla and pantalla not in ("CASO", "RESULTADO"):
                info["sin_lamina"] = (
                    f"La página {pantalla} no sale en los instructivos de Ellucian: no hay lámina para mostrar."
                    if re.fullmatch(r"[A-Z]{6,8}", pantalla) else
                    f"Este paso ocurre fuera de Banner ({pantalla}). Los instructivos de Ellucian no lo cubren.")
            continue
        resueltas = []
        for d in lista:
            inst = INSTRUCTIVOS[d["instructivo"]]
            recorte = diapositivas.recorte(inst["id"], d["n"], d.get("caja"))
            completa = diapositivas.diapositiva(inst["id"], d["n"])
            if not recorte:
                ADVERTENCIAS.append(f"{slug} · {paso}: falta la diapositiva {d['n']} de {inst['id']} (ejecuta herramientas/diapositivas.py)")
                continue
            rel = lambda ruta: os.path.relpath(RAIZ_REPO / ruta, carpeta_html).replace(os.sep, "/")
            resueltas.append({
                "src": rel(recorte), "completa": rel(completa),
                "visor": rel(VISOR.relative_to(RAIZ_REPO)) + f"?p={inst['id']}&d={d['n']}",
                "fuente": inst["titulo"], "n": d["n"], "texto": d.get("texto", ""), "nota": d.get("nota", ""),
                "lineas": [{"num": x["num"], "texto": x["texto"]} for x in diapositivas.texto_diapositiva(inst["id"], d["n"])],
            })
            resueltas[-1]["marcas"] = _marcas(info.get("instrucciones") or [], resueltas[-1]["lineas"], d.get("sin_marca", ()))
        info["diapositivas"] = resueltas
    # Cada paso lleva su lámina, y no la misma que otro paso del diagrama.
    vistas = {}
    for paso, info in guia.items():
        lista = info.get("diapositivas") or []
        if not lista:
            if (info.get("pantalla") or "").strip() not in SIN_LAMINA:  # sin lámina a propósito: no se avisa
                ADVERTENCIAS.append(f"{slug} · {paso}: paso sin lámina (agrégala en diapositivas_pasos.py)")
            continue
        firma = tuple((d["fuente"], d["n"]) for d in lista)
        if firma in vistas:
            ADVERTENCIAS.append(f"{slug} · {paso}: repite las láminas de {vistas[firma]} (SCRIPTS en diapositivas_pasos.py)")
        vistas.setdefault(firma, paso)


def _resolver_capturas(guia, carpeta_html, slug):
    """Capturas de TEST de cada paso (flujo del ejemplo de prueba, C192): ruta relativa al HTML y número."""
    for paso, info in guia.items():
        if "capturas" not in info:
            continue
        resueltas = []
        for x in info["capturas"]:
            ruta = RAIZ_REPO / x["ruta"]
            if not ruta.exists():
                ADVERTENCIAS.append(f"{slug} · {paso}: falta la captura {x['ruta']}")
                continue
            rel = lambda r: quote(os.path.relpath(r, carpeta_html).replace(os.sep, "/"))  # noqa: E731
            resueltas.append({"src": rel(ruta), "texto": x["texto"], "n": len(resueltas) + 1})
            if x.get("original"):  # captura con cuadros: la original sirve para «Ver sin cuadros» (C195)
                resueltas[-1].update(original=rel(RAIZ_REPO / x["original"]), marcas=x["marcas"])
        info["capturas"] = resueltas


def _guia_prueba_embebida(slug, id_centro, carpeta_html):
    """Guía de los pasos del ejemplo de prueba con sus rutas resueltas desde la demostración, para abrirlos en un
    modal sin salir de la página (pestaña «Prueba en TEST», C193). None si la demostración no tiene ejemplo."""
    demo = DEMOSTRACIONES.get(RE_PREFIJO.sub("", slug), {})
    if not demo.get("ejemplo_prueba_2") or not id_centro:
        return None
    guia = {k: _normalizar(v) for k, v in guia_demostracion(Centro(id_centro), slug_prueba(demo)).items()}
    _resolver_diapositivas(guia, carpeta_html, f"{slug} › prueba")
    _resolver_capturas(guia, carpeta_html, f"{slug} › prueba")
    return {"titulo": demo["ejemplo_prueba_2"]["titulo"], "pasos": guia}


def _svg_prueba(demo, carpeta_html, slug):
    """El SVG del flujo de Archify de la prueba (`00-<slug_prueba>`), listo para ir dentro de la demostración (C193).

    Sin los atributos data-* que leen los scripts de Archify y de la guía (data-node-id, data-edge-*, data-animate…),
    para que no se mezcle con el diagrama de la página; cada nodo lleva data-prueba-paso y abre el modal del paso.
    Los id llevan el prefijo «pr-». El flujo de la prueba se genera antes que la demostración (demostraciones_de)."""
    sp = slug_prueba(demo)
    centro = Path(carpeta_html).parents[1].name
    ruta = Path(carpeta_html).parent / f"00-{sp}" / f"{centro}-00-{sp}.html"
    if not ruta.exists():
        ADVERTENCIAS.append(f"{slug}: falta el flujo de la prueba {ruta.name}; genéralo antes que la demostración")
        return ""
    t = ruta.read_text(encoding="utf-8")
    m = re.search(r'<svg viewBox="[^"]*" data-layout-contract', t)
    if not m:
        ADVERTENCIAS.append(f"{slug}: no se encontró el diagrama en {ruta.name}")
        return ""
    svg = t[m.start():t.index("</svg>", m.start()) + 6]
    svg = re.sub(r'\sdata-node-id="([^"]+)"', r' data-prueba-paso="\1"', svg)
    svg = re.sub(r'\sdata-(?!prueba-paso)[a-z-]+="[^"]*"', "", svg)
    svg = re.sub(r'\saria-pressed="[^"]*"', "", svg)
    svg = re.sub(r'\sid="([^"]+)"', r' id="pr-\1"', svg)
    svg = svg.replace("url(#", "url(#pr-").replace('aria-label="Enfocar ', 'aria-label="Ver el paso ')
    svg = re.sub(r'aria-labelledby="([^"]+)"', lambda x: 'aria-labelledby="' + " ".join("pr-" + i for i in x.group(1).split()) + '"', svg)
    return f'    <div class="an-flujo">{svg}</div>\n'


def _html_prueba(demo, carpeta_html, slug):
    """Pestaña «Prueba en TEST»: el flujo de Archify de los pasos hechos en TEST; cada paso abre su ficha (tabla,
    capturas y láminas) en un modal de la misma página (pedido del usuario, C193)."""
    ej = demo.get("ejemplo_prueba_2")
    if not ej or carpeta_html is None:
        return "", ""
    e = html.escape
    panel = (f'    <p class="an-intro">{e(ej["caso"])} Haga clic en un paso para ver su tabla, sus capturas y la lámina.</p>\n'
             + _svg_prueba(demo, carpeta_html, slug))
    return f"3 · Prueba en TEST · NRC {ej['nrc']}", panel


def _html_fundamentos(demo, tabla, desde=1):
    """Por qué de cada fila con `por_que` en los pasos de la demostración, en una tabla para estudiar (C183)."""
    e = html.escape
    out = ""
    k = desde
    for p in demo.get("pasos", []):
        filas = [f for f in p.get("filas", []) if f.get("por_que")]
        if not filas:
            continue
        cuerpo = tabla({"columnas": ["Campo", "Valor en TEST", "Por qué"],
                        "filas": [[f["campo"], f["valor"], f["por_que"]] for f in filas]})
        out += (f'  <details class="an-sub">\n    <summary><span class="an-q-n">{k}</span>¿Por qué cada campo de '
                f'{e(p["codigo"])} queda así? ({e(p["dato"])})</summary>\n{cuerpo}  </details>\n')
        k += 1
    return out


def _html_antes_nrc(slug, carpeta_html=None):
    """Bloque «Antes del NRC» de una demostración: `antes_del_nrc` en datos.json (C141 a C144).

    Sale cerrado (C142) y, abierto, en tres pestañas (C192): el orden de las páginas, las preguntas para estudiar
    (cada una cerrada hasta dar clic; llevan `lista` o `tabla` con columnas, filas, num, resaltar) y la prueba en TEST,
    que enlaza al flujo propio del ejemplo de prueba. Las pestañas son radios con CSS: funcionan sin JavaScript."""
    demo = DEMOSTRACIONES.get(RE_PREFIJO.sub("", slug), {})
    a = demo.get("antes_del_nrc")
    if not a:
        return ""
    e = html.escape
    orden = "".join(
        f'<tr><td class="an-n">{i}</td><td><strong>{e(o["pagina"])}</strong>'
        + (f'<small>{e(o["detalle"])}</small>' if o.get("detalle") else "")
        + f'</td><td>{e(o["que"])}</td><td>{e(o["cuando"])}</td><td class="an-cita">{e(o["cita"])}</td></tr>'
        for i, o in enumerate(a["orden"], 1))

    def tabla(t):
        num = set(t.get("num", []))
        cab = "".join(f"<th>{e(c)}</th>" for c in t["columnas"])
        filas = "".join(
            ('<tr class="an-demo">' if k in t.get("resaltar", []) else "<tr>")
            + "".join((f'<td class="an-num">{e(v)}</td>' if c in num else
                       f"<td><strong>{e(v)}</strong></td>" if c == 0 else f"<td>{e(v)}</td>")
                      for c, v in enumerate(fila))
            + "</tr>"
            for k, fila in enumerate(t["filas"]))
        clase = f' class="{e(t["clase"])}"' if t.get("clase") else ""
        return f'    <div class="an-tabla"><table{clase}><thead><tr>{cab}</tr></thead><tbody>{filas}</tbody></table></div>\n'

    preguntas = ""
    for k, q in enumerate(a.get("preguntas", []), 1):
        cuerpo = f'    <p class="an-intro">{e(q["intro"])}</p>\n' if q.get("intro") else ""
        if q.get("lista"):
            cuerpo += "    <ul>" + "".join(f"<li>{e(x)}</li>" for x in q["lista"]) + "</ul>\n"
        if q.get("tabla"):
            cuerpo += tabla(q["tabla"])
        if q.get("nota"):
            cuerpo += f'    <p class="an-fuente">{e(q["nota"])}</p>\n'
        preguntas += (f'  <details class="an-sub">\n    <summary><span class="an-q-n">{k}</span>{e(q["pregunta"])}</summary>\n'
                      f'{cuerpo}  </details>\n')
    fundamentos = _html_fundamentos(demo, tabla, len(a.get("preguntas", [])) + 1)
    n_preguntas = len(a.get("preguntas", [])) + fundamentos.count('class="an-sub"')
    titulo_prueba, panel_prueba = _html_prueba(demo, carpeta_html, slug)
    pestanas = [("1 · Orden antes del NRC",
                 '    <div class="an-tabla"><table class="an-orden">\n'
                 '      <thead><tr><th>Orden</th><th>Página</th><th>Qué se hace</th><th>¿Cuándo?</th><th>Fuente</th></tr></thead>\n'
                 f'      <tbody>{orden}</tbody>\n    </table></div>\n'),
                (f"2 · Preguntas para estudiar ({n_preguntas})", preguntas + fundamentos)]
    if panel_prueba:
        pestanas.append((titulo_prueba, panel_prueba))
    grupo = "an-" + re.sub(r"[^a-z0-9]+", "-", slug.lower())
    radios = "".join(f'<input type="radio" class="an-radio an-radio-{i}" name="{grupo}" id="{grupo}-{i}"{" checked" if i == 1 else ""}>'
                     for i in range(1, len(pestanas) + 1))
    barra = "".join(f'<label for="{grupo}-{i}">{e(t)}</label>' for i, (t, _) in enumerate(pestanas, 1))
    paneles = "".join(f'  <div class="an-panel an-panel-{i}">\n{c}  </div>\n' for i, (_, c) in enumerate(pestanas, 1))
    return (
        '<!-- === ANTES DEL NRC === -->\n'
        '<details class="antes-nrc">\n'
        f'  <summary><span class="an-paso">Para estudiar</span> {e(a["titulo"])}'
        '<span class="an-abrir">Clic para abrir</span></summary>\n'
        f'  <p class="an-intro">{e(a["intro"])}</p>\n'
        f'  <div class="an-tabs">{radios}\n  <div class="an-tab-bar">{barra}</div>\n'
        f'{paneles}  </div>\n'
        '</details>\n'
        '<!-- === /ANTES DEL NRC === -->\n')


CSS_INICIO = """<style>
.inicio-flujo{margin:.75rem clamp(.5rem,2vw,1.25rem) 1rem;padding:.9rem 1.1rem 1rem;border:1px solid var(--panel-border,#cbd5e1);
border-left:4px solid #0d9488;border-radius:.75rem;background:var(--panel,rgba(255,255,255,.6));color:var(--text,#111827);font-size:.9rem;line-height:1.45}
.inicio-flujo summary{display:flex;align-items:center;gap:.5rem;cursor:pointer;font-size:1.05rem;font-weight:700;list-style:none}
.inicio-flujo summary::-webkit-details-marker{display:none}
.inicio-flujo summary::after{content:"▾";margin-left:auto;color:#0d9488;transition:transform .15s}
.inicio-flujo:not([open]) summary::after{transform:rotate(-90deg)}
.inicio-flujo .if-intro{margin:.5rem 0 .7rem;color:var(--text-muted,#475569)}
.inicio-flujo ol{list-style:none;margin:0;padding:0;display:grid;gap:.4rem}
.inicio-flujo li{display:grid;grid-template-columns:1.6rem 1fr auto;align-items:center;gap:.6rem;padding:.5rem .6rem;border-radius:.55rem;
border:1px solid transparent;transition:background .15s,border-color .15s,opacity .15s}
.inicio-flujo li.if-activa{border-color:#0d9488;background:rgba(13,148,136,.08)}
.inicio-flujo li.if-hecha{opacity:.55}
.inicio-flujo .if-n{width:1.5rem;height:1.5rem;border-radius:999px;background:#0d9488;color:#fff;display:grid;place-items:center;font-size:.75rem;font-weight:700}
.inicio-flujo .if-cita{display:block;color:var(--text-muted,#64748b);font-size:.75rem}
.inicio-flujo .if-botones{display:flex;gap:.35rem}
.inicio-flujo button{font:inherit;font-size:.8rem;font-weight:600;padding:.3rem .8rem;border-radius:.45rem;cursor:pointer;
border:1px solid #0d9488;background:transparent;color:#0f766e;transition:transform .1s,background .15s}
.inicio-flujo button:hover{background:rgba(13,148,136,.1);transform:translateY(-1px)}
.inicio-flujo button:active{transform:translateY(1px)}
.inicio-flujo button.if-no{border-color:#b45309;color:#b45309}
.inicio-flujo button.if-no:hover{background:rgba(180,83,9,.08)}
.inicio-flujo .if-aviso{margin:.6rem 0 0;padding:.5rem .7rem;border-radius:.5rem;background:rgba(13,148,136,.08);display:none}
.inicio-flujo .if-aviso.if-ver{display:block}
@media (max-width:640px){.inicio-flujo li{grid-template-columns:1.6rem 1fr}.inicio-flujo .if-botones{grid-column:2}}
</style>"""

JS_INICIO = """<script>
(function(){
  var caja=document.querySelector('.inicio-flujo'); if(!caja) return;
  var filas=[].slice.call(caja.querySelectorAll('li')), aviso=caja.querySelector('.if-aviso');
  function activar(i){filas.forEach(function(f,k){f.classList.toggle('if-activa',k===i);f.classList.toggle('if-hecha',k<i);});
    if(caja.open && filas[i]) filas[i].scrollIntoView({block:'nearest',behavior:'smooth'});}
  function decir(t){aviso.textContent=t;aviso.classList.add('if-ver');}
  function ir(d){
    if(d.flujo){location.href=d.flujo;return;}
    var nodo=document.querySelector('[data-node-id="e'+d.paso+'"]');
    if(!nodo){decir('El paso '+d.paso+' todavía no se hace en TEST: el flujo llega hasta donde se probó.');return;}
    decir('Siga en el paso '+d.paso+'. Se abrió su guía campo por campo.');
    nodo.scrollIntoView({block:'center',behavior:'smooth'});
    setTimeout(function(){nodo.dispatchEvent(new MouseEvent('click',{bubbles:true}));},350);
  }
  caja.addEventListener('click',function(e){
    var b=e.target.closest('button[data-ir]'); if(!b) return;
    var i=filas.indexOf(b.closest('li')), d=JSON.parse(b.getAttribute('data-ir'));
    aviso.classList.remove('if-ver');
    if(d==='siguiente'){activar(i+1);return;}
    activar(i); ir(d);
  });
  // Al volver desde otro flujo, el navegador puede restaurar el desplegable abierto.
  window.addEventListener('pageshow',function(e){if(e.persisted) caja.open=false;});
  activar(0);
})();
</script>"""


def _html_inicio(slug, carpeta_html):
    """Tarjeta «¿Por dónde empiezo?» del flujo de prueba: preguntas sí/no que llevan al paso o al flujo que falta, para
    no repetir lo ya completado. El diagrama sigue siendo una sola línea; la variante va en la tarjeta (ADR-003)."""
    demo = PRUEBAS.get(RE_PREFIJO.sub("", slug))
    ini = demo and demo["ejemplo_prueba_2"].get("inicio")
    if not ini:
        return ""
    e = html.escape
    centro = carpeta_html.parents[1].name

    def destino(d):
        if d == "siguiente" or "paso" in d:
            return d
        carpeta = carpeta_html.parent / d["flujo"]
        archivo = next(carpeta.glob("*.html"), None)
        if not archivo:
            ADVERTENCIAS.append(f"{slug}: «¿Por dónde empiezo?» apunta a un flujo que no existe: {d['flujo']}")
            return "siguiente"
        return {"flujo": f"../{d['flujo']}/{archivo.name}"}

    def boton(clase, texto, d):
        d = destino(d)
        titulo = ("Pasa a la pregunta siguiente" if d == "siguiente" else
                  f"Abre el paso {d['paso']}" if "paso" in d else "Abre el otro flujo")
        return (f'<button type="button" class="{clase}" title="{e(titulo)}" '
                f'data-ir="{e(json.dumps(d, ensure_ascii=False))}">{texto}</button>')

    filas = "".join(
        f'<li><span class="if-n">{k}</span><span>{e(q["pregunta"])}'
        + (f'<span class="if-cita">{e(q["cita"])}</span>' if q.get("cita") else "")
        + f'</span><span class="if-botones">{boton("if-si", "Sí", q["si"])}{boton("if-no", "No", q["no"])}</span></li>'
        for k, q in enumerate(ini["preguntas"], 1))
    return ("<!-- === INICIO DEL FLUJO === -->\n" + CSS_INICIO
            + f'<details class="inicio-flujo">\n  <summary>{e(ini["titulo"])}</summary>\n'
            f'  <p class="if-intro">{e(ini["intro"])}</p>\n  <ol>{filas}</ol>\n  <p class="if-aviso" role="status"></p>\n</details>\n'
            + JS_INICIO + "\n<!-- === /INICIO DEL FLUJO === -->\n")


def _json_seguro(obj):
    """JSON para incrustar en <script>: «</» se escapa para que un texto no cierre el script."""
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def inyectar_en_html(ruta_html, slug):
    """Inyecta CSS, navegación superior/inferior y la guía operativa; se puede ejecutar varias veces.
    Escribe el archivo solo si cambió; devuelve True si lo escribió."""
    nombre = ruta_html.parents[2].name
    id_centro = nombre if nombre in ("idiomas", "computacion", "emprendimiento") else ""
    nav = construir_navegacion_flujos(ruta_html)

    previo = ruta_html.read_text(encoding="utf-8")
    contenido = _limpiar_inyeccion_previa(previo)
    nodo_ids = ids_nodos_en_html(contenido)
    guia = obtener_guia_para_slug(slug, id_centro, nodo_ids)
    _resolver_diapositivas(guia, ruta_html.parent, slug)
    _resolver_capturas(guia, ruta_html.parent, slug)
    def ruta_asset(nombre_asset):
        return html.escape(os.path.relpath(ASSETS_DIR / nombre_asset, ruta_html.parent).replace(os.sep, "/"), quote=True)

    antes = _html_antes_nrc(slug, ruta_html.parent)
    prueba = _guia_prueba_embebida(slug, id_centro, ruta_html.parent) if antes else None
    if prueba:
        antes += f"<script>window.__PRUEBA_GUIA = {_json_seguro(prueba)};</script>\n"
    if antes:
        i = contenido.find('<script id="archify-i18n-data"')
        if i == -1:
            ADVERTENCIAS.append(f"{slug}: no se encontró dónde poner la tabla «Antes del NRC»")
        else:
            contenido = contenido[:i] + antes + "    " + contenido[i:]

    inicio = _html_inicio(slug, ruta_html.parent)
    if inicio:
        i = contenido.find('<script id="archify-i18n-data"')
        if i == -1:
            ADVERTENCIAS.append(f"{slug}: no se encontró dónde poner «¿Por dónde empiezo?»")
        else:
            contenido = contenido[:i] + inicio + "    " + contenido[i:]

    if re.search(r'<div class="header"', contenido):
        contenido = re.sub(r'(<div class="header"[^>]*>)', lambda m: nav["nav_top"] + "\n    " + m.group(1), contenido, count=1)
    else:
        ADVERTENCIAS.append(f"{slug}: no se encontró <div class=\"header\">; no se inyectó la barra superior")

    bloque = (
        "<!-- === ASISTENTE CCEE INTEGRADO START === -->\n"
        + JS_SCRIPT_TEMPLATE
        .replace("__CSS__", CSS_MODAL)
        .replace("__HOJA_ASISTENTE__", ruta_asset("asistente_ia.css"))
        .replace("__CODIGO_ASISTENTE__", ruta_asset("asistente_ia.js"))
        .replace("__KNOWLEDGE_SCRIPT__", ruta_asset("asistente_conocimiento.js"))
        .replace("__DIAPOS_SCRIPT__", ruta_asset("asistente_diapositivas.js"))
        .replace("__GUIA_JSON__", _json_seguro(guia))
        .replace("__SIGUIENTE_FLUJO_JSON__", _json_seguro(nav["flujo_sig"]))
        .replace("__ANTERIOR_FLUJO_JSON__", _json_seguro(nav["flujo_ant"]))
        .replace("__VOLVER_CENTROS_URL__", nav["url_centros"])
        + "\n<!-- === ASISTENTE CCEE INTEGRADO END === -->"
    )
    extra = (nav["nav_bottom"] + "\n" if nav["nav_bottom"] else "") + bloque
    i = contenido.rfind("</body>")
    contenido = contenido[:i] + extra + "\n" + contenido[i:] if i != -1 else contenido + "\n" + extra

    # Tema blanco por defecto (commit c5a6696): Archify sigue el tema del sistema; aquí se fija «light»
    # salvo que el visitante haya elegido otro con el botón (localStorage) o la URL.
    contenido = contenido.replace('<html lang="es" data-theme="dark"', '<html lang="es" data-theme="light"', 1)
    contenido = contenido.replace("theme = window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';",
                                  "theme = 'light';")
    contenido = contenido.replace("return window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';",
                                  "return 'light';")

    if contenido == previo:
        return False
    ruta_html.write_text(contenido, encoding="utf-8")
    return True


def inyectar_todos():
    raiz = Path(__file__).resolve().parent.parent.parent
    cont = total = 0
    ADVERTENCIAS.clear()
    for html_file in sorted((raiz / "centros").glob("**/diagramas/**/*.html")):
        total += 1
        if inyectar_en_html(html_file, html_file.stem):
            cont += 1
    print(f"Inyección completada: {cont} de {total} diagramas HTML cambiaron.")
    if ADVERTENCIAS:
        print(f"\n⚠ {len(ADVERTENCIAS)} advertencias de guías:")
        for a in ADVERTENCIAS:
            print("  -", a)
    return cont


if __name__ == "__main__":
    inyectar_todos()

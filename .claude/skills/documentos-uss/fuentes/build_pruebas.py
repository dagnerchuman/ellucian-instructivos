# -*- coding: utf-8 -*-
"""PPT «Prueba de punta a punta» de un centro, con la plantilla Ppt. USS 2026.

Uso:
  python3 build_pruebas.py emprendimiento [--muestra] [--salida RUTA.pptx]
Arquitectura: docs/presentaciones/ARQUITECTURA-PPT-PRUEBAS-DE-PUNTA-A-PUNTA.md (aprobada el 04/12/2026, C256).
Datos: centros/<centro>/datos.json › demostraciones[0].ejemplo_prueba_2 (pasos, tabla, capturas anotadas). No se
escribe ningún dato del caso a mano: aquí solo van los rótulos y en qué fase va cada paso.
"""
import argparse
import glob
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts', 'pptx'))
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts', 'pdf'))
import uss2026 as U  # noqa: E402
from common import PAGINAS, SIGLAS  # noqa: E402

RAIZ = U.RAIZ
REGISTRO = os.path.join(RAIZ, '.claude/skills/preguntas-y-dudas-centros/registro.md')
DUDAS_CENTRO = []
NEON = '00F000'   # verde de los títulos de la plantilla (diapositiva 6)

# Fases comunes a los tres centros (arquitectura, sección 5)
FASES = [
    ('0', 'Antes del NRC', 'El periodo y la parte de periodo ya están abiertos en SOATERM'),
    ('1', 'Abrir y preparar el NRC', 'El NRC queda creado, con horario, docente, carga, malla y cupo'),
    ('2', 'Evaluación y asistencia', 'El NRC ya sabe cómo se califica y cómo se toma asistencia'),
    ('3', 'Alumno y matrícula', 'El alumno existe, está admitido en el programa y matriculado'),
    ('4', 'Clases', 'El docente pasa lista y pone las notas en el Autoservicio'),
    ('5', 'Cierre', 'La nota final pasa a la historia académica'),
]

CENTROS = {
    'emprendimiento': {
        'nombre': 'Centro de Emprendimiento', 'corto': 'EMPRENDIMIENTO',
        'fases': {'1': [1, 2, 3, 4, 5, 8], '2': [6, 7], '3': [9, 10, 11], '4': [12, 13, 14], '5': [15, 16, 17]},
        # (rótulo, paso cuya «etiqueta» es el valor)
        'ficha': [('NRC y sección', 1), ('Horario y aula', 2), ('Carga docente', 4), ('Malla', 5),
                  ('Fórmula de notas', 6), ('Cupo', 8), ('Alumno de prueba', 9), ('Docente principal', 12),
                  ('Resultado', 17)],
        'portada': 3,
    },
    # 10045: alumno ya existente (sin GOAMTCH ni SAAQUIK) y sin paso de cupo; la baja DD va en el cierre
    'computacion': {
        'nombre': 'Centro de Computación (Informática)', 'corto': 'COMPUTACIÓN',
        'fases': {'1': [1, 2, 3, 4, 5], '2': [6, 7], '3': [8], '4': [9, 10], '5': [11, 12, 13, 14]},
        # el 10045 ya existía y el alumno ya estaba admitido (plan 4, CMEMC44): no hay cupo ni admisión
        'logros': {'1': 'El NRC queda listo, con horario, docente, carga y malla',
                   '3': 'El alumno, ya admitido en su programa, queda matriculado en el NRC'},
        'ficha': [('NRC', 1), ('Horario', 2), ('Docente principal', 3), ('Carga docente', 4), ('Malla', 5),
                  ('Fórmula de notas', 6), ('Asistencia', 7), ('Matrícula', 8), ('Resultado', 14)],
        'portada': 3,
    },
}


# ---------------------------------------------------------------- datos
def cargar(centro):
    d = json.load(open(os.path.join(RAIZ, 'centros', centro, 'datos.json'), encoding='utf-8'))
    demo = d['demostraciones'][0]
    e = demo['ejemplo_prueba_2']
    hits = glob.glob(os.path.join(RAIZ, 'centros', centro, 'diagramas', '*', e['carpeta'], 'anotadas'))
    if not hits:
        raise SystemExit(f'No están las capturas anotadas de «{e["carpeta"]}»')
    return d, e, hits[0]


def significado(codigo):
    if codigo in PAGINAS:
        return PAGINAS[codigo]
    if codigo.lower() in SIGLAS:
        return SIGLAS[codigo.lower()][0]
    return SIGLAS.get(codigo, (None,))[0]


def con_significado(codigo):
    s = significado(codigo)
    return f'{codigo} ({s})' if s and s.lower() != codigo.lower() else codigo


def dudas_abiertas(ids):
    """Solo las dudas que el registro no marca como resueltas."""
    reg = open(REGISTRO, encoding='utf-8').read()
    abiertas = []
    for i in ids:
        m = re.search(rf'^\| {re.escape(i)} \|(.*)$', reg, re.M)
        if m and ('✅' in m.group(1)[:40] or 'Resuelta' in m.group(1)[:60]):
            continue
        if any(x['id'] == i and str(x.get('estado', '')).lower().startswith('resuelta') for x in DUDAS_CENTRO):
            continue
        abiertas.append(i)
    return abiertas


def corto(t, n=150):
    t = re.sub(r'\s+', ' ', str(t)).strip()
    return t if len(t) <= n else t[:n - 1].rsplit(' ', 1)[0] + '…'


# ---------------------------------------------------------------- diapositivas
def portada(deck, c, d, e, color):
    s = deck.nueva('titulo')
    U.texto(s, 0.8, 1.0, 8, 0.4, 'CENTROS EMPRESARIALES · ELLUCIAN BANNER · TEST', size=14, color='FFFFFF', bold=True)
    U.texto(s, 0.8, 1.6, 10.5, 1.0, 'PRUEBA DE PUNTA A PUNTA', size=48, color=NEON, bold=True)
    # el curso de la prueba: fila «Materia y curso» del paso 1 (no el curso_ejemplo del centro)
    curso = next((f[1] for f in e['pasos'][0]['tabla']['filas'] if f[0].lower().startswith('materia')), '')
    curso = curso.replace('«', '').replace('»', '')
    U.texto(s, 0.8, 2.75, 10.5, 1.4, [
        [(c['nombre'], {'b': True, 's': 30})],
        [(f'NRC {e["nrc"]} · {curso}', {'s': 22})],
    ], color='FFFFFF', after=4)
    U.etiqueta(s, 0.8, 4.45, f'{len(e["pasos"])} pasos hechos en TEST', fill=color, size=14, alto_=0.42, pad=0.2)
    U.texto(s, 0.8, 6.55, 7, 0.4, f'Elaborado por: {U.AUTHOR}', size=13, color='FFFFFF', bold=True)
    U.imagen(s, os.path.join(os.path.dirname(U.__file__), 'logo-uss-blanco.png'), 8.3, 6.45, h=0.5, borde=None)
    U.imagen(s, os.path.join(os.path.dirname(U.__file__), 'logo-ellucian-blanco.png'), 10.95, 6.47, h=0.45, borde=None)


def mapa(deck, c, e, color):
    s = deck.nueva('contenido')
    U.titulo_contenido(s, 'El recorrido de la prueba', 'Seis fases, las mismas en los tres centros', acento=color)
    pasos = {p['n']: p for p in e['pasos']}
    n_f = len(FASES)
    gap = 0.12
    w = (U.X1 - U.X0 - gap * (n_f - 1)) / n_f
    y = 1.55
    for i, (num, nom, _) in enumerate(FASES):
        x = U.X0 + i * (w + gap)
        hecha = num in c['fases']
        U.caja(s, x, y, w, 0.75, fill=color if hecha else U.SOFT, radio=0.1)
        U.texto(s, x + 0.08, y, w - 0.16, 0.75, [[(f'FASE {num}', {'b': True, 's': 10})], [(nom, {'b': True, 's': 12})]],
                color='FFFFFF' if hecha else U.MUTED, anchor='m', align='c')
        if i < n_f - 1:
            U.flecha(s, x + w + 0.01, y + 0.375, x + w + gap - 0.01, y + 0.375, color=U.MUTED, grosor=1.25)
        yy = y + 0.95
        if not hecha:
            U.texto(s, x, yy, w, 0.9, 'Ya estaba abierto en TEST: periodo 202656 y su parte.', size=10, color=U.MUTED, align='c')
            continue
        for n in c['fases'][num]:
            p = pasos[n]
            U.circulo(s, x + 0.17, yy + 0.17, 0.3, color, n, size=10)
            U.texto(s, x + 0.38, yy - 0.02, w - 0.38, 0.62, [[(p['codigo'], {'b': True, 's': 11, 'c': U.INK})],
                                                           [(p['accion'], {'s': 10, 'c': U.MUTED})]], spacing=0.95)
            yy += 0.68
    U.pie(s, f'Quién lo hace: el centro, Registros Académicos, Admisión, el jefe del centro o el docente, según el paso. '
             f'Fuente: centros/{c["id"]}/datos.json.')


def ficha(deck, c, d, e, color):
    s = deck.nueva('contenido2')
    U.titulo_contenido(s, f'El caso: NRC {e["nrc"]}', corto(e['caso'], 130), acento=color)
    pasos = {p['n']: p for p in e['pasos']}
    cols, gap = 3, 0.18
    w = (U.X1 - U.X0 - gap * (cols - 1)) / cols
    h = 1.45
    for i, (rot, n) in enumerate(c['ficha']):
        x = U.X0 + (i % cols) * (w + gap)
        y = 1.55 + (i // cols) * (h + gap)
        U.caja(s, x, y, w, h, fill=U.SOFT, radio=0.1)
        U.caja(s, x, y + 0.18, 0.06, h - 0.36, fill=color, forma=U.MSO_SHAPE.RECTANGLE)
        p = pasos[n]
        U.texto(s, x + 0.22, y + 0.14, w - 0.35, 0.3, rot.upper(), size=10, color=U.MUTED, bold=True)
        U.texto(s, x + 0.22, y + 0.42, w - 0.35, 0.55, p.get('etiqueta') or p['dato'], size=17, color=U.INK, bold=True)
        U.texto(s, x + 0.22, y + 0.95, w - 0.35, 0.45, f'Paso {n} · {p["codigo"]}', size=10, color=color, bold=True)
    U.pie(s, f'{d["programa"]["codigo"]} ({d["programa"]["nombre"]}) · nivel {d["nivel"]["codigo"]} · materia '
             f'{d["materia"]["codigo"]} · {e.get("horario", "")}')


def divisor(deck, num, nom, logro, hoy=None):
    s = deck.nueva('titulo')
    U.texto(s, 0.8, 2.0, 11, 0.5, f'FASE {num}', size=18, color='FFFFFF', bold=True, align='c')
    U.texto(s, 0.8, 2.55, 11.7, 1.1, nom.upper(), size=48, color=NEON, bold=True, align='c')
    U.texto(s, 1.5, 3.75, 10.3, 0.9, logro, size=24, color='FFFFFF', align='c')
    if hoy:
        U.texto(s, 1.5, 5.2, 10.3, 0.8, [[('Hoy en SEUSS: ', {'b': True}), (hoy, {})]], size=16, color='FFFFFF', align='c')


def _filas_de(p, caps):
    usados = sorted({q['n'] for cap in caps for q in cap.get('cuadros', [])})
    filas = p['tabla']['filas']
    return [(n, filas[n - 1]) for n in usados if 0 < n <= len(filas)]


def _lista_filas(s, x, y, w, h, filas, color, size=12):
    """Filas numeradas igual que los cuadros de la captura: «n  Campo: Valor». Achica la letra si no entra."""
    for sz in (size, size - 1, size - 2, 10, 9):
        total = sum(U.alto(f'{f[0]}: {f[1]}', w - 0.42, sz) + 0.1 for _, f in filas)
        if total <= h:
            break
    while filas and sum(U.alto(f'{f[0]}: {f[1]}', w - 0.42, sz) + 0.1 for _, f in filas) > h:
        filas = filas[:-1]          # lo que no entra queda en la tabla del paso (tipo F)
    yy = y
    for n, f in filas:
        hh = U.alto(f'{f[0]}: {f[1]}', w - 0.42, sz)
        U.circulo(s, x + 0.14, yy + sz / 72 * 0.62, 0.26, color, n, size=9)
        U.texto(s, x + 0.36, yy - 0.03, w - 0.36, hh + 0.05, [[(f[0] + ': ', {'b': True}), (f[1], {})]], size=sz,
                color=U.INK, spacing=0.95)
        yy += hh + 0.1


def ruta(carpeta, archivo):
    """La captura anotada; si no tiene cuadros no se anotó y se usa la original de la carpeta de arriba."""
    f = os.path.join(carpeta, archivo)
    return f if os.path.exists(f) else os.path.join(os.path.dirname(carpeta), archivo)


def elegir(p, carpeta, k):
    """Las k capturas que más filas muestran (y, a igualdad, las más grandes), en el orden del paso."""
    from PIL import Image
    def peso(i):
        cap = p['capturas'][i]
        w, h = Image.open(ruta(carpeta, cap['archivo'])).size
        return (len({q['n'] for q in cap.get('cuadros', [])}), w * h)
    idx = sorted(range(len(p['capturas'])), key=peso, reverse=True)[:k]
    return sorted(idx)


def paso(deck, p, carpeta, color, caps_idx=None, total=None):
    """Tipo E (una captura) o E2 (dos). caps_idx: qué capturas del paso se muestran."""
    caps = p['capturas'] if caps_idx is None else [p['capturas'][i] for i in caps_idx]
    s = deck.nueva('contenido')
    U.titulo_contenido(s, f'{p["n"]} · {p["codigo"]} · {p["accion"]}', con_significado(p['codigo']) + f' · {p["dato"]}',
                       acento=color)
    q = f'Quién: {p["quien"]}'
    U.etiqueta(s, U.X1 - (len(q) * 10 * 0.55 / 72 + 0.24), 1.27, q, fill=color, size=10, alto_=0.28)   # pegada a X1
    filas = _filas_de(p, caps)
    if len(caps) == 1:
        cap = caps[0]
        _, _, _, rh = U.imagen(s, ruta(carpeta, cap['archivo']), U.X0, 1.62, w=7.25)
        px, pw = 7.95, U.X1 - 7.95
        U.texto(s, px, 1.62, pw, 0.5, cap['texto'], size=14, color=U.DARK, bold=True)
        top = 1.62 + U.alto(cap['texto'], pw, 14) + 0.15
        _lista_filas(s, px, top, pw, 6.25 - top, filas, color)
        yres = min(1.62 + rh + 0.15, 6.3)
        U.caja(s, U.X0, yres, U.X1 - U.X0, 0.62, fill='EEF7E9', radio=0.08)
        U.texto(s, U.X0 + 0.15, yres, U.X1 - U.X0 - 0.3, 0.62, [[('Resultado: ', {'b': True, 'c': U.GREEN}),
                                                                 (corto(p['resultado'], 190), {})]], size=12, anchor='m')
    else:
        cw = (U.X1 - U.X0 - 0.2) / 2
        hmax = 0
        for i, cap in enumerate(caps[:2]):
            x = U.X0 + i * (cw + 0.2)
            U.texto(s, x, 1.62, cw, 0.3, cap['texto'], size=12, color=U.DARK, bold=True)
            _, _, _, rh = U.imagen(s, ruta(carpeta, cap['archivo']), x, 1.95, w=cw, h=2.75)
            hmax = max(hmax, rh)
        ytab = 1.95 + hmax + 0.15
        mitad = (len(filas) + 1) // 2
        for i, grupo in enumerate((filas[:mitad], filas[mitad:])):
            _lista_filas(s, U.X0 + i * (cw + 0.2), ytab, cw, 6.42 - ytab, grupo, color, size=11)
        U.caja(s, U.X0, 6.47, U.X1 - U.X0, 0.52, fill='EEF7E9', radio=0.08)
        U.texto(s, U.X0 + 0.15, 6.47, U.X1 - U.X0 - 0.3, 0.52, [[('Resultado: ', {'b': True, 'c': U.GREEN}),
                                                               (corto(p['resultado'], 190), {})]], size=12, anchor='m')
    U.pie(s, f'En Ellucian: {p["cita"]}' )


def tabla_campos(deck, p, color):
    """Tipo F: todos los campos del paso en una tabla nativa pequeña."""
    s = deck.nueva('contenido2')
    U.titulo_contenido(s, f'{p["n"]} · {p["codigo"]} · todos los campos', con_significado(p['codigo']), acento=color)
    filas = p['tabla']['filas']
    cols = ['N.º', 'Campo', 'Valor', 'Quién lo pone']
    anchos = [0.5, 2.5, 5.7, 1.9]
    sz = 11 if len(filas) <= 10 else 10
    alto_fila = 0.36
    tbl = s.shapes.add_table(len(filas) + 1, 4, U.Inches(U.X0), U.Inches(1.55), U.Inches(sum(anchos)),
                             U.Inches(alto_fila * (len(filas) + 1))).table
    for j, w in enumerate(anchos):
        tbl.columns[j].width = U.Inches(w)
    for i in range(len(filas) + 1):
        tbl.rows[i].height = U.Inches(alto_fila)
        for j in range(4):
            cell = tbl.cell(i, j)
            if i == 0:
                t, fill, col, b = cols[j], color, 'FFFFFF', True
            else:
                f = filas[i - 1]
                t = str(i) if j == 0 else (f[j - 1] if j < 3 else f[2])
                fill, col, b = ('FFFFFF' if i % 2 else U.SOFT), U.INK, j in (0, 1)
            cell.fill.solid()
            cell.fill.fore_color.rgb = U.rgb(fill)
            cell.margin_left = cell.margin_right = U.Inches(0.06)
            cell.margin_top = cell.margin_bottom = U.Inches(0.03)
            tf = cell.text_frame
            tf.word_wrap = True
            tf.paragraphs[0].text = ''
            U._run(tf.paragraphs[0], corto(t, 95), sz, col, bold=b)
    U.pie(s, f'Los números son los de los cuadros de las capturas. Fuente: {p["cita"]}')


def resultado(deck, c, e, color):
    s = deck.nueva('contenido2')
    U.titulo_contenido(s, 'Lo que quedó probado', corto(e.get('avance', ''), 150), acento=color)
    pasos = {p['n']: p for p in e['pasos']}
    y = 1.6
    for num, nom, _ in FASES:
        ns = c['fases'].get(num)
        U.circulo(s, U.X0 + 0.22, y + 0.25, 0.4, color if ns else U.LINE, '✓' if ns else '–', size=14)
        if ns:
            ult = pasos[ns[-1]]
            U.texto(s, U.X0 + 0.6, y, 3.4, 0.5, f'Fase {num} · {nom}', size=14, bold=True, color=U.INK, anchor='m')
            U.texto(s, 4.1, y, U.X1 - 4.1, 0.5, [[(f'Paso {ult["n"]} · {ult["codigo"]}: ', {'b': True, 'c': color}),
                                                  (corto(ult['resultado'], 120), {})]], size=12, anchor='m')
        else:
            U.texto(s, U.X0 + 0.6, y, 10, 0.5, f'Fase {num} · {nom}: ya estaba en TEST', size=14, color=U.MUTED, anchor='m')
        y += 0.82
    U.pie(s, f'Pendiente: {e.get("pendiente", "—")}')


def dudas(deck, d, color):
    s = deck.nueva('contenido2')
    U.titulo_contenido(s, 'Dudas abiertas', 'Las que el registro todavía no da por resueltas', acento=color)
    DUDAS_CENTRO[:] = d.get('dudas', [])
    ids = dudas_abiertas([x['id'] for x in d.get('dudas', [])])
    items = [x for x in d.get('dudas', []) if x['id'] in ids]
    grupos = [('Para Ellucian', [x for x in items if x['id'].startswith('E')]),
              ('Para la USS', [x for x in items if x['id'].startswith('U')])]
    w = (U.X1 - U.X0 - 0.3) / 2
    for i, (tit, xs) in enumerate(grupos):
        x = U.X0 + i * (w + 0.3)
        U.caja(s, x, 1.55, w, 5.3, fill=U.SOFT, radio=0.1)
        U.texto(s, x + 0.25, 1.7, w - 0.5, 0.4, tit.upper(), size=14, bold=True, color=color)
        yy = 2.2
        if not xs:
            U.texto(s, x + 0.25, yy, w - 0.5, 0.5, 'Ninguna abierta.', size=13, color=U.MUTED)
        for q in xs:
            hh = U.alto(q['texto'], w - 1.1, 13)
            U.texto(s, x + 0.25, yy, 0.65, 0.3, q['id'], size=12, bold=True, color=color)
            U.texto(s, x + 0.85, yy, w - 1.1, hh + 0.1, q['texto'], size=13, color=U.INK)
            yy += hh + 0.25


def glosario(deck, e, color):
    s = deck.nueva('contenido2')
    U.titulo_contenido(s, 'Glosario', 'Páginas de Banner de esta prueba', acento=color)
    cods = []
    for p in e['pasos']:
        if p['codigo'] not in cods:
            cods.append(p['codigo'])
    extra = ['NRC', 'TEST']
    items = [(k, significado(k) or '') for k in cods] + [(k, (SIGLAS.get(k) or ('',))[0] or
                                                          {'TEST': 'ambiente de pruebas de Banner'}.get(k, ''))
                                                         for k in extra]
    cols = 2
    filas = (len(items) + cols - 1) // cols
    w = (U.X1 - U.X0 - 0.4) / cols
    for i, (k, v) in enumerate(items):
        x = U.X0 + (i // filas) * (w + 0.4)
        y = 1.6 + (i % filas) * 0.48
        U.texto(s, x, y, 1.7, 0.4, k, size=14, bold=True, color=color, anchor='m')
        U.texto(s, x + 1.75, y, w - 1.75, 0.4, v[:1].upper() + v[1:], size=13, color=U.INK, anchor='m')


def cierre(deck):
    deck.nueva('cierre')


# ---------------------------------------------------------------- armado
def construir(centro, muestra, salida):
    c = dict(CENTROS[centro], id=centro)
    d, e, carpeta = cargar(centro)
    color = U.CENTRO_COLOR[centro]
    deck = U.Deck()
    pasos = {p['n']: p for p in e['pasos']}
    deck.nueva(U.FONDO['marca'] + 0)            # A0: apertura con la foto del campus
    portada(deck, c, d, e, color)              # A
    mapa(deck, c, e, color)                    # B
    ficha(deck, c, d, e, color)                # C
    if muestra:
        num, nom, logro = FASES[1]
        divisor(deck, num, nom, logro)         # D
        paso(deck, pasos[1], carpeta, color, caps_idx=elegir(pasos[1], carpeta, 1))  # E: una captura
        paso(deck, pasos[6], carpeta, color, caps_idx=elegir(pasos[6], carpeta, 2))  # E2: dos capturas
        tabla_campos(deck, pasos[6], color)                              # F
    else:
        for num, nom, logro in FASES:
            if num not in c['fases']:
                continue
            divisor(deck, num, nom, c.get('logros', {}).get(num, logro))
            for n in c['fases'][num]:
                p = pasos[n]
                caps = p['capturas']
                if len(caps) <= 1:
                    paso(deck, p, carpeta, color)
                else:
                    paso(deck, p, carpeta, color, caps_idx=elegir(p, carpeta, 2))
    resultado(deck, c, e, color)               # G
    dudas(deck, d, color)                      # H
    glosario(deck, e, color)                   # I
    cierre(deck)                               # J
    titulo = f'PRUEBA DE PUNTA A PUNTA - {c["corto"]} - CENTROS EMPRESARIALES'
    return deck.guardar(salida, titulo)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('centro', choices=sorted(CENTROS))
    ap.add_argument('--muestra', action='store_true')
    ap.add_argument('--salida')
    a = ap.parse_args()
    nombre = ('MUESTRA - ' if a.muestra else '') + f'PRUEBA DE PUNTA A PUNTA - {CENTROS[a.centro]["corto"]} - CENTROS EMPRESARIALES.pptx'
    out = a.salida or os.path.join(RAIZ, 'docs/presentaciones', nombre)
    print(construir(a.centro, a.muestra, out))

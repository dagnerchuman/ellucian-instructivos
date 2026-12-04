# -*- coding: utf-8 -*-
"""Piezas para presentaciones con la plantilla «Ppt. USS 2026» (docs/presentaciones/ppts-ellucian/).

La plantilla tiene 9 diapositivas, cada una con una imagen de fondo a pantalla completa:
  1 morado con el lema · 2 a 5 foto de campus y banda morada · 6 morado con rayas (título)
  7 blanco, logo USS y líneas moradas · 8 igual con líneas verdes · 9 cierre verde.
Este módulo crea diapositivas nuevas copiando esos fondos y dibuja encima con python-pptx (formas nativas y
editables). Al guardar se quitan las 9 originales. La plantilla anterior (tema 2) sigue en ussdeck.py.

Geometría medida sobre los fondos (pulgadas, 13,333 × 7,5):
  contenido (7 y 8): logo USS x 0,44–1,54 · y 0,42–1,04; líneas desde x 11,83 → área útil x 0,45–11,6.
"""
import io
import os
import re

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
TEMPLATE = os.environ.get('USS_PPT_2026', os.path.join(RAIZ, 'docs/presentaciones/ppts-ellucian/Ppt. USS 2026.pptx'))
LOGO_ELLUCIAN = os.path.join(os.path.dirname(__file__), 'logo-ellucian.png')
AUTHOR = 'Dagner Anibal Chuman Lluen'

PURPLE, DARK, GREEN, LGREEN = '7030A0', '5C2193', '4EA72E', '92D050'
INK, MUTED, LINE, SOFT = '1F1A24', '5E5866', 'DDD6E5', 'F5F1F9'
CENTRO_COLOR = {'idiomas': '7030A0', 'computacion': '0E8A5F', 'emprendimiento': 'C2501C'}
FONT = 'Calibri'

# Fondo de la plantilla por tipo
FONDO = {'marca': 2, 'marca2': 3, 'marca3': 4, 'marca4': 5, 'titulo': 6, 'contenido': 7, 'contenido2': 8, 'cierre': 9}
X0, X1 = 0.45, 11.6          # área útil horizontal de las diapositivas de contenido
TOP = 1.25                   # debajo del logo y del título


def rgb(h):
    return RGBColor.from_string(h)


class Deck:
    def __init__(self, template=TEMPLATE):
        self.prs = Presentation(template)
        self._orig = list(self.prs.slides)
        self._fondos = {}
        for i, s in enumerate(self._orig, 1):
            pic = [sh for sh in s.shapes if sh.shape_type == 13][0]
            self._fondos[i] = pic.image.blob
        self.blank = [l for l in self.prs.slide_layouts if l.name == 'En blanco'][0]

    def nueva(self, fondo):
        s = self.prs.slides.add_slide(self.blank)
        n = FONDO[fondo] if isinstance(fondo, str) else fondo
        s.shapes.add_picture(io.BytesIO(self._fondos[n]), 0, 0, self.prs.slide_width, self.prs.slide_height)
        return s

    def guardar(self, path, titulo):
        lst = self.prs.slides._sldIdLst
        for sldId in list(lst)[:len(self._orig)]:
            self.prs.part.drop_rel(sldId.rId)
            lst.remove(sldId)
        cp = self.prs.core_properties
        cp.title, cp.author, cp.last_modified_by = titulo, AUTHOR, AUTHOR
        self.prs.save(path)
        return path


# ---------------------------------------------------------------- texto
def _run(p, text, size, color, bold=False, italic=False):
    r = p.add_run()
    r.text = text
    f = r.font
    f.size, f.bold, f.italic, f.name = Pt(size), bold, italic, FONT
    f.color.rgb = rgb(color)
    return r


def texto(slide, x, y, w, h, parrafos, size=14, color=INK, bold=False, align='l', anchor='t', spacing=1.0,
          after=0, margin=0.04):
    """parrafos: str, o lista de párrafos; cada párrafo es str o lista de (texto, {'b':, 'c':, 's':, 'i':})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for side in ('left', 'right', 'top', 'bottom'):
        setattr(tf, f'margin_{side}', Inches(margin))
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(parrafos, str):
        parrafos = [parrafos]
    for i, par in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        p.line_spacing = spacing
        p.space_after = Pt(after)
        if isinstance(par, str):
            par = [(par, {})]
        for t, st in par:
            _run(p, t, st.get('s', size), st.get('c', color), st.get('b', bold), st.get('i', False))
    return tb


def caja(slide, x, y, w, h, fill=None, line=None, radio=0.08, forma=MSO_SHAPE.ROUNDED_RECTANGLE, grosor=1.0):
    sh = slide.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    if forma == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = min(0.5, radio / max(0.01, min(w, h)))
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(grosor)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    sh.text_frame.text = ''
    return sh


def circulo(slide, cx, cy, d, fill, label, size=11, color='FFFFFF'):
    sh = caja(slide, cx - d / 2, cy - d / 2, d, d, fill=fill, forma=MSO_SHAPE.OVAL)
    tf = sh.text_frame
    for side in ('left', 'right', 'top', 'bottom'):
        setattr(tf, f'margin_{side}', 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _run(p, str(label), size, color, bold=True)
    return sh


def flecha(slide, x1, y1, x2, y2, color=MUTED, grosor=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(grosor)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'})
    ln.append(tail)
    return c


def imagen(slide, path, x, y, w=None, h=None, borde=LINE):
    """Inserta la imagen dentro del rectángulo (x, y, w, h) sin deformarla; devuelve (x, y, w, h) real."""
    iw, ih = Image.open(path).size
    if w and h:
        k = min(w / iw, h / ih)
        rw, rh = iw * k, ih * k
        x, y = x + (w - rw) / 2, y
    elif w:
        rw, rh = w, w * ih / iw
    else:
        rw, rh = h * iw / ih, h
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(rw), Inches(rh))
    if borde:
        pic.line.color.rgb = rgb(borde)
        pic.line.width = Pt(0.75)
    return x, y, rw, rh


# ---------------------------------------------------------------- medidas de texto
def lineas(text, ancho_in, size):
    """Líneas aproximadas que ocupa un texto en Calibri (ancho medio de carácter ≈ 0,5 em)."""
    por_linea = max(1, int(ancho_in * 72 / (size * 0.5)))
    total = 0
    for parte in str(text).split('\n'):
        n, cur = 1, 0
        for w_ in parte.split():
            add = len(w_) + (1 if cur else 0)
            if cur + add > por_linea:
                n, cur = n + 1, len(w_)
            else:
                cur += add
        total += n
    return total


def alto(text, ancho_in, size, spacing=1.0):
    return lineas(text, ancho_in, size) * size * 1.2 * spacing / 72


# ---------------------------------------------------------------- piezas comunes
def titulo_contenido(slide, titulo, sub=None, acento=PURPLE):
    """Título a la derecha del logo USS (y 0,42–1,04) y una raya fina del color del centro."""
    size = 24 if len(titulo) <= 48 else 20
    texto(slide, 1.9, 0.36, X1 - 1.9, 0.62, [[(titulo.upper(), {'b': True})]], size=size, color=DARK, anchor='m')
    if sub:
        sub = re.sub(r'\s+', ' ', sub).strip()
        if lineas(sub, X1 - 1.9, 12) > 1:              # una sola línea: se corta en una palabra
            while lineas(sub + '…', X1 - 1.9, 12) > 1:
                sub = sub.rsplit(' ', 1)[0]
            sub += '…'
        texto(slide, 1.9, 0.92, X1 - 1.9, 0.3, sub, size=12, color=MUTED, anchor='t')
    caja(slide, 1.9, 1.2 if sub else 1.02, 0.9, 0.05, fill=acento, forma=MSO_SHAPE.RECTANGLE)


def pie(slide, texto_pie, color=MUTED):
    texto(slide, X0, 7.08, X1 - X0, 0.3, texto_pie, size=9, color=color)


def etiqueta(slide, x, y, t, fill, color='FFFFFF', size=10, alto_=0.3, pad=0.12):
    w = len(t) * size * 0.55 / 72 + 2 * pad
    sh = caja(slide, x, y, w, alto_, fill=fill, radio=0.15)
    tf = sh.text_frame
    for side in ('left', 'right', 'top', 'bottom'):
        setattr(tf, f'margin_{side}', 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _run(p, t, size, color, bold=True)
    return w


def logo_ellucian(slide, x, y, h):
    if os.path.exists(LOGO_ELLUCIAN):
        imagen(slide, LOGO_ELLUCIAN, x, y, h=h, borde=None)


def extraer_logo_ellucian(pptx_origen, destino=LOGO_ELLUCIAN):
    """Saca el logo de Ellucian del PPT 4 (imagen arriba a la derecha de la portada)."""
    prs = Presentation(pptx_origen)
    for sh in prs.slides[0].shapes:
        if sh.shape_type == 13 and Emu(sh.left).inches > 8 and Emu(sh.top).inches < 0.5:
            open(destino, 'wb').write(sh.image.blob)
            return destino
    raise RuntimeError('No se encontró el logo de Ellucian en ' + pptx_origen)

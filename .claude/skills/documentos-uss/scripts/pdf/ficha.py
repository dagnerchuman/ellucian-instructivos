"""Cabecera y pie para fichas A4. El pie se imprime en el propio documento para incrustar Inter."""
from html import escape
from common import AUTHOR, _url

ESTILO = """
@page { size: A4; margin: 10mm 11mm 7mm; }
.cabecera-uss { display:flex; align-items:center; gap:14px; margin-bottom:10px; }
.cabecera-uss img:first-child { height:29px; }
.cabecera-uss img:last-child { height:27px; margin-left:auto; }
.cabecera-uss span { border-left:1px solid #cfc8da; padding-left:14px; color:#534962; text-transform:uppercase;
  font-weight:700; letter-spacing:.1em; font-size:7.3pt; }
.pie-uss { position:fixed; bottom:0; left:0; right:0; display:flex; align-items:center;
  justify-content:space-between; color:#534962; font-size:7.3pt; padding-top:5px; border-top:1px solid #cdc4d8; }
.pie-uss b { color:var(--pd); }
"""


def cabecera(seccion, pie):
    return (f'<header class="cabecera-uss"><img src="{_url("img", "uss.png")}" alt="USS">'
            f'<span>{escape(seccion)}</span><img src="{_url("img", "ellucian.png")}" alt="Ellucian"></header>'
            f'<footer class="pie-uss">{escape(pie)}<span>Elaborado por: <b>{escape(AUTHOR)}</b></span></footer>')

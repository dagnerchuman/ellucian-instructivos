"""Guía de inicio del asistente de Centros. Ejecutar con NODE_PATH apuntando a playwright-core."""
import argparse
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
RAIZ = BASE.parents[2]
sys.path.insert(0, str(BASE / 'scripts/pdf'))
from common import check_pdf, render  # noqa: E402
from ficha import ESTILO, cabecera  # noqa: E402

SALIDA = RAIZ / 'docs/capacitacion/GUÍA DE ACTIVACIÓN DEL ASISTENTE IA - CENTROS EMPRESARIALES.pdf'
PANEL = RAIZ / 'docs/fuentes/guia-asistente/ajustes.png'
CENTROS = 'https://centros-empresariales-ellucian.vercel.app/centros/'
KEYS = 'https://console.groq.com/keys'
GROQ = 'https://console.groq.com/docs'

CSS = ESTILO + """
body { font-size:10.7pt; color:#30293d; line-height:1.48; }
.pagina { break-before:page; }
.cabecera-uss { margin-bottom:20px; }
.cabecera-uss span { flex:1; }
h1, h2, h3, p { margin:0; }
h1, h2 { font:700 23pt/1.14 Montserrat; letter-spacing:-.035em; color:#271638; margin:7px 0 10px; }
h3 { font:700 13pt/1.3 Montserrat; letter-spacing:-.02em; color:#2d1d40; margin:0 0 5px; }
.etapa { display:flex; align-items:center; gap:10px; font-weight:700; font-size:8.5pt; color:var(--pd); text-transform:uppercase; letter-spacing:.08em; }
.etapa::before { content:''; width:30px; height:4px; background:var(--g); }
.entradilla { font-size:11.5pt; color:#51465e; max-width:98%; }
.paso { display:grid; grid-template-columns:38px 1fr; gap:12px; margin-top:23px; }
.paso .numero { border-radius:9px; text-align:center; background:var(--pd); color:white; font:700 14pt/36px Montserrat; height:36px; }
a { color:var(--pd); font-weight:600; text-decoration:underline; text-underline-offset:2px; }
.consola { background:#151619; color:white; border-radius:10px; margin:14px 0 0; overflow:hidden; }
.barra { display:flex; gap:22px; padding:11px 18px; background:#23252a; color:#d0cfd2; font-size:9pt; }
.barra b:first-child { margin-right:auto; color:white; }
.barra b:last-child { color:#ff8664; }
.panel { display:flex; justify-content:space-between; align-items:center; padding:23px 19px; }
.panel b { font-size:15pt; }
.panel span { padding:8px 15px; border:2px solid #ff825e; background:#393637; color:white; border-radius:7px; font-size:10pt; font-weight:600; }
.nota { background:#f2edf8; border-left:4px solid var(--p); padding:13px 16px; margin-top:18px; font-size:10.2pt; }
.nota b { color:#4d206e; }
.seguridad { background:#fff6e7; border-color:#bf7900; }
.seguridad b { color:#794609; }
.fuentes { color:#594f65; border-top:1px solid #dfdae5; margin-top:17px; padding-top:9px; font-size:8.5pt; }
.fuentes a { font-size:8.5pt; }
.ajustes { display:grid; grid-template-columns:1fr 56%; gap:18px; margin-top:20px; align-items:center; }
.ajustes img { width:100%; border:1px solid #d4cadd; border-radius:9px; }
.ajustes .paso { margin-top:0; }
.ajustes p+p { margin-top:9px; }
.ejemplo { color:#44205d; font-weight:600; margin-top:8px; }
.resultado { background:#edf7ed; border-left-color:#287253; }
.resultado b { color:#165537; }
.problema { display:grid; grid-template-columns:25% 1fr; gap:10px; padding:9px 0; border-top:1px solid #e3dfe9; font-size:10pt; }
.problema b { color:#46215f; }
h3.ayuda { margin:19px 0 9px; }
"""

def paso(n, titulo, texto):
    return (f'<div class="paso"><span class="numero">{n}</span><div><h3>{titulo}</h3>'
            f'{texto}</div></div>')


def construir():
    if not PANEL.exists():
        raise FileNotFoundError(PANEL)
    # Referencia esquemática de la captura de Groq proporcionada por el usuario, sin su cuenta ni sus claves.
    consola = f"""
      <div class="consola">
        <div class="barra"><b>console.groq.com/keys</b><span>Playground</span><b>API Keys</b></div>
        <div class="panel"><b>API Keys</b><span>+ &nbsp; Create API Key</span></div>
      </div>"""
    pagina1 = cabecera('Centros Empresariales   /   Guía de inicio', 'Asistente IA  ·  Configuración con Groq')
    pagina1 += """
      <div class="etapa">01 / 02 &nbsp; · &nbsp; Cuenta y clave personal</div>
      <h1>Cómo activar el asistente de IA</h1>
      <p class="entradilla">El asistente de inteligencia artificial (IA) ya está en Centros. Se activa desde el navegador, sin instalar programas. Necesita internet y una cuenta personal de Groq, el servicio que redacta las respuestas.</p>"""
    pagina1 += paso(1, 'Abra el asistente en Centros', f"""
      <p>Entre a <a href="{CENTROS}">Centros Empresariales</a> y pulse <b>Asistente IA</b> arriba a la derecha.
      Si no ve el campo <b>Clave de Groq</b>, pulse el engranaje de <b>Ajustes</b> y elija el motor de Groq. Deje abierta esa pestaña.</p>
      <p style="margin-top:6px">Si está leyendo la guía impresa, escriba en su navegador<br><a href="{CENTROS}">centros-empresariales-ellucian.vercel.app/centros/</a></p>""")
    pagina1 += paso(2, 'Entre en Groq y cree su clave', f"""
      <p>Abra <a href="{KEYS}">console.groq.com/keys</a> en otra pestaña o pulse <b>Crear clave en Groq</b> en Ajustes.
      Pulse <b>Login</b> para iniciar sesión en Groq. Si aún no tiene cuenta, regístrese y siga las instrucciones de verificación que aparezcan.</p>
      <p style="margin-top:9px">En <b>API Keys</b> (claves de acceso), pulse <b>+ Create API Key</b>. Si le pide un nombre, escriba por ejemplo <b>Centros USS</b>. Si aparece una fecha de vencimiento, revísela antes de confirmar.</p>{consola}""")
    pagina1 += paso(3, 'Copie la clave completa', """
      <p>Use el botón de copiar junto a la clave recién creada. Vuelva a la pestaña de Centros sin cerrar la ventana de Groq. La versión abreviada con puntos que aparece en la lista no sirve para conectarse.</p>""")
    pagina1 += f"""
      <div class="nota seguridad"><b>Proteja su clave como una contraseña.</b> Úsela solo en su equipo de confianza. No la envíe por chat, correo ni capturas. Si se comparte por error, elimínela en Groq y cree otra.</div>
      <div class="nota"><b>¿Prefiere empezar sin clave?</b> En Ajustes, elija <b>Solo evidencia local CCEE</b> y pulse <b>Guardar</b>. Podrá consultar extractos de los Centros Empresariales sin enviar la pregunta a Groq.</div>
      <p style="margin-top:16px;font-size:10pt"><b>Si no puede crear claves en un equipo de Groq</b>, consulte al responsable del proyecto. Solo el propietario o quien tenga el rol de desarrollador puede gestionarlas.</p>
      <div class="fuentes">Groq &nbsp;·&nbsp; <a href="{GROQ}/quickstart">Primeros pasos</a> &nbsp;·&nbsp; <a href="{KEYS}">API Keys</a> &nbsp;·&nbsp; <a href="{GROQ}/production-readiness/security-onboarding">Seguridad de las claves</a></div>"""

    pagina2 = '<section class="pagina">' + cabecera('Centros Empresariales   /   Guía de inicio', 'Asistente IA  ·  Configuración con Groq')
    pagina2 += """
      <div class="etapa">02 / 02 &nbsp; · &nbsp; Ajustes y primera consulta</div>
      <h2>Conecte Groq y haga una prueba</h2>
      <p class="entradilla">En Centros, vuelva a <b>Asistente IA</b> y abra <b>Ajustes</b> con el engranaje de la esquina superior derecha.</p>"""
    pagina2 += '<div class="ajustes">' + paso(4, 'Pegue la clave', """
      <p>En <b>Motor</b>, seleccione<br><b>Qwen 3.8 27B · Groq</b>.</p>
      <p>Pulse <b>Clave de Groq</b>. Pegue con <b>Ctrl&nbsp;+&nbsp;V</b> en Windows o <b>Comando&nbsp;+&nbsp;V</b> en Mac. En el celular, mantenga pulsado el campo y elija <b>Pegar</b>.</p>
      <p>Pulse <b>Guardar</b>. La clave queda en este navegador. El rótulo <b>Groq</b> indica que ya está configurada.</p>""")
    pagina2 += f'<img src="{PANEL.as_uri()}" alt="Panel de Ajustes con el campo de clave vacío y el botón Guardar"></div>'
    pagina2 += paso(5, 'Envíe una pregunta de prueba', """
      <p>Pruebe con la pregunta de abajo. Escríbala en el campo <b>Escriba su consulta</b> y pulse el avión de papel para enviarla.</p>
      <p class="ejemplo">¿Qué periodo usan Idiomas, Computación y Emprendimiento en el verano de 2027?</p>""")
    pagina2 += """
      <div class="nota resultado"><b>¿Cómo sabe si funcionó?</b> Cuando Groq responda, verá <b>En línea</b>. En versiones anteriores, <b>Online</b> indica que hay una clave guardada. Si la respuesta dice <b>Base local, sin IA</b>, se usaron solo los documentos.</div>
      <h3 class="ayuda">Si necesita ayuda</h3>
      <div class="problema"><b>Local, Offline o clave no válida</b><span>Revise el motor y pegue la clave completa. Si venció o ya no la tiene, cree otra en Groq. Use el mismo navegador y la misma dirección de Centros.</span></div>
      <div class="problema"><b>Límite de uso</b><span>Espere el tiempo indicado y vuelva a intentarlo. Mientras tanto, puede usar el modo local.</span></div>
      <div class="problema"><b>Quitar la clave</b><span>Pulse <b>Ajustes</b> y luego <b>Restablecer</b>. Esto la borra de este navegador. Para invalidarla, elimínela también en Groq.</span></div>
      <div class="nota seguridad"><b>Evite datos reales de alumnos.</b> Groq puede recibir la pregunta, fragmentos de documentos y hasta tres intercambios anteriores. Use <b>Nueva conversación</b> para borrar el contexto.</div>"""
    pagina2 += f"""<div class="fuentes">Centros &nbsp;·&nbsp; Asistente IA, Ajustes y conversaciones (ADR-021) &nbsp;·&nbsp; <a href="{GROQ}/models">Modelos de Groq</a> &nbsp;·&nbsp; <a href="{GROQ}/errors">Errores de acceso y límites</a></div></section>"""
    return pagina1 + pagina2


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--salida', type=Path, default=SALIDA)
    parser.add_argument('--png')
    args = parser.parse_args()
    render('guia_ia', construir(), CSS, '', str(args.salida),
           'Cómo activar el asistente de IA de Centros Empresariales', 'Guía de inicio con Groq y modo local')
    paginas, problemas = check_pdf(str(args.salida), png_dir=args.png, dpi=110)
    if paginas != 2 or problemas:
        raise RuntimeError('Revise la paginación y las fuentes de la guía')

# -*- coding: utf-8 -*-
"""Afiche de una hoja: los términos de Banner en el orden del flujo de los Centros Empresariales.

Uso: python3 build_afiche.py [--general] "/ruta/salida.pdf"
  sin opción: versión de Centros Empresariales (datos de Idiomas, Computación y Emprendimiento);
  --general: la misma tabla sin datos de ningún centro, para cualquier usuario de Banner.
Fuentes: TERMINOS de herramientas/diagramas/plantillas.py, glosario (references/ref-glosario.md),
centros/<centro>/datos.json y lo validado en TEST (registro C65, C91, C95, C97, C100, C101, C105, C107).
"""
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'scripts', 'pdf'))
from ficha import cabecera, ESTILO
from common import check_pdf, fmt, render, table  # noqa: E402

# Marcas de centro: fmt() escapa el HTML, así que van como marcas y se cambian por etiquetas después.
I, C, E = '[[i]]', '[[c]]', '[[e]]'
ETIQUETAS = {'[[i]]': '<span class="cx i">Idiomas</span>', '[[c]]': '<span class="cx c">Computación</span>',
             '[[e]]': '<span class="cx e">Emprendimiento</span>'}


def con_centros(texto):
    """fmt() y luego cada centro con su dato en un bloque que no se parte (la línea corta entre centros)."""
    html = fmt(texto)
    return re.sub(r'(\[\[[ice]\]\])\s*([^\[]*?)\s*(?=\[\[|$)',
                  lambda m: f'<span class="par">{ETIQUETAS[m.group(1)]} {m.group(2)}</span> ', html).rstrip()

FLUJO = [
    ('Abrir el periodo', 'Registros Académicos'),
    ('Crear el NRC', 'Jefe del centro'),
    ('Carga lectiva', 'Jefe y Vicerrectorado'),
    ('Persona y admisión', 'Asistente o especialista'),
    ('Matrícula', 'Asistente o especialista'),
    ('Asistencia y notas', 'Registros y docente'),
    ('Pase a historia', 'Registros Académicos'),
]

# (fase, [(término, significado corto, definición)]). La definición pasa por fmt(): resalta códigos y **negrita**.
TERMINOS = [
    (0, [
        ('Periodo', 'STVTERM', 'Desde 2027, año + **2** + secuencia. Verano **202721** (C238). En TEST 2026 se usó 5.'),
        ('Parte de periodo', 'STVPTRM', 'Ejemplos de TEST 2026 · ' + f'{I} I01–I12 {C} X01–X07 {E} P01–P06'),
        ('SOATERM', 'Control de periodo', 'Abre el periodo y sus partes: fechas, acceso docente y controles '
         '(**Fatal** impide matricular).'),
    ]),
    (1, [
        ('NRC', 'Número de Referencia de Curso', 'Curso programado en una parte, con horario, cupo y docente. '
         'No se dice «sección» ni «grupo».'),
        ('SSASECT', 'Programar NRC', 'Programa el NRC. Materias de TEST 2026 · '
         f'{I} ESEP {C} ESEC {E} ESGE'),
        ('Cupo', 'máximo del NRC', 'Máximo de alumnos del NRC, en SSASECT. No se dice «vacante» ni «capacidad».'),
        ('Lugares reservados', 'reserva', 'Parte del cupo del NRC apartada para un programa o criterio (SSASECT).'),
        ('Sobrepaso', 'permiso', 'Permiso para pasar un control: cruce de horario (SSASECT) o error de '
         'matrícula (permisos en SFAROVR y SFASRPO).'),
        ('Liga', 'NRC unidos', 'Une dos NRC para matricularlos juntos (SSADETL). **Inglés se programa sin liga** (C256).'),
    ]),
    (2, [
        ('SIAINST', 'Datos del docente', 'Registra al docente en el periodo: estatus, contrato (**ES** especialista, '
         '**FC** facilitador) y regla de carga.'),
        ('SIAASGN', 'Asignación del docente', 'Muestra la carga del docente: sus NRC, horas semanales y FTE (equivalente a '
         'tiempo completo).'),
        ('Carga lectiva', 'horas del docente', 'Horas del docente en sus NRC. El jefe la envía por oficio y el Vicerrectorado '
         'la aprueba con resolución.'),
    ]),
    (3, [
        ('ID', 'código de la persona', 'Código único que identifica a cada persona en Banner.'),
        ('GOAMTCH', 'Buscar persona', 'Busca a la persona para no duplicarla y, si no existe, la crea (aún es **persona**).'),
        ('SAAQUIK', 'Admisión rápida', 'Admite a la persona en el programa del centro: desde ahí es **alumno**.'),
        ('Programa', 'plan del centro', f'Programa del alumno: {I} IMEMI03 {C} CMEMC38 {E} MMEMM01'),
        ('SGASTDN', 'Registro del estudiante', 'Estatus del alumno (**AS** activo, **IS** inactivo) y sus programas (currículos).'),
        ('Alumno', 'admitido', 'Persona admitida en un programa del centro. No se dice «participante» '
         'ni «estudiante».'),
    ]),
    (4, [
        ('SFAREGS', 'Matrícula del alumno', 'Matricula al alumno en el NRC. Encabezado: periodo, ID y al final plan de '
         'estudios (no asumir 1).'),
        ('EL', 'autorizado', 'Estatus que autoriza al alumno a matricularse en el periodo (SFAREGS).'),
        ('Matrícula', 'RE', 'El alumno queda en el NRC con **RE**. No se dice «inscripción».'),
        ('Retiro', 'DD', '**DD** en SFAREGS: el alumno sale del NRC y libera el cupo.'),
        ('Retención', 'SOAHOLD', 'Bloqueo que impide la matrícula; por ejemplo, **TT** por cuota vencida.'),
        ('TSAAREV', 'Cuenta corriente', 'Muestra el cobro que generó la matrícula.'),
    ]),
    (5, [
        ('SHAEGBC', 'Calendario de notas', 'Fechas en que el docente puede registrar notas. Va **antes** que SHAGCOM.'),
        ('SHAGCOM', 'Plan de evaluación', 'Componentes de la nota del NRC y sus pesos; suman 1.'),
        ('ATTRGRD', 'Asistencia', 'Componente de asistencia del plan: peso 0, «Debe aprobar» y exige **70 %**.'),
        ('SOAATRK', 'Regla de asistencia', 'Regla de asistencia del NRC. Sin ella, «Pasar lista» no muestra el NRC.'),
        ('Autoservicio', 'portal web', 'Portal de Banner del docente y del alumno: **Pasar lista** y **Libro de calificaciones**.'),
        ('Escala', 'nota aprobatoria', f'{I} modo C: 70 de 100 {C} modo V: 11 de 20 {E} modo V: 11 de 20'),
        ('INH', 'Inhabilitado', 'Asistencia menor al 70 %: no aprueba ni da créditos, aunque el promedio apruebe.'),
        ('SFASLST', 'Lista de clase y notas', 'Nota final de cada alumno del NRC. Con libro de calificaciones, llega sola.'),
    ]),
    (6, [
        ('SHRROLL', 'Pase a historia', 'Lleva las notas a la historia académica (se ejecuta en GJAPCTL). No se dice '
         '«cierre de actas».'),
        ('CAPP', 'avance en la malla', 'Compara la historia con la malla: qué cumplió el alumno y qué le falta '
         '(SMARQCM y SMICRLT).'),
        ('Malla', 'SMAPROG', 'Requerimientos del programa que el alumno debe cumplir para aprobarlo.'),
    ]),
]

# Versión general: las filas que llevan datos de los centros se cambian por una definición sin centro.
GENERAL = {
    'Periodo': 'Identifica un tramo del año académico. Su código combina año, nivel y secuencia.',
    'Parte de periodo': 'Tramo del periodo con sus fechas y semanas; cada NRC pertenece a una parte.',
    'SSASECT': 'Crea y edita el NRC: materia, curso, horario, cupo y docente.',
    'Liga': 'Dos NRC del mismo curso que se matriculan juntos (SSADETL), por ejemplo teoría y práctica.',
    'SIAINST': 'Registra al docente en el periodo: estatus, contrato y regla de carga.',
    'Carga lectiva': 'Horas del docente en sus NRC; se revisa en SIAASGN.',
    'SAAQUIK': 'Admite a la persona en un programa: desde ahí es **alumno**.',
    'Programa': 'Plan académico al que se admite al alumno; define su malla.',
    'Alumno': 'Persona admitida en un programa. No se dice «participante» ni «estudiante».',
    'Retención': 'Bloqueo que impide la matrícula; por ejemplo, por deuda.',
    'ATTRGRD': 'Componente de asistencia del plan: peso 0 y «Debe aprobar» con la asistencia mínima.',
    'Escala': 'Modo de calificación y nota mínima aprobatoria del nivel (SHAGRDE).',
    'INH': 'Asistencia menor al mínimo: no aprueba ni da créditos, aunque el promedio apruebe.',
}

DIGA = [('participante', 'alumno'), ('sección o grupo', 'NRC'), ('inscripción', 'matrícula'),
        ('vacante', 'cupo'), ('cierre de actas', 'pase a historia')]

CSS = ESTILO + '''
.cabecera-uss { margin-bottom:7px; }
.titulo { display:flex; align-items:baseline; justify-content:space-between; margin:0 0 7px; }
.titulo h1 { font:700 17pt/1.1 'Montserrat'; color:#271b37; letter-spacing:-.025em; margin:0; }
.titulo span { font-size:8.4pt; color:var(--pd); font-weight:600; }
table.afiche { font-size:8pt; line-height:1.23; border-radius:5px; border-color:#d7cfdf; }
table.afiche td { padding:1.85px 6px; vertical-align:middle; }
table.afiche th { padding:4px 6px; font-size:7.8pt; background:#302340; }
table.afiche tr.grp td { padding:3px 6px; font-size:7.4pt; background:#eee8f6; color:#4d206f;
                         border-color:#ddd2ed; letter-spacing:.035em; }
table.afiche tr:not(.grp) td:first-child { color:#6a6275; font-size:7.5pt; text-align:center !important; }
table.afiche td:nth-child(2) b { font-size:8.2pt; font-weight:700; color:#271b37; }
table.afiche tbody tr:nth-child(even):not(.grp) td { background:#faf9fb; }
.tm { color:#544c60; font-size:7.1pt; }
.cx { display:inline-block; border-radius:3px; padding:0 4px; margin:0 1px 0 2px;
      font-size:6.9pt; font-weight:700; line-height:1.4; }
.par { white-space:nowrap; }
.cx.i { background:#f2e9f9; color:#5c2193; }
.cx.c { background:#e0f4ed; color:#095e42; }
.cx.e { background:#fef0df; color:#913c12; }
.diga { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:4px;
        margin-top:7px; padding:7px 9px; border-left:4px solid var(--g); background:var(--gl); font-size:7.5pt; }
.diga .tit { font-weight:700; color:var(--gd); text-transform:uppercase; letter-spacing:.05em; font-size:7.1pt; }
.diga s { color:#764646; text-decoration:line-through; }
.diga b { color:var(--gd); }
'''


def construir(general=False):
    filas, n = [], 0
    for fase, terminos in TERMINOS:
        nombre, quien = FLUJO[fase]
        filas.append(('grp', f'{fase + 1} · {nombre}' + ('' if general else f' — {quien}')))
        for termino, corto, definicion in terminos:
            if general:
                definicion = GENERAL.get(termino, definicion)
                corto = {'plan del centro': 'plan académico'}.get(corto, corto)
            n += 1
            filas.append([str(n), f'<b>{termino}</b> <span class="tm">({corto})</span>', con_centros(definicion)])
    tabla = table([('N.º', 5), ('Término', 25), ('Qué significa', 70)], filas, 'afiche left')
    diga = '<div class="diga"><span class="tit">Diga así</span>' + ''.join(
        f'<span><s>{mal}</s> › <b>{bien}</b></span>' for mal, bien in DIGA) + '</div>'
    cab = cabecera('Guía general' if general else 'Centros Empresariales', 'Banner  ·  Glosario de consulta')
    titulo = (f'<div class="titulo"><h1>Términos de Banner</h1>'
              f'<span>{n} términos  ·  {len(FLUJO)} etapas del proceso académico</span></div>')
    return cab + titulo + tabla + diga, n


if __name__ == '__main__':
    general = '--general' in sys.argv
    salida = [a for a in sys.argv[1:] if a != '--general'][0]
    cuerpo, n = construir(general)
    pie = 'Términos de Banner · General' if general else 'Términos de Banner · Centros Empresariales'
    titulo = 'Términos de Banner en el flujo académico' if general else 'Términos de Banner en el flujo de Centros Empresariales'
    render('afiche_terminos', cuerpo, CSS, pie, salida, titulo, f'Afiche de estudio: {n} términos en orden del flujo')
    paginas, _ = check_pdf(salida)
    if paginas and paginas != 1:
        raise RuntimeError('El glosario debe caber en una hoja A4')

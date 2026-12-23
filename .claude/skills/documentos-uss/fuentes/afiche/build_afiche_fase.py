# -*- coding: utf-8 -*-
"""Afiche A4 de una fase de la prueba de punta a punta, con los tres centros juntos.

Uso: python3 build_afiche_fase.py <fase> [--salida RUTA.pdf] [--png CARPETA]
Arquitectura: docs/presentaciones/ARQUITECTURA-PPT-PRUEBAS-DE-PUNTA-A-PUNTA.md, sección 8 (C257).
Datos: los pasos, capturas y campos salen de la prueba de punta a punta en TEST (los mismos datos.json que el PPT);
el dato de cada centro, de producción: centros/<centro>/datos.json › produccion_202721 (hoja «NRC VERANO 202721», C258).
Aquí solo van los rótulos: qué paso de cada centro corresponde a cada paso del afiche, de qué centro salen la captura
y los campos, qué dato de producción va (VAL) y los «Ojo» con su C##.
"""
import argparse
import base64
import html
import json
import os
import pathlib
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..'))
sys.path.insert(0, os.path.join(AQUI, '..', '..', 'scripts', 'pdf'))
import build_pruebas as BP  # noqa: E402
from ficha import ESTILO, cabecera
from common import PAGINAS, check_pdf, fmt, render  # noqa: E402

RAIZ = BP.RAIZ
COLOR = {'emprendimiento': '#C2501C', 'computacion': '#0E8A5F', 'idiomas': '#7030A0'}
NOMBRE = {'emprendimiento': 'Emprendimiento', 'computacion': 'Computación', 'idiomas': 'Inglés'}


DIAPOS = os.path.join(RAIZ, 'visor_instructivos/diapositivas')

# Zonas de datos personales de las capturas de TEST revisadas para el PDF público.
# Archivo: (altura para un ancho de 800 px, rectángulos en píxeles desde la esquina superior izquierda).
# No publicar una captura distinta hasta revisar sus campos.
RESERVAS = {
    '01-ssasect-crear.png': (536, []),
    '02-ssasect-horario.png': (536, []),
    '03-ssasect-docente.png': (609, [(124, 314, 56, 14), (186, 314, 150, 14)]),
    '04-siaasgn-carga.png': (609, [(20, 84, 210, 17)]),
    '05-smaarea-malla.png': (536, []),
    '08-ssasect-cupo.png': (541, []),
    '06-shagcom-formula-b.png': (419, []),
    '07-soaatrk-asistencia.png': (594, [(329, 559, 60, 14)]),
    '09-goamtch-alumno-b.png': (419, [
        (78, 94, 152, 11), (78, 107, 152, 23), (78, 149, 151, 12), (468, 122, 184, 25),
        (472, 180, 151, 13), (473, 210, 157, 11)]),
    '10-saaquik-admision-c.png': (419, [(14, 56, 189, 14)]),
    '11-sfaregs-matricula-c.png': (541, [(96, 74, 244, 15)]),
    '12-ssasect-docente-autoservicio-b.png': (541, [(110, 259, 193, 13)]),
    '09-autoservicio-asistencia.png': (620, [(638, 10, 162, 22)]),
    '14-autoservicio-notas.png': (541, []),
    '15-sfaslst-nota-final.png': (541, []),
    '12-sfaregs-baja-dd-b.png': (620, [(110, 87, 54, 15), (170, 86, 70, 17)]),
    '13-shrroll-pase-historia-b.png': (651, [(430, 417, 73, 17)]),
    '17-shacrse-historia.png': (541, [(18, 74, 244, 13)]),
}


def captura_publica(ruta):
    alto, zonas = RESERVAS[ruta.name]
    if not zonas:
        return f'<img src="{ruta.as_uri()}" alt="">'
    # El navegador imprime únicamente la copia sin datos creada por render.js.
    datos = base64.b64encode(ruta.read_bytes()).decode('ascii')
    return (f'<img data-reservas="{json.dumps(zonas)}" data-alto="{alto}" '
            f'src="data:image/png;base64,{datos}" alt="">')


def centro_datos(c):
    return BP.json.load(open(os.path.join(RAIZ, 'centros', c, 'datos.json'), encoding='utf-8'))


# El dato de cada centro sale de producción: centros/<centro>/datos.json › produccion_202721 (hoja «NRC VERANO
# 202721», C258), con su NRC base (1002, 1033 y 1004). Las capturas siguen siendo de la prueba en TEST.
def _parte(pr):
    pa = pr['parte']
    return f'{pa["codigo"]} · {pa["fechas"]} · {pa["semanas"]} semanas'


VAL = {
    'periodo': lambda c, pr: f'{pr["periodo"]} «Verano 2027», el mismo para los tres',
    'partes': lambda c, pr: {'idiomas': 'I03 e I04'}.get(c, pr['parte']['codigo']),
    'parte': lambda c, pr: _parte(pr),
    'curso': lambda c, pr: f'{pr["nrc_base"]["curso"]} «{pr["nrc_base"]["titulo"]}» · HT {pr["nrc_base"]["ht"]}',
    'nrc': lambda c, pr: (f'{pr["periodo"]} › {pr["nrc_base"]["nrc"]} · {pr["nrc_base"]["curso"]} · sección '
                          f'{pr["nrc_base"]["seccion"]} · {pr["parte"]["codigo"]}' + (' · sin liga' if c == 'idiomas' else '')),
    'horario': lambda c, pr: pr['nrc_base']['horario'] + (f' · {pr["nrc_base"]["aula"]}' if pr['nrc_base']['aula'] else ''),
    'docente': lambda c, pr: pr['docente'],
    'carga': lambda c, pr: f'HT {pr["nrc_base"]["ht"]} (horas de teoría de la hoja)',
    'malla': lambda c, pr: f'{pr["nrc_base"]["lib_area"]} › regla {pr["nrc_base"]["curso"].replace(" ", "-")}',
    'cupo': lambda c, pr: 'La hoja todavía no trae el cupo',
    'escala': lambda c, pr: f'{pr["formula"]["escala"]} · {pr["formula"]["componentes"]} · aprueba {pr["formula"]["aprobatoria"]}',
    'asistencia': lambda c, pr: (f'Regla del NRC {pr["nrc_base"]["nrc"]} en {pr["parte"]["codigo"]}'
                                 + (f' · {pr["formula"]["asistencia"].lower()}' if pr['formula'].get('asistencia') else '')),
    'alumno': lambda c, pr: 'Solo si el alumno no existe en Banner',
    'programa': lambda c, pr: f'{pr["programa"]} (departamento {pr["departamento"]})',
    'matricula': lambda c, pr: f'{pr["periodo"]} › NRC {pr["nrc_base"]["nrc"]} · RE',
    'principal': lambda c, pr: f'NRC {pr["nrc_base"]["nrc"]} · {pr["docente"][0].lower() + pr["docente"][1:]}',
    'lista': lambda c, pr: f'NRC {pr["nrc_base"]["nrc"]} · {_parte(pr)}',
    'notas': lambda c, pr: f'{pr["formula"]["componentes"]} · {pr["formula"]["escala"]}',
    'final': lambda c, pr: f'{pr["periodo"]} › NRC {pr["nrc_base"]["nrc"]} · escala {pr["formula"]["escala"]}',
    'dd': lambda c, pr: f'Mientras {pr["parte"]["codigo"]} lo permita en SFARSTS (C156)',
    'pase': lambda c, pr: f'{pr["periodo"]} · parte {pr["parte"]["codigo"]} · NRC {pr["nrc_base"]["nrc"]}',
    'historia': lambda c, pr: f'{pr["periodo"]} · {pr["nrc_base"]["curso"]} «{pr["nrc_base"]["titulo"]}»',
}


AFICHE = {
    '0': {
        'ojo_titulo': 'PUNTOS CONFIRMADOS',
        'pasos': [
            {'rot': 'Crear el código del periodo', 'pagina': 'STVTERM', 'quien': 'Registros Académicos',
             'diapo': ('1.1.1', 18), 'campos': ['Periodo (6 caracteres): 202721', 'Descripción: «Verano 2027»',
                                                'Fecha de inicio y de fin: las del periodo',
                                                'Año académico: el del periodo', 'Guardar: guardado'],
             'dato': 'periodo', 'cuando': 'Solo si no existe'},
            {'rot': 'Crear el código de la parte', 'pagina': 'STVPTRM', 'quien': 'Registros Académicos',
             'diapo': ('1.1.1', 14), 'campos': ['Código (3 caracteres): P02, X02, I03 o I04',
                                                'Descripción (30 caracteres): el nombre de la parte',
                                                'Guardar: guardado'],
             'dato': 'partes', 'cuando': 'Solo si no existe'},
            {'rot': 'Abrir la parte en el periodo', 'pagina': 'SOATERM', 'quien': 'Registros Académicos',
             'diapo': ('1.1.2', 20), 'campos': ['Periodo: 202721',
                                                'Pestaña: «Controles de inscripción de parte de periodo y web»',
                                                'Parte de periodo: P02 (Emprendimiento)',
                                                'Fecha de inicio y de fin: 03-FEB a 11-ABR-2027',
                                                'Número de semanas: 10'],
             'dato': 'parte', 'cuando': 'En cada periodo'},
            {'rot': 'Crear el curso', 'pagina': 'SCACRSE', 'quien': 'Registros Académicos',
             'diapo': ('1.1.4', 20), 'campos': ['Materia: ESGE', 'Curso: 00499', 'Periodo (desde): 202721',
                                                'Título del curso: «Emprendimiento I»',
                                                'Copiar: de un curso parecido, si lo hay',
                                                'Cursos existentes: para ver si ya está'],
             'dato': 'curso', 'cuando': 'Solo si el curso no existe'},
        ],
        'ojo': [
            '**La parte es un catálogo general:** STVPTRM tiene 69 códigos en TEST; no se crea si ya existe. En '
            'SOATERM se agregan solo las partes que va a usar el periodo (C140, C141).',
            '**El curso lo crea Registros Académicos** en SCACRSE, no el centro (C147).',
            '**El NRC toma las fechas de la parte:** por eso el periodo y la parte van antes de SSASECT (C141).',
        ],
    },
    '1': {
        'pasos': [
            ('Crear o abrir el NRC', {'emprendimiento': 1, 'computacion': 1}, 'emprendimiento', 'nrc'),
            ('Poner el horario', {'emprendimiento': 2, 'computacion': 2}, 'emprendimiento', 'horario'),
            ('Asignar el docente', {'emprendimiento': 3, 'computacion': 3}, 'computacion', 'docente'),
            ('Revisar la carga', {'emprendimiento': 4, 'computacion': 4}, 'computacion', 'carga'),
            ('El curso en la malla', {'emprendimiento': 5, 'computacion': 5}, 'emprendimiento', 'malla'),
            ('Poner el cupo', {'emprendimiento': 8}, 'emprendimiento', 'cupo'),
        ],
        'ojo': [
            '**«Closed Section»** al matricular: el NRC se creó con Máximo 0. Pon el cupo en SSASECT antes de '
            'matricular (C247).',
            '**«Conflicto de horario del instructor»:** el docente ya dicta otro NRC a esa hora en el periodo (C225).',
            '**Carga 1.000:** Banner la toma del catálogo (SCACRSE, horas TEO). Si el docente dicta 2 horas, '
            'ajústala en SIAASGN con «Sobrepasar carga de trabajo» (C226, C227).',
        ],
    },
    '2': {
        'pasos': [
            ('Cargar la fórmula de notas', {'emprendimiento': 6, 'computacion': 6}, 'emprendimiento', 'escala'),
            ('Regla de asistencia', {'emprendimiento': 7, 'computacion': 7}, 'computacion', 'asistencia'),
        ],
        'ojo': [
            '**«Debe configurar los controles del libro de calificaciones en SHAEGBC»:** el calendario de notas del '
            'periodo va antes de SHAGCOM (C91).',
            '**Primero la escala de arriba** de SHAGCOM y se guarda. Con AST_70 arriba la nota final salió APRO y no '
            '17 (C120).',
            '**Sin la regla de SOAATRK** el NRC no sale en el Autoservicio del docente para pasar lista (C101).',
        ],
    },
    '3': {
        'pasos': [
            ('Crear el alumno', {'emprendimiento': 9}, 'emprendimiento', 'alumno'),
            ('Admitirlo en el programa', {'emprendimiento': 10}, 'emprendimiento', 'programa'),
            ('Matricular en el NRC', {'emprendimiento': 11, 'computacion': 8}, 'emprendimiento', 'matricula'),
        ],
        'ojo': [
            '**Si el alumno ya existe y está admitido,** se empieza en SFAREGS: así fue en Computación (C185).',
            '**Sin el currículo de SAAQUIK,** SFAREGS no trae el plan de estudios del centro (C246).',
            '**SFAREGS matricula; SFAREGQ solo consulta** (C220). Sin cupo sale «Closed Section» (C247).',
        ],
    },
    '4': {
        'pasos': [
            ('Docente principal', {'emprendimiento': 12}, 'emprendimiento', 'principal'),
            ('Pasar lista', {'emprendimiento': 13, 'computacion': 9}, 'computacion', 'lista'),
            ('Ingresar las notas', {'emprendimiento': 14, 'computacion': 10}, 'emprendimiento', 'notas'),
        ],
        'ojo': [
            '**El docente del Autoservicio tiene que ser el principal:** como secundario ve los componentes «sólo de '
            'lectura» y no puede poner notas (C250).',
            '**La asistencia pasa al libro solo si la fórmula tiene ATTRGRD:** en Computación sí; en Emprendimiento I '
            'no, y eso no impide poner las notas (C251).',
            '**Con libro de calificaciones** la final no se escribe a mano: pasa sola a la lista de clase (C187).',
        ],
    },
    '5': {
        'pasos': [
            ('Revisar la nota final', {'emprendimiento': 15, 'computacion': 11}, 'emprendimiento', 'final'),
            ('Dar de baja (DD) antes del pase', {'computacion': 12}, 'computacion', 'dd'),
            ('Pase a historia', {'emprendimiento': 16, 'computacion': 13}, 'computacion', 'pase'),
            ('Nota en la historia', {'emprendimiento': 17, 'computacion': 14}, 'emprendimiento', 'historia'),
        ],
        'ojo': [
            '**SHRROLL primero en modo A** (no graba) y se lee el reporte; solo si sale bien, en modo U (C121, C190).',
            '**Una corrección después del pase** se hace en SHATCKN, con el modo de calificar válido para la nota '
            '(C124).',
            '**Quien no va a pasar a la historia** se da de baja con DD en SFAREGS antes del pase (C189).',
        ],
    },
}


# Campo y valor de cada paso del afiche: (n, campo, valor). n es la fila de la prueba, el mismo número del cuadro en la
# captura; None si el campo no está numerado en ella. Valor de producción 202721 con el NRC base del centro de la
# captura (hoja del 04/12/2026, C258); lo propio de la configuración (SCH, OPLMS, VIG_11, PERS_NATU…) viene de la
# prueba en TEST. Nada de IDs, usuarios ni fechas de TEST: se dice qué va («ID del alumno», «su usuario»).
CAMPOS = {
    ('emprendimiento', 1): [
        (1, 'Periodo', '202721'), (2, 'NRC', '1002'), (3, 'Materia y curso', 'ESGE 00499 «Emprendimiento I»'),
        (4, 'Sección', 'E'), (5, 'Campus · estatus', 'SCH Sede Chiclayo · A Activo'),
        (6, 'Tipo de horario · método', 'TEO Teórico · VIRT Virtual'),
        (7, 'Socio de integración', 'OPLMS (Moodle)'), (8, 'Modo de calificar', 'V Vigesimal Estándar'),
        (9, 'Parte de periodo', 'P02 · 03-FEB a 11-ABR-2027 · 10 semanas'), (10, 'Horas crédito · cobro', '4 · 1')],
    ('emprendimiento', 2): [
        (1, 'Pestaña', 'Instructor y horas de reunión › Fechas de reunión'), (2, 'Tipo de reunión', 'CLAS Clase'),
        (3, 'Fecha de inicio · fin', '03-FEB · 11-ABR-2027 (las de la parte)'), (4, 'Días', 'Lunes y jueves'),
        (5, 'Hora de inicio · fin', '1530 · 1730'), (6, 'Indicador de sesión', '01'),
        (7, 'Edificio · salón', 'SAUVIR · SALA-VIRT'), (8, 'Tipo de horario', 'TEO'),
        (9, 'Sobrepaso · créditos de sesión', 'O · 4')],
    ('computacion', 3): [
        (1, 'Bloque', 'Instructor, sesión 01'), (2, 'ID', 'ID del docente'), (3, 'Nombre', 'lo trae Banner con el ID'),
        (4, 'Carga de trabajo educativo', '1.000'), (5, 'Porcentaje de responsabilidad', '100'),
        (6, 'Indicador de principal', 'marcado'), (7, 'Indicador de sobrepaso', 'sin marcar'),
        (8, 'Porcentaje de sesión', '100'), (9, 'Guardar', '«Saved successfully»')],
    ('computacion', 4): [
        (1, 'ID', 'ID del docente'), (2, 'Periodo', '202721'), (3, 'Asignaciones', 'una por página'),
        (4, 'NRC · sesión · principal', '1033 · 01 · marcado'), (5, 'Carga · responsabilidad', '1.000 · 100 %'),
        (6, 'Contacto semanal · total', 'los calcula Banner del horario'),
        (7, 'Alerta', '«Reglas activas de carga… no definidas»: no impide guardar'),
        (8, 'Resumen de la carga', 'horas crédito, carga educativa y contacto del periodo')],
    ('emprendimiento', 5): [
        (1, 'Área · periodo', 'MM01-01 «Ciclo I» · 202721'), (2, 'Versión · estatus · anexo', 'Activo · por Curso'),
        (3, 'Total requerido', '4.000 créditos · 1 curso'), (4, 'Regla', 'ESGE-00499 «Emprendimiento I»'),
        (5, 'Condición 1', 'materia ESGE · curso 00499 · usar catálogo')],
    ('emprendimiento', 8): [
        (1, 'Periodo · NRC', '202721 · 1002'), (2, 'Pestaña', 'Información de ingreso de sección'),
        (3, 'Máximo', '0 › el cupo del NRC'), (4, 'Proyectado', 'el mismo cupo'),
        (5, 'Restante', 'lo calcula Banner'), (6, 'Guardar', 'guardado')],
    ('emprendimiento', 6): [
        (1, 'Periodo · NRC', '202721 · 1002'),
        (2, 'Aviso al entrar', '«*ERROR* Ingresar la escala…»: es normal'),
        (3, 'Escala de calificación (arriba)', 'VIG_11 «Vigesimal 0-20 aprueba 11»'),
        (4, 'Componente 1', '1_PC · Promedio de Cuestionarios · 0.15'),
        (5, 'Componente 2', '2_PSS · Particip. Sesiones Sincrónicas · 0.10'),
        (6, 'Componente 3', '3_PTS · Particip. Talleres y Webinars · 0.10'),
        (7, 'Componente 4', '4_FE · Formato Empatizar · 0.15'),
        (8, 'Componente 5', '5_PY · Proyecto Idea de Negocio · 0.50'),
        (9, 'Calificadas de', '20.00 en los cinco'), (10, 'Incluir · escala del componente', 'FINAL · VIG_11'),
        (11, 'Nota aprobatoria', '55.00 (11 de 20)'), (12, 'Guardar', 'peso final 1.00')],
    ('computacion', 7): [
        (1, 'Periodo', '202721'), (2, 'Fila nueva', '+ del bloque'), (3, 'Parte de periodo', 'X02'),
        (4, 'Materia · curso', 'ESEP · 02492'), (5, 'NRC', '1033'), (6, 'Desplegar clase', 'marcado'),
        (7, 'Unidad de control', 'Presente/Ausente'), (8, 'Control de asistencia a clases', 'marcado'),
        (9, 'Fecha de inicio y de fin', '01-FEB a 27-MAR-2027'), (10, 'Número de código de regla', '3'),
        (11, 'Guardar', '«Saved successfully»')],
    ('emprendimiento', 9): [
        (1, 'Página', 'SPAIDEN › + (ID nuevo) abre GOAMTCH'), (2, 'ID', 'GENERATED'),
        (3, 'Origen de coincidencia', 'PERS_NATU «Persona Natural»'), (4, 'Apellidos', 'los del DNI'),
        (5, 'Nombres', 'los del DNI'), (6, 'Dirección', 'PP «Dirección principal»'), (7, 'País', '9233 «Perú»'),
        (8, 'NSS/NIT · nacimiento', 'DNI · fecha de nacimiento'), (10, 'Teléfono · correo', 'MOV · PER1'),
        (11, 'Marcar-Duplicar', '«¿crear nuevas?» › SÍ, si no hay coincidencias'),
        (12, 'ID generado', 'lo da Banner')],
    ('emprendimiento', 10): [
        (1, 'ID', 'ID del alumno'), (2, 'Periodo', '202721'), (3, 'Nivel', 'M'),
        (4, 'Tipo de alumno', 'I «Ingresante»'), (5, 'Estatus · residencia', 'AS «Activo» · R «Residente»'),
        (6, 'Programa (prioridad 1)', 'MMEMM01'),
        (7, 'Nivel · campus · escuela', 'M · SCH · EM Centros Empresariales'),
        (8, 'Campo de estudio', 'MAJOR · ACEM «Acreditación en Emprendimiento»'),
        (9, 'Departamento', 'EMEM'), (10, 'Guardar', 'guardado')],
    ('emprendimiento', 11): [
        (1, 'SOADEST (antes)', 'DATABASE en los 5 campos'), (2, 'Periodo · ID', '202721 · ID del alumno'),
        (3, 'Plan de estudios', '1'), (4, 'Plan de ingreso', 'plan 1 · EL «Inscripción Autorizada»'),
        (5, 'Guardar el plan', '«Saved successfully»'), (6, 'NRC', '1002 › Tab'),
        (7, '«Closed Section»', 'sin cupo: error fatal'), (8, 'Guardar', '«Estimación de cuota procesada»'),
        (9, 'Imprimir cobro', 'sin marcar'), (10, 'Comprobar', '1002 · ESGE 00499 · E · RE')],
    ('emprendimiento', 12): [
        (1, 'Bloque Instructor', 'el principal de hoy · 100 %'), (2, 'Fila nueva', '+ › ID del docente que califica'),
        (3, 'Indicador de sobrepaso', 'marcado'), (4, 'Guardar', '«Saved successfully»'),
        (5, 'Indicador de principal', 'se quita al anterior y se marca al nuevo'),
        (6, 'Guardar', 'la alerta del 100 % no impide guardar'), (7, 'Por qué', 'solo el principal pone notas')],
    ('computacion', 9): [
        (1, 'Entrada', 'Autoservicio del docente › Asistencia'),
        (2, 'Mis cursos', '1033 «Ofimática Word 365» · sesión 01'),
        (3, 'Pasar lista', 'los alumnos del NRC, una columna por sesión'), (4, 'Marcar', 'Presente o Ausente'),
        (5, 'Asistencia', '% por alumno (aprueba con 80 %)'),
        (6, 'Clase › menú', 'Actualizar el total de horas'),
        (7, 'Confirmación', 'actualizar el libro con el % de asistencia'),
        (8, 'Libro › Componentes', 'ATTRGRD, si la fórmula lo tiene (C251)'),
        (9, 'ATTRGRD › Lista de alumnos', 'puntaje de 100 · APRO')],
    ('emprendimiento', 14): [
        (1, 'Entrada', 'Autoservicio › Libro de calificaciones'),
        (2, 'Detalle del curso', 'principal y secundario del 1002'),
        (3, 'Componentes', '1_PC 0.15 · 2_PSS 0.1 · 3_PTS 0.1 · 4_FE 0.15 · 5_PY 0.5 · VIG_11'),
        (4, 'Docente secundario', '«sólo de lectura»'), (5, 'Puntaje', 'de 0 a 20 en cada componente'),
        (6, 'Guardar', '«Se guardó con éxito»'), (7, 'Los demás componentes', 'igual'),
        (8, 'Calificaciones compuestas', '% y nota final (Composite Calculation)'),
        (9, 'Calificaciones finales', 'estado del NRC')],
    ('emprendimiento', 15): [
        (1, 'Periodo · NRC', '202721 · 1002 › Ir'), (2, 'Aviso', '«Ya existen componentes calificables…»'),
        (3, 'Lista de clase', 'ID del alumno · RE · nota final · modo V')],
    ('computacion', 12): [
        (1, 'Decisión', 'el alumno sin notas se da de baja con DD'),
        (2, 'SOADEST', 'DATABASE en los cinco campos, sin guardar'),
        (3, 'Periodo · ID', '202721 · ID del alumno › Ir'), (4, 'Cursos del alumno', '1033 (ESEP 02492, X02)'),
        (5, 'Foco', 'Bajar hasta «Información de curso» › Estatus'), (6, 'Estatus del NRC', 'RE › DD › Tab'),
        (7, 'Guardar', '«Estimación de cuota procesada»'), (8, 'Comprobar (Ir otra vez)', 'DD · 0.000 horas'),
        (9, 'Total de ingreso', 'cuotas y horas recalculadas')],
    ('computacion', 13): [
        (1, 'Página', 'GJAPCTL › proceso SHRROLL › Ir'), (2, '01 Periodo', '202721'),
        (2, '04 Parte de periodo', '% (todas)'), (2, '05 NRC', '1033'), (3, '06 Usuario', 'su usuario de Banner'),
        (3, '07 Modo', 'A (auditar) primero; U (actualizar) después'), (3, '08 Impresión', 'A'),
        (4, '09 Periodo de calificaciones', '202721'), (4, '10 Título largo', 'N'),
        (5, 'Envío', 'Enviar · «Guardar parámetros como» sin marcar'),
        (7, 'Reporte', 'GJIREVO › SHRROLL › n.º de job › .lis › Ir: «Rolled to Academic History»')],
    ('emprendimiento', 17): [
        (1, 'ID · periodo', 'ID del alumno · 202721 › Ir'),
        (2, 'Curso', '202721 · P02 · SCH · M · 1002 · ESGE 00499 · E'),
        (3, 'Nota', '4.000 horas · nota final · modo V · Emprendimiento I')],
}

CSS = ESTILO + '''
.tit { margin:0; font:700 18pt/1.15 'Montserrat',sans-serif; letter-spacing:-.025em; color:#241837; }
.tit span { color:var(--pd); }
.logro { font-size:10pt; color:#423851; margin:3px 0 8px; }
.franja { display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:4px; margin-bottom:10px; }
.franja div { color:#514961; background:#f2f0f5; border-top:3px solid #d8d3df; padding:5px 6px;
              font-weight:600; font-size:7.3pt; line-height:1.2; }
.franja div.hoy { background:var(--pd); border-color:var(--lime); color:#fff; }
.pasos { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }
.paso { border:1px solid #d6cee2; border-radius:7px; padding:8px 9px; break-inside:avoid; display:flex;
        flex-direction:column; }
.ph { display:flex; align-items:flex-start; gap:7px; }
.ph .n { flex:none; width:24px; height:24px; border-radius:5px; background:var(--pd); color:white;
         font:700 11pt/24px 'Montserrat',sans-serif; text-align:center; }
.ph > div { min-width:0; }
.ph .rot { font-weight:700; font-size:10.5pt; line-height:1.2; color:#241837; }
.ph .pg { display:block; padding:0; background:none; border:0; white-space:normal; font-size:7.8pt;
          color:#4c445b; font-weight:500; letter-spacing:0; line-height:1.2; }
.ph .pg b { color:var(--pd); font-weight:700; }
.ph .q { color:#544165; font-size:7pt; font-weight:600; line-height:1.25; }
.cuerpo { display:flex; flex-direction:column; gap:6px; margin:6px 0; }
.cuerpo img { width:100%; height:41mm; object-fit:contain; border:1px solid #e0dde7; border-radius:3px; }
.campos { flex:1; margin:0; padding:0; list-style:none; columns:2; column-gap:12px; font-size:7.35pt; line-height:1.3; }
.campos li { position:relative; padding-left:15px; margin:0 0 2px; break-inside:avoid; }
.campos li b { font-weight:600; color:#45245f; }
.campos li::before { content:attr(data-n); position:absolute; left:0; top:.5px; width:12px; height:12px;
                     border-radius:50%; background:var(--p); color:#fff; font:700 6.5pt/12px 'InterStatic';
                     text-align:center; }
.campos li.sin::before { content:''; width:4px; height:4px; top:4px; left:4px; background:var(--p); }
.centros { margin-top:auto; border-top:1px solid var(--line); padding-top:4px; font-size:7.4pt; line-height:1.32; }
.centros div { display:flex; gap:6px; align-items:baseline; padding:1px 0; }
.cx { flex:none; width:87px; border-left:3px solid var(--centro); padding-left:5px;
      color:color-mix(in srgb,var(--centro) 80%,black); font-weight:700; font-size:6.9pt; }
.centros .no { color:#504b5e; }
.ojo { margin-top:10px; border-left:4px solid #ce8506; background:#fff7e6; padding:8px 12px; }
.ojo .t { font-size:8.4pt; font-weight:700; color:#754806; margin-bottom:3px; letter-spacing:.04em; }
.ojo ul { margin:0; padding-left:14px; font-size:8pt; line-height:1.4; }
.ojo li::marker { color:#9c6100; }
.pasos.n2 { grid-template-columns:1fr; }
.pasos.n2 .cuerpo, .pasos.n3 .paso:last-child .cuerpo { flex-direction:row; gap:12px; }
.pasos.n2 .cuerpo img { width:65%; height:auto; max-height:68mm; align-self:flex-start; }
.pasos.n2 .campos { columns:1; font-size:8.4pt; }
.pasos.n3 .paso:last-child { grid-column:span 2; }
.pasos.n3 .cuerpo img { height:48mm; }
.pasos.n3 .paso:last-child .cuerpo img { width:56%; height:auto; max-height:56mm; align-self:flex-start; }
.pasos.n3 .campos { font-size:7.9pt; }
.pasos.n6 { grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px; }
.pasos.n6 .cuerpo img { height:27mm; }
.pasos.n6 .campos { columns:1; line-height:1.23; }
.pasos.n6 .paso { padding:7px; }
.pasos.n6 .cx { width:79px; font-size:6.5pt; }
.pasos.n6 .centros { font-size:7pt; }
.fuente { margin-top:6px; font-size:7.1pt; color:#514961; }
'''


def _li(n, x):
    """«Campo: valor», con el número del cuadro de la captura si lo tiene."""
    campo, _, valor = x.partition(': ')
    cuerpo = f'<b>{html.escape(campo)}:</b> {html.escape(valor)}' if valor else html.escape(campo)
    return f'<li class="{"" if n else "sin"}"{f" data-n={n}" if n else ""}>{cuerpo}</li>'


def cargar_centro(c):
    d, e, carpeta = BP.cargar(c)
    return {p['n']: p for p in e['pasos']}, carpeta, e


def construir(fase):
    num, nom, logro = next(f for f in BP.FASES if f[0] == fase)
    cfg = AFICHE[fase]
    datos = {c: cargar_centro(c) for c in ('emprendimiento', 'computacion')}
    prod = {c: centro_datos(c)['produccion_202721'] for c in ('emprendimiento', 'computacion', 'idiomas')}
    franja = ''.join(f'<div class="{"hoy" if f[0] == fase else ""}">{f[0]} · {html.escape(f[1])}</div>'
                     for f in BP.FASES)
    tarjetas, citas = [], []
    for k, paso in enumerate(cfg['pasos'], 1):
        if isinstance(paso, dict):                   # sin prueba: diapositiva del instructivo
            rot, pg = paso['rot'], paso['pagina']
            inst, diap = paso['diapo']
            carpeta_i = next(x for x in os.listdir(DIAPOS) if x.startswith(inst + '_'))
            diapositiva = pathlib.Path(DIAPOS, carpeta_i, f'{diap:03d}.webp')
            img = f'<img src="{diapositiva.as_uri()}" alt="">'
            campos = [(None, x) for x in paso['campos']]
            quien = [paso['quien'] + ' · ' + paso['cuando'].lower()]
            dato = paso['dato']
            citas.append(f'Instructivo {inst}, diap. {diap}')
        else:
            rot, por_centro, fuente, dato = paso
            pasos, carpeta, _ = datos[fuente]
            p = pasos[por_centro[fuente]]
            cap = p['capturas'][BP.elegir(p, carpeta, 1)[0]]
            img = captura_publica(pathlib.Path(BP.ruta(carpeta, cap['archivo'])))
            # los campos que la captura marca, con el número de su cuadro (C87: orden de la pantalla)
            marcados = {q['n'] for q in cap.get('cuadros', [])}
            campos = [(n if n in marcados else None, f'{x}: {v}') for n, x, v in CAMPOS[(fuente, por_centro[fuente])]]
            pg = p['codigo']
            quien = sorted({datos[c][0][n]['quien'] for c, n in por_centro.items()})
            for c, n in por_centro.items():
                citas.append(datos[c][0][n]['cita'])
        sig = PAGINAS.get(pg) or BP.significado(pg) or ''
        filas = [(c, VAL[dato](c, prod[c])) for c in ('emprendimiento', 'computacion', 'idiomas')]
        filas = [(c, v.replace(' ✓', ' (listo)').replace('✓', '(listo)')) for c, v in filas]   # Inter no tiene ✓
        centros = ''.join(
            f'<div><span class="cx" style="--centro:{COLOR[c]}">{NOMBRE[c]}</span>'
            f'<span class="{"no" if v.startswith(("La hoja", "Sin docente", "Solo si")) else ""}">{html.escape(v)}</span></div>'
            for c, v in filas)
        tarjetas.append(
            f'<div class="paso"><div class="ph"><span class="n">{k}</span><div><div class="rot">{html.escape(rot)}</div>'
            f'<div class="pg"><b>{pg}</b>{" (" + html.escape(sig) + ")" if sig and sig.lower() != pg.lower() else ""}'
            f'</div><span class="q">{html.escape(" · ".join(quien))}</span></div></div>'
            f'<div class="cuerpo">{img}<ol class="campos">'
            + ''.join(_li(n, x) for n, x in campos) +
            f'</ol></div><div class="centros">{centros}</div></div>')
    ojo = f'<div class="ojo"><div class="t">{cfg.get("ojo_titulo", "PUNTOS CLAVE DE LA PRUEBA EN TEST")}</div><ul>' + ''.join(
        f'<li>{fmt(x)}</li>' for x in cfg['ojo']) + '</ul></div>'
    instructivos = sorted({m for c in citas for m in BP.re.findall(r'(?:Instructivo |· )(\d+\.\d+(?:\.\d+)?)', c)},
                          key=lambda v: [int(x) for x in v.split('.')])
    hoja = 'Producción 202721: hoja «NRC VERANO 202721 CENTROS EMPRESARIALES» del 04/12/2026 (C258).'
    if fase == '0':
        fuente = 'Capturas de Ellucian · ' + ' · '.join(citas) + '. ' + hoja
    else:
        fuente = ('Capturas y configuración de TEST. Los números siguen los cuadros de la pantalla (C87). Valores del NRC base por centro. ' + hoja
                  + ' Instructivos de Ellucian · ' + ', '.join(instructivos) + '.')
    cab = cabecera('Centros Empresariales  /  Verano 2027', f'Banner  ·  Fase {num} de la prueba de punta a punta')
    cuerpo = (cab + f'<div class="tit"><span>FASE {num}</span> · {html.escape(nom.upper())}</div>'
              f'<div class="logro">{html.escape(logro)}.</div><div class="franja">{franja}</div>'
              f'<div class="pasos n{len(tarjetas)}">{"".join(tarjetas)}</div>{ojo}<div class="fuente">{html.escape(fuente)}</div>')
    return cuerpo, nom


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('fase', choices=sorted(AFICHE))
    ap.add_argument('--salida')
    ap.add_argument('--png')
    a = ap.parse_args()
    cuerpo, nom = construir(a.fase)
    salida = a.salida or os.path.join(
        RAIZ, 'docs/afiches', f'FASE {a.fase} - {nom.upper()} - AFICHE - CENTROS EMPRESARIALES.pdf')
    import fitz
    for zoom in (1, .96, .92, .88, .84, .8):          # el afiche va en una sola página: achica las tarjetas si no entra
        render(f'afiche_fase_{a.fase}', cuerpo, CSS + f'.pasos {{ zoom: {zoom}; }}',
               f'Fase {a.fase} · {nom} · Centros Empresariales', salida,
               f'Fase {a.fase}: {nom}', 'Afiche de la prueba de punta a punta, tres centros')
        with fitz.open(salida) as pdf:
            if len(pdf) == 1:
                # Reservar aire sobre la línea del pie fijo, también si crece la fuente.
                lineas = [l for b in pdf[0].get_text('dict', flags=0)['blocks'] for l in b['lines']]
                if max(l['bbox'][3] for l in lineas if l['bbox'][1] < 812) < 801:
                    break
    else:
        raise RuntimeError('La fase no cabe en una hoja A4')
    check_pdf(salida, png_dir=a.png, dpi=130)
    print(salida)

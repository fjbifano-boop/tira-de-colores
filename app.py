"""LIM La tira de colores - v1.1 (Streamlit).

Herramienta de exploración matemática para estudiantes de primaria avanzada y
secundaria inicial, con orientaciones para docentes.
"""

from __future__ import annotations

import html
import os

import streamlit as st

from lim_math import (
    COLOR_HEX,
    PALETAS,
    check_interval,
    color_at,
    expression_positions,
    expression_values,
    is_counterexample,
    parse_positions,
    validate_palette,
)


st.set_page_config(page_title='LIM · La tira de colores', page_icon='🟩', layout='wide')


def draw_strip(start: int, end: int, palette: tuple[str, ...],
               hidden: set[int] | None = None,
               mark_a: set[int] | None = None,
               mark_b: set[int] | None = None) -> None:
    """Muestra celdas numeradas y accesibles por nombre de color."""
    hidden = hidden or set()
    mark_a = mark_a or set()
    mark_b = mark_b or set()
    tiles = []
    for index in range(start, end + 1):
        name = color_at(index, palette)
        unrevealed = index in hidden
        fill = '#E5E7EB' if unrevealed else COLOR_HEX[name]
        fg = '#FFFFFF' if name == 'Negro' and not unrevealed else '#1F2937'
        label = '?' if unrevealed else name
        badges = ('A' if index in mark_a else '') + ('B' if index in mark_b else '')
        marker = f'<span class="math-marker">{badges}</span>' if badges else '<span class="math-marker">&nbsp;</span>'
        tiles.append(
            f'<div class="math-tile" style="background:{fill};color:{fg}" '
            f'aria-label="Casillero {index}, {html.escape(label)}">'
            f'<span class="tile-number">{index}</span>'
            f'<span class="tile-color">{html.escape(label)}</span>{marker}</div>'
        )
    st.markdown('<div class="strip">' + ''.join(tiles) + '</div>', unsafe_allow_html=True)


def page_header():
    st.markdown(
        '''<style>
        .block-container {max-width: 1100px; padding-top: 1.8rem;}
        .strip {display:grid;grid-template-columns:repeat(auto-fill,minmax(74px,1fr));
                gap:5px;margin:10px 0 22px 0;}
        .math-tile {min-height:76px;border:1px solid rgba(0,0,0,.20);border-radius:7px;
                    display:flex;flex-direction:column;align-items:center;justify-content:space-around;
                    padding:5px 3px;text-align:center;}
        .tile-number {font-size:1.1rem;font-weight:600;}
        .tile-color {font-size:.69rem;line-height:1.1;}
        .math-marker {font-size:.67rem;letter-spacing:.1rem;font-weight:700;min-height:12px;}
        .small-intro {font-size:1.04rem;color:#475467;max-width:890px;}
        </style>''',
        unsafe_allow_html=True,
    )
    st.title('LIM · La tira de colores')
    st.markdown(
        '<p class="small-intro">Explorar regularidades, anticipar resultados y construir '
        'justificaciones a partir de los números.</p>', unsafe_allow_html=True
    )


def reset_prediction() -> None:
    """Descarta el resultado y las respuestas de la predicción anterior."""
    for key in ('prediction', 'prediction_color', 'prediction_reason'):
        st.session_state.pop(key, None)


def explore_tab() -> tuple[str, ...] | None:
    st.subheader('1 · Explorar una tira')
    st.write('Elegí cuántos colores tiene la tira y en qué orden se repiten. El casillero 0 es el primero del período.')
    period = st.select_slider('Cantidad de colores distintos', options=[3, 4, 5, 6], value=4)
    options = list(COLOR_HEX)
    columns = st.columns(period)
    picked = []
    for i, column in enumerate(columns):
        default = PALETAS[period][i]
        with column:
            picked.append(st.selectbox(f'Lugar {i}', options, index=options.index(default), key=f'place_{period}_{i}'))
    try:
        palette = validate_palette(picked)
    except ValueError:
        reset_prediction()
        st.session_state.pop('prediction_config', None)
        st.error('Los colores del período deben ser todos distintos. Cambiá las opciones repetidas para continuar.')
        return None

    st.caption('Los colores y sus nombres aparecen juntos, para no depender únicamente de la percepción del color.')
    draw_strip(0, 11, palette)
    st.markdown('**Un casillero lejano**')
    # Fuera del formulario: cambiar de casillero oculta inmediatamente
    # cualquier resultado anterior, sin necesidad de enviar una respuesta.
    target = int(st.number_input('¿Qué casillero querés investigar?', min_value=15,
                                 max_value=1_000_000, value=2815, step=1,
                                 key='prediction_target'))
    cfg = (target, tuple(palette))
    if st.session_state.get('prediction_config') != cfg:
        reset_prediction()
        st.session_state['prediction_config'] = cfg

    feedback = st.session_state.get('prediction')
    if feedback is None:
        st.caption('Observá el tramo inicial de la tira y anticipá el color del casillero elegido.')
        # No dibujar los casilleros vecinos antes de verificar: permitirían
        # resolver la tarea por lectura local de la tira.
        draw_strip(target, target, palette, hidden={target})
        with st.form('prediction_form'):
            prediction = st.selectbox('¿De qué color pensás que es?', palette,
                                      index=None, placeholder='Elegí un color',
                                      key='prediction_color')
            reason = st.text_area('¿Cómo lo anticipaste? Explicá tu procedimiento.',
                                  max_chars=700, height=100, key='prediction_reason')
            submitted = st.form_submit_button('Comprobar mi predicción')
        if submitted:
            if prediction is None:
                st.warning('Elegí un color antes de comprobar tu predicción.')
            elif not reason.strip():
                st.warning('Escribí cómo llegaste a tu predicción antes de comprobarla.')
            else:
                st.session_state['prediction'] = (target, tuple(palette), prediction, reason.strip())
                st.rerun()
        st.caption('El color y los casilleros vecinos se revelarán después de enviar tu predicción y su justificación.')
    else:
        true_color = color_at(target, palette)
        st.markdown('**Verificación de la predicción**')
        st.write(f'Tu predicción: {feedback[2].lower()}.')
        st.write('Tu explicación:', feedback[3])
        draw_strip(target - 3, target + 3, palette)
        if feedback[2] == true_color:
            st.success(f'El casillero {target} es {true_color.lower()}. Tu predicción coincide.')
        else:
            st.info(f'El casillero {target} es {true_color.lower()}. ¿Qué revisarías de tu procedimiento?')
        st.write('¿Por qué tu procedimiento serviría también para otros casilleros?')
        st.button('Iniciar otra predicción', key='prediction_restart', on_click=reset_prediction)
        st.caption('También podés cambiar el número del casillero para iniciar una nueva predicción.')
    return palette


def intervals_tab(palette: tuple[str, ...] | None) -> None:
    st.subheader('2 · Encontrar todos los casos')
    st.write('El desafío es identificar **todos** los casilleros de un color en un intervalo, y poder explicar por qué no falta ninguno.')
    if palette is None:
        st.warning('Primero elegí colores distintos en la pestaña «Explorar una tira».')
        return
    c1, c2, c3 = st.columns([1, 1, 1])
    with c1:
        start = int(st.number_input('Desde', min_value=0, max_value=999_999, value=59, key='interval_start'))
    with c2:
        end = int(st.number_input('Hasta', min_value=0, max_value=1_000_000, value=79, key='interval_end'))
    with c3:
        goal = st.selectbox('Color buscado', palette, key='interval_color')
    if end < start:
        st.error('El extremo final debe ser mayor o igual que el inicial.')
        return
    if end - start > 2_000:
        st.warning('Elegí un intervalo de hasta 2.000 posiciones para esta versión del LIM.')
        return
    with st.form('interval_answer_form'):
        attempt_raw = st.text_input('Escribí los casilleros que encontraste',
                                    placeholder='Ejemplo de formato: 12, 16, 20')
        proof = st.text_area('¿Cómo asegurás que tu lista es completa?', max_chars=900, height=100)
        checked = st.form_submit_button('Comprobar la lista')
    cfg = (start, end, goal, tuple(palette))
    if checked:
        try:
            values = parse_positions(attempt_raw)
            result = check_interval(start, end, palette, goal, values)
            st.session_state['interval_feedback'] = (cfg, result, proof)
        except ValueError as exc:
            st.error(str(exc))
            st.session_state.pop('interval_feedback', None)
    feedback = st.session_state.get('interval_feedback')
    if feedback and feedback[0] == cfg:
        result = feedback[1]
        if result.correct:
            st.success(f'La lista es correcta y completa: encontraste los {result.expected_count} casilleros.')
        else:
            st.warning('La lista todavía no es correcta y completa.')
            if result.extra:
                sample = ', '.join(map(str, result.extra[:20]))
                st.write(f'Casilleros que no cumplen la condición ({len(result.extra)}): {sample}' +
                         ('…' if len(result.extra) > 20 else ''))
            if result.missing:
                sample = ', '.join(map(str, result.missing[:20]))
                st.write(f'Casilleros que faltan ({len(result.missing)}): {sample}' +
                         ('…' if len(result.missing) > 20 else ''))
        st.info('Que la lista sea correcta no reemplaza una explicación sobre por qué están todos los casos.')
    if st.checkbox('Mostrar la tira de este intervalo para explorar', value=False, key='show_interval'):
        to_show = min(end, start + 39)
        draw_strip(start, to_show, palette)
        if to_show < end:
            st.caption('Se muestran las primeras 40 posiciones del intervalo para mantener legible la tira.')
    st.markdown('**Para seguir pensando**: ¿cómo encontrarías directamente el primer y el último casillero buscados?')


def families_tab() -> None:
    st.subheader('3 · Familias de números')
    st.write('En esta sección se trabaja con una **tira fija de cinco colores**. Las letras permiten producir ejemplos y describir familias de posiciones.')
    palette = PALETAS[5]
    draw_strip(0, 9, palette)
    st.caption('En toda la exploración, n puede valer 0, 1, 2, 3, …')
    compare = st.radio('Qué expresiones querés comparar',
                       ['5n + 4 frente a 10n + 4', 'Elegir otras dos expresiones'], horizontal=True)
    if compare.startswith('5n'):
        a1, b1, a2, b2 = 5, 4, 10, 4
    else:
        columns = st.columns(4)
        a1 = int(columns[0].number_input('a para A: an + b', min_value=1, max_value=30, value=5))
        b1 = int(columns[1].number_input('b para A', min_value=0, max_value=60, value=4))
        a2 = int(columns[2].number_input('a para B: an + b', min_value=1, max_value=30, value=10))
        b2 = int(columns[3].number_input('b para B', min_value=0, max_value=60, value=4))
    max_n = st.slider('Generar valores para n = 0, 1, …', min_value=2, max_value=15, value=6)
    values_a = expression_values(a1, b1, max_n)
    values_b = expression_values(a2, b2, max_n)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f'**Familia A: {a1}n + {b1}**')
        st.write(', '.join(map(str, values_a)))
    with c2:
        st.markdown(f'**Familia B: {a2}n + {b2}**')
        st.write(', '.join(map(str, values_b)))
    last_visible = st.slider('Hasta qué casillero mostrar la tira', min_value=20, max_value=100,
                             value=50, step=10)
    marks_a = set(expression_positions(a1, b1, last_visible))
    marks_b = set(expression_positions(a2, b2, last_visible))
    st.caption('A y B señalan los casilleros generados por cada expresión dentro del tramo visible.')
    draw_strip(0, last_visible, palette, mark_a=marks_a, mark_b=marks_b)
    st.markdown('**Preguntas para investigar**')
    st.markdown('''
    - ¿Las dos expresiones señalan siempre casilleros del mismo color?
    - ¿Describen exactamente las mismas posiciones?
    - ¿Qué diferencia hay entre producir ejemplos de cierto color y describir **todos** los casilleros de ese color?
    - ¿Cómo justificarías una afirmación general sin examinar cada valor de n?
    ''')
    note = st.text_area('Escribí una conjetura o una justificación', key='family_note', height=110)
    if note.strip():
        st.download_button('Descargar mi reflexión', data=note, file_name='mi_reflexion_tira_colores.txt',
                           mime='text/plain')


def argument_tab() -> None:
    st.subheader('4 · El casillero 2815 y los argumentos')
    palette = PALETAS[4]
    st.write('Volvemos a la **tira original de cuatro colores**:')
    draw_strip(0, 11, palette)
    st.write('Martín afirma que el casillero **2815 es verde**. Se presentan las siguientes razones:')
    reasons = {
        'I': '2815 no es verde porque es múltiplo de 5.',
        'II': '2815 no es verde porque, al dividirlo por 4, se obtiene un número con coma.',
        'III': '2815 no es verde porque al dividirlo por 4 se obtiene cociente 703 y resto 3.',
        'IV': '2815 no es verde porque 2815 = 2800 + 12 + 3: está tres lugares después de un rojo.',
    }
    for name, statement in reasons.items():
        st.write(f'{name}. {statement}')
    with st.form('arguments_form'):
        selected = st.multiselect('¿Cuáles de esas razones son suficientes para justificar que no es verde?',
                                  list(reasons), help='Podés elegir más de una.')
        explained = st.text_area('¿Por qué? ¿Cómo lo argumentarías?', max_chars=900, height=110)
        submitted = st.form_submit_button('Comprobar la selección')
    if submitted:
        if set(selected) == {'III', 'IV'}:
            st.success('La selección coincide: III y IV permiten determinar el resto al dividir por 4.')
        else:
            st.info('Revisá qué información usa cada razón y si basta para determinar el color. Buscá contraejemplos.')
    with st.expander('Laboratorio de contraejemplos para I y II'):
        which = st.radio('¿Qué argumento querés poner a prueba?', ['I', 'II'], horizontal=True)
        number = int(st.number_input('Probá con otro casillero', min_value=0, max_value=1_000_000,
                                     value=5, step=1, key='counter_number'))
        if st.button('Probar este casillero', key='counter_try'):
            if is_counterexample(which, number):
                st.success(f'¡Es un contraejemplo! El casillero {number} es verde y cumple la condición mencionada en {which}.')
            else:
                st.info(f'El casillero {number} es {color_at(number, palette).lower()}, pero no refuta la razón {which}. Probá con otro.')


def teacher_view():
    st.subheader('Orientaciones para docentes')
    st.write('Este apartado está pensado para coordinar discusiones en los últimos años de primaria y los primeros de secundaria. No requiere conocimientos de programación.')
    st.markdown('''
    **Progresión sugerida**

    1. Comenzar con una tira de cuatro colores y solicitar anticipaciones sin prolongarla físicamente.
    2. Trabajar la búsqueda **completa** de rojos entre 59 y 79; discutir cómo se controlan los extremos.
    3. Retomar el registro de clase del Ateneo INFoD, en especial los procedimientos de Ivo y Eliana.
    4. Cambiar el período y las condiciones; después, estudiar las familias en la tira de cinco colores.
    5. Volver a la tira de cuatro colores para evaluar argumentos sobre el casillero 2815.

    **Focos de transición**

    - *Epistemológico*: de calcular resultados a estudiar relaciones, restos, familias y condiciones.
    - *Cognitivo*: de producir casos a justificar que una búsqueda es completa.
    - *Semiótico*: de una tira coloreada y cálculos numéricos a expresiones con letras.
    - *Discursivo*: distinguir ejemplos, contraejemplos, conjeturas y razones suficientes.
    - *Didáctico*: qué prácticas promueven las preguntas y la puesta en común.
    ''')
    with st.expander('Referencias para coordinar la discusión (contiene respuestas)'):
        st.markdown('''
        - En la tira original, los rojos entre 59 y 79 son **60, 64, 68, 72, 76**.
        - En esa misma tira, **2815 = 4 × 703 + 3**: el casillero es **amarillo**.
        - Son suficientes las razones **III y IV**. Las razones I y II no bastan: **5** es múltiplo de 5 y verde; **9 ÷ 4** no es exacto y, sin embargo, el casillero 9 es verde.
        - En cinco colores, **5n + 4** describe todos los naranjas; **10n + 4** describe solo una parte de ellos. Por ejemplo, 9 es naranja pero no puede obtenerse con 10n + 4 para n natural.
        - La comparación de estas familias permite discutir el alcance de una generalidad y la diferencia entre condición suficiente y caracterización.
        ''')
    st.caption('Materiales de referencia: INFoD (2018), Ateneo 1, «El caso de la tira de colores»; secuencia didáctica sobre el casillero 2815. Adaptación interactiva para la Diplomatura Universitaria en Enseñanza de la Matemática.')


page_header()
with st.sidebar:
    st.header('Modalidad')
    mode = st.radio('Elegí cómo utilizar el LIM', ['Para estudiantes', 'Orientaciones docentes'], label_visibility='collapsed')
    st.caption('Las respuestas se utilizan durante la sesión; el LIM no conserva un registro persistente de las producciones.')

if mode == 'Para estudiantes':
    t1, t2, t3, t4 = st.tabs([
        'Explorar la tira', 'Intervalos', 'Familias numéricas', 'Desafío 2815'
    ])
    with t1:
        current_palette = explore_tab()
    with t2:
        intervals_tab(current_palette)
    with t3:
        families_tab()
    with t4:
        argument_tab()
else:
    teacher_view()

contact = os.getenv('LIM_CONTACT_EMAIL', '').strip()
if contact:
    st.caption(f'Consultas y comentarios: {contact}')
st.caption('LIM La tira de colores · versión 1.1 · Uso educativo')

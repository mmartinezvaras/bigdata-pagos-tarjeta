"""Panel del sistema de pagos: una ventana visual a Kafka, HDFS y Hive.

    ./pagos panel        →  http://localhost:8501

Todo lo que enseña sale del sistema en ese momento. Las respuestas de negocio son las que da
Hive con los mismos .sql de hive/consultas/; el panel no calcula nada por su cuenta.
El aspecto (estilo.py) es el de mi portfolio; el campo de puntos está en puntos.html.
"""
import time
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import estilo as es
from sistema import HIVE_OUT, PROYECTO, PUBLICADO, Gestor

st.set_page_config(page_title="Pagos con tarjeta · Panel", layout="wide")
st.markdown(es.CSS, unsafe_allow_html=True)


@st.cache_resource
def gestor() -> Gestor:
    return Gestor()           # uno solo para todas las pestañas del navegador


g = gestor()


MILES = "replace(datum.label, /,/g, '.')"        # 1,500 → 1.500 en los ejes


def html(trozo: str) -> None:
    st.markdown(trozo, unsafe_allow_html=True)


# ------------------------------------------------------------------------------------------
# Utilidades
# ------------------------------------------------------------------------------------------
def leer_tsv(nombre: str) -> pd.DataFrame | None:
    """Salida de beeline (TSV con cabecera) → tabla. None si aún no existe."""
    ruta = HIVE_OUT / f"{nombre}.tsv"
    if not ruta.exists():
        return None
    lineas = [l.split("\t") for l in ruta.read_text(encoding="utf-8").splitlines() if l.strip()]
    if not lineas:
        return pd.DataFrame()
    cabecera = [c.split(".")[-1] for c in lineas[0]]
    df = pd.DataFrame([l for l in lineas[1:] if len(l) == len(cabecera)], columns=cabecera)
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col])
        except (ValueError, TypeError):
            pass
    return df


def sql(nombre: str) -> str:
    return (PROYECTO / "hive" / "consultas" / f"{nombre}.sql").read_text(encoding="utf-8")


def bonito(valor):
    """27.0 → 27 (beeline lo da todo como texto y pandas lo convierte a número)."""
    if isinstance(valor, float) and valor.is_integer():
        return int(valor)
    return valor


def n_lineas(ruta: Path) -> int:
    if not ruta.exists():
        return 0
    with open(ruta, encoding="utf-8") as f:
        return sum(1 for l in f if l.strip())


def estado_comparacion() -> str:
    ruta = HIVE_OUT.parent / "comparacion.txt"
    texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
    if "HIVE DA EXACTAMENTE LO ESPERADO" in texto:
        return "bien"
    if "HAY DIFERENCIAS" in texto:
        return "mal"
    return "sin"


# ------------------------------------------------------------------------------------------
# Cabecera
# ------------------------------------------------------------------------------------------
html(es.cabecera())

# ------------------------------------------------------------------------------------------
# Barra lateral: acciones
# ------------------------------------------------------------------------------------------
with st.sidebar:
    ocupado = g.ocupado()

    html(es.grupo("Enviar pagos a Kafka"))
    if st.button("Publicar la muestra (27)", disabled=ocupado, use_container_width=True,
                 help="La muestra de referencia. Publicarla otra vez = 27 duplicados (mismos tx_id)."):
        g.lanzar("Publicar la muestra", g.publicar, "tests/muestra/eventos.jsonl")
        st.toast("Publicando la muestra…")
    with st.expander("Generar más pagos"):
        n = st.number_input("Pagos", min_value=10, max_value=100_000, value=3000, step=500)
        ritmo = st.number_input("Pagos por segundo (0 = lo más rápido posible)",
                                min_value=0, max_value=5000, value=60, step=10)
        semilla = st.number_input("Semilla", min_value=0, value=7, step=1)
        if st.button("Generar y publicar", disabled=ocupado, use_container_width=True):
            g.lanzar(f"Generar y publicar {int(n)} pagos", g.generar_y_publicar,
                     int(n), float(ritmo), int(semilla))
            st.toast("Generando y publicando…")

    html(es.grupo("Archivador"))
    if st.button("Arrancar", use_container_width=True, help="Sigue desde su último commit"):
        st.toast(g.archivador("arrancar"))
    if st.button("Parar con orden", use_container_width=True,
                 help="SIGTERM: termina el lote en curso y sale"):
        st.toast(g.archivador("parar"))
    if st.button("Matar en seco", use_container_width=True,
                 help="SIGKILL: muere sin avisar, como un corte de luz"):
        st.toast(g.archivador("matar"))

    html(es.grupo("Hive"))
    if st.button("Limpiar y responder", type="primary", disabled=ocupado, use_container_width=True,
                 help="02_limpiar.sql + P1, P2, P3 + comparación con lo esperado (≈ 1 min)"):
        g.lanzar("Hive: limpiar y responder", g.responder)
        st.toast("Hive trabajando…")

    html(es.grupo("Empezar de cero"))
    confirmar = st.checkbox("Sí, quiero vaciar todo")
    if st.button("Vaciar el sistema", disabled=ocupado or not confirmar, use_container_width=True,
                 help="Igual que ./pagos reset-todo: topic, offsets, HDFS y particiones de Hive"):
        g.lanzar("Vaciar el sistema", g.vaciar)

    @st.fragment(run_every=1)
    def estado_tarea():
        tarea, ultimo = g.tarea, g.ultimo
        if tarea:
            html(es.resultado(f"{tarea['nombre']}…",
                              f"{tarea['paso']} · {time.time() - tarea['inicio']:.0f} s"))
        elif ultimo:
            html(es.resultado(f"{ultimo['nombre']}: {'hecho' if ultimo['ok'] else 'ha fallado'}",
                              f"{ultimo['mensaje']} · {ultimo['segundos']:.0f} s"))
        # Al terminar una acción, redibujar la página para reactivar los botones.
        if st.session_state.get("habia_tarea") and not tarea:
            st.session_state["habia_tarea"] = False
            st.rerun()
        st.session_state["habia_tarea"] = bool(tarea)

    estado_tarea()


directo, respuestas, como = st.tabs(["En directo", "Respuestas de Hive", "Cómo funciona"])

# ------------------------------------------------------------------------------------------
# Pestaña 1: en directo
# ------------------------------------------------------------------------------------------
def siguiente_paso(total: int, lag, archivador: str) -> tuple[str, str]:
    """Qué está pasando y qué botón toca pulsar ahora."""
    vivo = archivador == "vivo"
    if total == 0:
        return (("El archivador está en marcha, pero no hay mensajes." if vivo else
                 "Todavía no hay mensajes."), "Pulsa «Publicar la muestra (27)».")
    if lag == 0:
        return ("Todo archivado.", "Pulsa «Limpiar y responder» para ver los resultados, o «Matar en seco» "
                                   "y publica otra vez para ver cómo se acumulan.")
    if vivo:
        return ("El archivador está guardando los pendientes.", "Tarda unos segundos por lote.")
    pendientes = f"{es.miles(total if lag is None else lag)} mensajes esperando"
    return (f"Hay {pendientes} y nadie los archiva.", "Pulsa «Arrancar».")


with directo:
    @st.fragment(run_every=2)
    def guia():
        foto, _ = g.ultima_foto()
        if foto and foto.get("particiones"):
            html(es.guia(*siguiente_paso(sum(p["fin"] for p in foto["particiones"]),
                                         foto.get("lag_total"), foto.get("archivador", "—"))))
        else:
            html(es.guia("Leyendo el sistema…", ""))

    guia()
    # Fuera del fragmento: el lienzo no se recarga cada 2 s, solo lee los offsets nuevos.
    components.html((Path(__file__).parent / "puntos.html").read_text(encoding="utf-8"), height=380)

    @st.fragment(run_every=2)
    def en_directo():
        foto, historial = g.ultima_foto()
        if not foto:
            html(es.vacio("Haciendo la primera foto del sistema…"))
            return

        particiones = foto.get("particiones", [])
        total = sum(p["fin"] for p in particiones)
        archivador = foto.get("archivador", "—")
        comp = estado_comparacion()
        html(es.estado_puntos(particiones, archivador))
        if not particiones:
            html(es.vacio("El topic no existe o Kafka no responde. Prueba ./pagos ready en la terminal."))
        else:
            html(es.cifras([es.dato_particion(p) for p in particiones]
                           + [es.dato_lag(foto.get("lag_total"), archivador, total)]))
            html('<p class="nota">Un mensaje cruza la línea cuando el archivador confirma su offset, y eso '
                 'solo ocurre después de escribirlo en HDFS.</p>')

        html(es.seccion("Estado del sistema"))
        html(es.etapas([
            ("Simulador", f"{es.miles(n_lineas(PUBLICADO))} publicados", "desde el panel, tras vaciar",
             "ok" if PUBLICADO.exists() else "off"),
            ("Kafka", f"{es.miles(total)} mensajes" if foto.get("kafka_ok") else "no responde",
             f"{len(particiones)} particiones, clave card_id", "ok" if foto.get("kafka_ok") else "mal"),
            ("Archivador", archivador, f"grupo archivador-hdfs: {foto.get('grupo_estado', '—').lower()}",
             "ok" if archivador == "vivo" else "mal" if "muerto" in archivador else "aviso"),
            ("HDFS", f"{es.miles(foto.get('hdfs_n', 0))} ficheros" if foto.get("hdfs_ok") else "no responde",
             f"{foto.get('hdfs_bytes', 0) / 1e6:.2f} MB en raw, replicación 2".replace(".", ",", 1),
             "ok" if foto.get("hdfs_ok") else "mal"),
            ("Hive", "coincide con lo esperado" if comp == "bien" else
             "no coincide con lo esperado" if comp == "mal" else
             "listo" if foto.get("hive_ok") else "parado",
             "P1, P2 y P3 sobre Parquet",
             "mal" if comp == "mal" or not foto.get("hive_ok") else "ok"),
        ]))

        if historial:
            html(es.seccion("LAG en los últimos minutos"))
            df = pd.DataFrame(historial, columns=["Hora", "LAG", "En Kafka"])
            area = alt.Chart(df).mark_area(
                line={"color": es.TINTA, "strokeWidth": 2}, color=es.TINTA, opacity=0.16,
                interpolate="step-after").encode(
                x=alt.X("Hora:T", title=None, axis=alt.Axis(format="%H:%M:%S", grid=False, tickCount=6)),
                y=alt.Y("LAG:Q", title="Mensajes pendientes", axis=alt.Axis(tickCount=4, tickMinStep=1, labelExpr=MILES)),
                tooltip=[alt.Tooltip("Hora:T", format="%H:%M:%S"), "LAG", "En Kafka"],
            ).properties(height=240)
            st.altair_chart(es.grafico(area), use_container_width=True)

        html(es.seccion("Últimos ficheros en HDFS"))
        html(es.tabla_ficheros(foto.get("hdfs_ultimos", [])))
        html('<p class="nota">El nombre dice la partición, el primer offset y el último. Si el archivador '
             'vuelve tras una caída, los ficheros nuevos empiezan donde acabaron los anteriores.</p>')

        with st.expander("Últimas líneas del archivador"):
            st.code(foto.get("archivador_logs") or "(sin registro)", language=None)
        if foto.get("avisos"):
            with st.expander("Avisos"):
                for aviso in foto["avisos"]:
                    st.write(aviso)

    en_directo()

# ------------------------------------------------------------------------------------------
# Pestaña 2: respuestas de Hive
# ------------------------------------------------------------------------------------------
with respuestas:
    @st.fragment(run_every=4)
    def respuestas_hive():
        control = leer_tsv("control")
        if control is None or control.empty:
            html(es.vacio("Todavía no hay respuestas. Envía pagos, deja que el archivador los guarde "
                          "y pulsa «Limpiar y responder»."))
            return

        comp = estado_comparacion()
        publicados = es.miles(n_lineas(PUBLICADO))
        m = {str(k): bonito(v) for k, v in zip(control["metrica"], control["valor"])}
        # Mensajes publicados que Hive no pudo contar porque aún no estaban en HDFS.
        archivados = int(m.get("filas_raw") or 0) - int(m.get("relecturas_consumidor") or 0)
        sin_archivar = n_lineas(PUBLICADO) - archivados
        if comp == "bien":
            html(es.veredicto("Hive da exactamente lo esperado",
                              f"P1, P2, P3 y la cuarentena coinciden, celda a celda, con el oráculo en "
                              f"Python sobre los {publicados} mensajes publicados desde el panel."))
        elif comp == "mal" and sin_archivar > 0:
            html(es.veredicto("Faltaban mensajes por archivar",
                              f"Hive respondió con {es.miles(archivados)} de los {publicados} mensajes publicados. "
                              f"Los otros {es.miles(sin_archivar)} no habían llegado a HDFS. Arranca el archivador, "
                              "espera a que el LAG sea 0 y pulsa otra vez «Limpiar y responder»."))
        elif comp == "mal":
            html(es.veredicto("Hive no coincide con lo esperado",
                              "Abre el detalle de la comparación para ver qué filas faltan o sobran."))
        else:
            html(es.veredicto("Respuestas sin comparar",
                              "Vacía el sistema y publica desde el panel para que sepa qué debería salir."))
        ruta = HIVE_OUT.parent / "comparacion.txt"
        if ruta.exists():
            with st.expander("Detalle de la comparación"):
                st.code(ruta.read_text(encoding="utf-8"), language=None)

        cuar = {k.removeprefix("cuarentena_"): v for k, v in m.items() if k.startswith("cuarentena_")}
        html(es.cifras([
            es.dato("Filas en raw", es.miles(m.get("filas_raw")), "mensajes archivados"),
            es.dato("Pagos distintos", es.miles(m.get("pagos_distintos")), "sin repetir tx_id"),
            es.dato("Válidos", es.miles(m.get("validos")), "en pagos_limpios"),
            es.dato("Cuarentena", es.miles(sum(int(v) for v in cuar.values())), "rechazados, con su regla"),
            es.dato("Relecturas", es.miles(m.get("relecturas_consumidor")), "misma partición y offset"),
        ], cinco=True))
        html(f'<p class="nota">Gasto aprobado: <b>{es.euros(m.get("importe_aprobado_deduplicado"))}</b>. '
             f'Si se contaran los duplicados saldrían '
             f'<b>{es.euros(m.get("importe_aprobado_sin_deduplicar"))}</b>.</p>')

        html(es.seccion("¿Cuánto se gasta cada día en cada categoría?"))
        p1 = leer_tsv("p1_gasto_dia_categoria")
        if p1 is not None and not p1.empty:
            # Mapa de calor: con ocho categorías, los grises apilados no se distinguirían.
            tope = float(p1["importe_total_eur"].max())
            p1["euros"] = p1["importe_total_eur"].map(lambda v: es.miles(v + 0.5))
            base = alt.Chart(p1).encode(
                x=alt.X("fecha:N", title="Día, hora de Madrid", axis=alt.Axis(labelAngle=0, domain=False, ticks=False)),
                y=alt.Y("categoria:N", title=None, axis=alt.Axis(domain=False, ticks=False)),
                tooltip=["fecha", "categoria", "n_pagos", "importe_total_eur", "ticket_medio_eur"])
            celdas = base.mark_rect(stroke=es.FONDO, strokeWidth=3).encode(color=alt.Color(
                "importe_total_eur:Q", legend=None,
                scale=alt.Scale(domain=[0, tope], range=["#1C1C1E", "#F5F5F7"])))
            textos = base.mark_text(fontSize=14, fontWeight=600).encode(
                text="euros:N",
                color=alt.condition(alt.datum.importe_total_eur > tope * 0.5,
                                    alt.value(es.FONDO), alt.value(es.TINTA)))
            st.altair_chart(es.grafico((celdas + textos).properties(
                height=44 * p1["categoria"].nunique() + 50)), use_container_width=True)
            html('<p class="nota">Gasto aprobado en euros, sin decimales. Más claro = más gasto.</p>')
            with st.expander("Tabla y consulta"):
                st.dataframe(p1.drop(columns="euros"), hide_index=True, use_container_width=True)
                st.code(sql("p1_gasto_dia_categoria"), language="sql")

        html(es.seccion("¿A qué horas se paga más, y cuánto es online?"))
        p2 = leer_tsv("p2_franja_horaria")
        if p2 is not None and not p2.empty:
            largo = pd.concat([
                pd.DataFrame({"hora": p2["hora"], "Canal": "Online", "Pagos": p2["n_online"]}),
                pd.DataFrame({"hora": p2["hora"], "Canal": "Físico", "Pagos": p2["n_pagos"] - p2["n_online"]}),
            ])
            st.altair_chart(es.grafico(alt.Chart(largo).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
                x=alt.X("hora:O", title="Hora de Madrid", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Pagos:Q", title="Intentos válidos", stack="zero",
                        axis=alt.Axis(labelExpr=MILES)),
                color=alt.Color("Canal:N", title=None,
                                scale=alt.Scale(domain=["Online", "Físico"], range=[es.TINTA, "#636366"])),
                tooltip=["hora", "Canal", "Pagos"],
            ).properties(height=280)), use_container_width=True)
            with st.expander("Tabla y consulta"):
                st.dataframe(p2, hide_index=True, use_container_width=True)
                st.code(sql("p2_franja_horaria"), language="sql")

        html(es.seccion("¿Qué tarjetas pagan en dos países el mismo día?"))
        p3 = leer_tsv("p3_tarjetas_sospechosas")
        if p3 is not None:
            if p3.empty:
                html(es.vacio("Ninguna tarjeta ha pagado en dos países el mismo día."))
            else:
                st.dataframe(p3, hide_index=True, use_container_width=True)
            with st.expander("Consulta"):
                st.code(sql("p3_tarjetas_sospechosas"), language="sql")

        html(es.seccion("¿Qué pagos se hicieron con el comercio cerrado?"))
        p4 = leer_tsv("p4_fuera_de_horario")
        if p4 is None:
            html(es.vacio("Pulsa «Limpiar y responder» para calcular esta alerta."))
        elif p4.empty:
            html(es.vacio("Ningún pago en persona fuera de horario. En la muestra no hay: prueba con «Generar más pagos»."))
        else:
            html(f'<p class="nota" style="margin:0 0 1rem"><b>{es.miles(len(p4))} pagos por revisar.</b> Se '
                 'hicieron en persona cuando el comercio debía estar cerrado. Son sospechosos, no fraude '
                 'seguro: los datos son válidos, así que cuentan en las respuestas y no van a cuarentena.</p>')
            st.dataframe(p4, hide_index=True, use_container_width=True)
        with st.expander("Consulta de la alerta"):
            st.code(sql("p4_fuera_de_horario"), language="sql")

        html(es.seccion("Pagos en cuarentena, por regla"))
        if cuar:
            df = pd.DataFrame({"Regla": list(cuar), "Pagos": [int(v) for v in cuar.values()]})
            st.altair_chart(es.grafico(alt.Chart(df).mark_bar(color=es.TINTA, size=14).encode(
                x=alt.X("Pagos:Q", title="Pagos rechazados", axis=alt.Axis(tickMinStep=1, tickCount=6,
                                                                          labelExpr=MILES)),
                y=alt.Y("Regla:N", title=None, sort="-x"),
                tooltip=["Regla", "Pagos"],
            ).properties(height=40 * len(df) + 40)), use_container_width=True)
        else:
            html(es.vacio("Ningún pago en cuarentena."))
        detalle = leer_tsv("cuarentena")
        if detalle is not None and not detalle.empty:
            with st.expander("Primeros pagos en cuarentena", expanded=True):
                html('<p class="nota" style="margin:0 0 .75rem">Pulsa el identificador de un pago para ver por qué '
                     'se ha rechazado.</p>' + es.tabla_cuarentena(detalle.to_dict("records")))

    respuestas_hive()

# ------------------------------------------------------------------------------------------
# Pestaña 3: cómo funciona
# ------------------------------------------------------------------------------------------
with como:
    html(es.seccion("El recorrido de un pago"))
    html(es.pasos([
        ("Simulador", "Genera los pagos con semilla: misma semilla, mismos datos. Mete a propósito "
                      "anomalías, duplicados y tarjetas sospechosas."),
        ("Productor", "Los publica en Kafka con la tarjeta como clave: los pagos de una tarjeta van "
                      "siempre a la misma partición y mantienen su orden."),
        ("Archivador", "Los lee por lotes, primero los escribe en HDFS y después confirma el offset. Si "
                       "muere entre medias, relee: puede repetir, pero no perder."),
        ("Hive", "Quita duplicados por tx_id y aplica las reglas R1 a R5. Los válidos van a Parquet, "
                 "particionados por día; el resto, a cuarentena con su motivo."),
        ("Comprobación", "Las respuestas se comparan con un cálculo independiente en Python."),
    ]))
    html(es.seccion("Palabras que hay que saber"))
    html(es.pasos([
        ("Partición", "Un carril del topic. Kafka solo garantiza el orden dentro de cada una."),
        ("Offset", "La posición de un mensaje dentro de su partición: 0, 1, 2…"),
        ("Commit", "El siguiente offset que leerá el grupo: «he guardado hasta aquí»."),
        ("LAG", "Offset final menos offset confirmado: los mensajes pendientes de archivar."),
        ("At-least-once", "Cada mensaje se archiva al menos una vez: puede repetirse, no perderse."),
    ]))
    diagrama = PROYECTO / "docs" / "arquitectura.png"
    if diagrama.exists():
        with st.expander("Diagrama de arquitectura"):
            st.image(str(diagrama), use_container_width=True)

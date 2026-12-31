"""Aspecto del panel: CSS y piezas de HTML.

Misma identidad que mi portfolio (mmartinezvaras.github.io/inicio):
  * Negro, blanco y grises. Sin color de acento: los estados se dicen con palabras y con la
    forma (relleno, contorno, línea cortada), así que se entienden también sin ver el color.
  * Titulares y cifras en Archivo ancha; el texto, con la letra del sistema.
  * Líneas finas en lugar de cajas.
Y lo que ya cumplía (criterios de la skill emil-design-eng de Emil Kowalski):
  * El panel se refresca cada 2 s: sin atenuado ni indicador "Running", y cifras de ancho fijo
    para que nada se mueva al llegar datos.
  * Botones: scale(0.97) al pulsar, < 160 ms, objetivo de 44 px y sin movimiento si el sistema
    pide reducirlo.
La letra va en static/ (licencia OFL), así que el panel funciona sin internet.
"""
import html
import json

TINTA, SUAVE, GRIS = "#F5F5F7", "#A1A1A6", "#757579"
FONDO, PAPEL, LINEA = "#000000", "#1C1C1E", "#38383A"

CSS = """<style>
@font-face{font-family:Archivo;src:url('/app/static/archivo-latin.woff2') format('woff2');font-weight:100 900;font-stretch:62% 125%;font-display:swap;}
:root{--fondo:#000;--tinta:#F5F5F7;--suave:#A1A1A6;--linea:#38383A;--control:#757579;--papel:#1C1C1E;
--ancha:Archivo,-apple-system,"Segoe UI",system-ui,sans-serif;
--texto:-apple-system,BlinkMacSystemFont,"Segoe UI Variable Text","Segoe UI",system-ui,Roboto,sans-serif;
--mono:ui-monospace,"SF Mono","Cascadia Code",Menlo,Consolas,monospace;--ease-out:cubic-bezier(0.23,1,0.32,1);}
.stApp{background:var(--fondo);}
.stApp p,.stApp li,.stApp label,.stApp button,.stApp input,.stApp td,.stApp th{font-family:var(--texto);letter-spacing:-0.011em;}
.stApp code,.stApp pre,.mono{font-family:var(--mono);}
.stApp ::selection{background:var(--tinta);color:var(--fondo);}
[data-stale="true"],.stale-element{opacity:1 !important;transition:none !important;}
[data-testid="stStatusWidget"]{visibility:hidden;}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stDecoration"]{display:none;}
.block-container{padding:3.25rem clamp(1.25rem,4vw,3.5rem) 6rem;max-width:1440px;}
[data-testid="stIFrame"],iframe{display:block;color-scheme:dark;}

/* Barra lateral */
[data-testid="stSidebar"]{background:var(--fondo);border-right:1px solid var(--linea);}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:.625rem;}
.grupo{font-family:var(--ancha);font-stretch:112%;font-weight:600;font-size:17px;letter-spacing:-0.02em;color:var(--tinta);line-height:1.3;padding:14px 0 10px;}

/* Botones */
.stButton button{min-height:44px;border-radius:999px;background:transparent;border:1px solid var(--control);color:var(--tinta);
font-weight:500;transition:transform 140ms var(--ease-out),background-color 150ms ease,color 150ms ease;}
.stButton button:active:not(:disabled){transform:scale(0.97);color:var(--tinta);background:transparent;}
.stButton button:focus-visible{outline:2px solid #fff;outline-offset:3px;box-shadow:none;}
.stButton button:focus:not(:active){color:var(--tinta);border-color:var(--control);}
.stButton button:disabled{color:var(--control);border-color:var(--linea);background:transparent;}
.stButton button[kind="primary"]:not(:disabled),.stButton button[kind="primary"]:focus:not(:active),.stButton button[kind="primary"]:active:not(:disabled){background:var(--tinta);border-color:var(--tinta);color:var(--fondo);}
@media (hover:hover) and (pointer:fine){
.stButton button:hover:not(:disabled){background:rgba(245,245,247,.1);border-color:var(--control);color:var(--tinta);}
.stButton button[kind="primary"]:hover:not(:disabled){background:#D2D2D7;border-color:#D2D2D7;color:var(--fondo);}}
@media (prefers-reduced-motion:reduce){.stButton button{transition:background-color 150ms ease,color 150ms ease;}
.stButton button:active:not(:disabled){transform:none;}}
[data-testid="stCheckbox"] label span[aria-hidden],[data-testid="stCheckbox"] label > span:first-child{border-color:var(--control);}

/* Pestañas y desplegables: solo líneas */
.stTabs [data-baseweb="tab-list"]{gap:1.75rem;}
.stTabs [data-baseweb="tab"]{height:48px;padding:0;background:transparent;}
.stTabs [data-baseweb="tab"] p{font-size:16px;font-weight:500;color:var(--suave);}
.stTabs [aria-selected="true"] p{color:var(--tinta);}
.stTabs [data-baseweb="tab-highlight"]{background:var(--tinta);}
.stTabs [data-baseweb="tab-border"]{background:var(--linea);height:1px;}
[data-testid="stExpander"] details{border:0;border-top:1px solid var(--linea);border-radius:0;background:transparent;}
[data-testid="stExpander"] summary{padding:.75rem 0;min-height:44px;color:var(--tinta);}
[data-testid="stExpander"] summary:hover,[data-testid="stExpander"] summary:hover svg{color:var(--tinta);fill:var(--tinta);}
[data-testid="stExpanderDetails"]{padding:0 0 1rem;}

/* Piezas propias */
.cabecera{margin:0 0 1.5rem;}
.cabecera .titulo{font-family:var(--ancha);font-stretch:120%;font-weight:750;font-size:clamp(2.5rem,6.2vw,5.75rem);letter-spacing:-0.045em;line-height:.95;color:var(--tinta);}
.cabecera .lema{font-size:19px;line-height:1.4;color:var(--suave);max-width:36em;margin-top:1rem;text-wrap:pretty;}
.seccion{font-family:var(--ancha);font-stretch:118%;font-weight:700;font-size:clamp(1.5rem,2.4vw,2.125rem);letter-spacing:-0.03em;line-height:1.08;color:var(--tinta);margin:3.5rem 0 1rem;text-wrap:balance;}
.guia{font-size:18px;line-height:1.45;color:var(--suave);min-height:3.4rem;max-width:44em;margin:.75rem 0 0;}
.guia b{color:var(--tinta);font-weight:600;}
.nota{font-size:15px;line-height:1.5;color:var(--suave);margin:.75rem 0 0;max-width:62em;}
.nota b{color:var(--tinta);font-variant-numeric:tabular-nums;}
.cifras{display:grid;grid-template-columns:repeat(3,minmax(0,1fr)) minmax(0,1.5fr);gap:0 2rem;margin-top:1.25rem;}
.cifras.cinco{grid-template-columns:repeat(5,minmax(0,1fr));}
.dato{border-top:1px solid var(--linea);padding:1rem 0 1.25rem;min-height:148px;min-width:0;}
.dato .que{font-size:15px;color:var(--suave);}
.dato .num{font-family:var(--ancha);font-stretch:120%;font-weight:700;font-size:clamp(1.75rem,3.1vw,3rem);letter-spacing:-0.045em;line-height:1;color:var(--tinta);margin:.625rem 0 .625rem;font-variant-numeric:tabular-nums;white-space:nowrap;}
.dato .det{font-size:14px;line-height:1.4;color:var(--suave);font-variant-numeric:tabular-nums;}
.dato.clave{border-top-color:var(--tinta);}
.dato.clave .num{font-size:clamp(2.5rem,4.4vw,4.125rem);font-weight:800;font-stretch:125%;line-height:.86;}
.pastilla{display:inline-flex;align-items:center;padding:3px 11px;border-radius:999px;font-size:13px;font-weight:600;white-space:nowrap;font-variant-numeric:tabular-nums;}
.p-ok{padding-inline:0;color:var(--tinta);}
.p-off{padding-inline:0;color:var(--suave);font-weight:400;}
.p-aviso{box-shadow:inset 0 0 0 1px var(--tinta);color:var(--tinta);}
.p-mal{background:var(--tinta);color:var(--fondo);}
.etapas,.ficheros{width:100%;border-collapse:collapse;border:0;margin:0;}
.stApp .etapas td,.stApp .ficheros td{border:0;border-top:1px solid var(--linea);padding:.8125rem 1.5rem .8125rem 0;font-size:15px;color:var(--suave);font-variant-numeric:tabular-nums;vertical-align:baseline;}
.stApp .etapas td:first-child{color:var(--tinta);font-weight:600;font-size:17px;width:18%;}
.stApp .etapas td:nth-child(2){color:var(--tinta);width:32%;}
.stApp .etapas td:last-child,.stApp .ficheros td:last-child{text-align:right;padding-right:0;}
.stApp .ficheros td.mono{font-family:var(--mono);font-size:14px;letter-spacing:0;color:var(--tinta);}
.etapas .pastilla{font-size:15px;font-weight:500;}
.vacio{border-top:1px solid var(--linea);padding:1.5rem 0 2rem;color:var(--suave);font-size:17px;max-width:38em;}
.resultado{border-top:1px solid var(--linea);padding:.875rem 0 0;}
.resultado .grande{font-weight:600;font-size:16px;color:var(--tinta);}
.resultado .peq{font-size:14px;line-height:1.45;color:var(--suave);margin-top:2px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere;}
.veredicto{margin:1rem 0 1.5rem;}
.veredicto .grande{font-family:var(--ancha);font-stretch:120%;font-weight:750;font-size:clamp(2rem,4.6vw,4.25rem);letter-spacing:-0.04em;line-height:1;color:var(--tinta);text-wrap:balance;}
.veredicto .peq{font-size:17px;line-height:1.45;color:var(--suave);max-width:40em;margin-top:1rem;}
.pasos{list-style:none;margin:0;padding:0;}
.stApp .pasos li{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2.4fr);gap:.25rem 2rem;margin:0;padding:1.125rem 0;border-top:1px solid var(--linea);font-size:17px;line-height:1.5;color:var(--suave);}
.pasos b{font-family:var(--ancha);font-stretch:114%;font-weight:650;font-size:21px;letter-spacing:-0.02em;line-height:1.25;color:var(--tinta);}
@media (max-width:1100px){.cifras,.cifras.cinco{grid-template-columns:repeat(2,minmax(0,1fr));}.dato{min-height:0;}}
@media (max-width:700px){.stApp .pasos li{grid-template-columns:minmax(0,1fr);}.stApp .etapas td:last-child{display:none;}}
</style>"""


def e(texto) -> str:
    return html.escape(str(texto))


def miles(n) -> str:
    return "—" if n is None else f"{int(n):,}".replace(",", ".")


def euros(texto) -> str:
    """1225.46 → 1.225,46 €. Solo cambia cómo se escribe: el valor es el que da Hive."""
    try:
        return f"{float(texto):,.2f}".translate(str.maketrans(",.", ".,")) + " €"
    except (TypeError, ValueError):
        return "—"


def pastilla(texto: str, tono: str) -> str:
    """tono: ok | aviso | mal | off. El texto siempre dice el estado."""
    return f'<span class="pastilla p-{tono}">{e(texto)}</span>'


def cabecera() -> str:
    return ('<div class="cabecera"><div class="titulo">Pagos con tarjeta</div>'
            '<div class="lema">El recorrido de cada pago, en directo: de Kafka a HDFS y de ahí a las '
            'respuestas de Hive.</div></div>')


def guia(estado: str, accion: str) -> str:
    return f'<div class="guia"><b>{e(estado)}</b> {e(accion)}</div>'


def seccion(texto: str) -> str:
    return f'<div class="seccion">{e(texto)}</div>'


def grupo(texto: str) -> str:
    return f'<div class="grupo">{e(texto)}</div>'


def estado_puntos(particiones: list[dict], archivador: str) -> str:
    """Lo que lee puntos.html para dibujar: los offsets de la última foto, sin tocar."""
    datos = json.dumps({"particiones": particiones, "archivador": archivador}, ensure_ascii=False)
    return f'<div id="estado-puntos" data-estado="{e(datos)}" style="display:none"></div>'


def etapas(filas: list[tuple[str, str, str, str]]) -> str:
    """filas: (nombre, valor, detalle, estado ok|aviso|mal|off)."""
    cuerpo = "".join(
        f"<tr><td>{e(nombre)}</td><td>{pastilla(valor, estado)}</td><td>{e(detalle)}</td></tr>"
        for nombre, valor, detalle, estado in filas)
    return f'<table class="etapas"><tbody>{cuerpo}</tbody></table>'


def dato(que: str, num: str, detalle: str, clave: bool = False) -> str:
    """detalle puede llevar HTML propio (una pastilla); que y num se escapan."""
    return (f'<div class="dato{" clave" if clave else ""}"><div class="que">{e(que)}</div>'
            f'<div class="num">{e(num)}</div><div class="det">{detalle}</div></div>')


def dato_particion(p: dict) -> str:
    fin, conf, lag = p["fin"], p["confirmado"], p["lag"]
    if lag is None:
        estado = pastilla("sin commit" if fin else "vacía", "off")
    elif lag == 0:
        estado = pastilla("al día", "ok")
    else:
        estado = pastilla(f"{miles(lag)} pendientes", "aviso")
    return dato(f"Partición {p['p']}", miles(fin), f"{miles(conf or 0)} archivados<br>{estado}")


def dato_lag(lag, archivador: str, total: int) -> str:
    if total == 0:
        estado = pastilla("sin mensajes", "off")
    elif lag is None:
        estado = pastilla("esperando el primer commit", "off")
    elif lag == 0:
        estado = pastilla("todo archivado", "ok")
    elif archivador == "vivo":
        estado = pastilla("poniéndose al día", "aviso")
    else:
        estado = pastilla(f"archivador {archivador}", "mal")
    return dato("LAG: mensajes pendientes", miles(lag), estado, clave=True)


def cifras(piezas: list[str], cinco: bool = False) -> str:
    return f'<div class="cifras{" cinco" if cinco else ""}">{"".join(piezas)}</div>'


def tabla_ficheros(filas: list[dict]) -> str:
    if not filas:
        return vacio("Aún no hay ficheros. Aparecen cuando el archivador guarda su primer lote.")
    cuerpo = "".join(
        f'<tr><td class="mono">{e(f["fichero"])}</td><td>{e(f["carpeta"])}</td>'
        f'<td>{miles(f["bytes"])} B</td><td>{e(f["hora"])}</td></tr>' for f in filas)
    return f'<table class="ficheros"><tbody>{cuerpo}</tbody></table>'


def vacio(texto: str) -> str:
    return f'<div class="vacio">{e(texto)}</div>'


def resultado(grande: str, peq: str) -> str:
    return f'<div class="resultado"><div class="grande">{e(grande)}</div><div class="peq">{e(peq)}</div></div>'


def veredicto(grande: str, peq: str) -> str:
    return f'<div class="veredicto"><div class="grande">{e(grande)}</div><div class="peq">{e(peq)}</div></div>'


def pasos(filas: list[tuple[str, str]]) -> str:
    return '<ul class="pasos">' + "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in filas) + "</ul>"


def grafico(chart):
    """Mismo aspecto en todos los gráficos de Altair."""
    letra = "-apple-system, 'Segoe UI', system-ui, sans-serif"
    return (chart.configure(background=FONDO).configure_view(strokeWidth=0)
            .configure_axis(labelFont=letra, titleFont=letra, labelColor=SUAVE, titleColor=SUAVE,
                            gridColor="#232325", domainColor=LINEA, tickColor=LINEA, labelFontSize=13,
                            titleFontSize=13, titleFontWeight=400, labelPadding=6, titlePadding=12)
            .configure_legend(labelFont=letra, labelColor=TINTA, labelFontSize=13, orient="top",
                              symbolStrokeWidth=0))

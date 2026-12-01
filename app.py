import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import glob
import shutil
import re
import json
import io
import inspect
import unicodedata
import gdown
import holidays
from datetime import datetime, time, timedelta

# ===========================================================
# CONFIGURACIÓN DE PÁGINA Y TEMA CORPORATIVO (BDI CONSULTORA)
# ===========================================================
st.set_page_config(
    page_title="Dashboard de Mensajería | BDI Consultora",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Compatibilidad de versiones: Streamlit reemplazó `use_container_width` por `width`.
# Se detecta en runtime para que la app no se rompa cuando el Cloud actualice la librería.
try:
    _SOPORTA_WIDTH = 'width' in inspect.signature(st.dataframe).parameters
except (ValueError, TypeError):
    _SOPORTA_WIDTH = False
ANCHO = {'width': 'stretch'} if _SOPORTA_WIDTH else {'use_container_width': True}

# -----------------------------------------------------------
# ESTILOS GLOBALES
# -----------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', 'Segoe UI', sans-serif; }
    .stApp { background-color: #F4F7F6 !important; }
    .stApp p, .stApp span, .stApp label, .stApp div { color: #1A252C; font-family: 'Inter', 'Segoe UI', sans-serif; }
    #MainMenu, footer { visibility: hidden; }

    .bdi-header {
        background: linear-gradient(135deg, #0F5132 0%, #157347 55%, #1F8A5C 100%);
        border-radius: 16px;
        padding: 28px 36px;
        margin-bottom: 22px;
        box-shadow: 0 8px 24px rgba(15, 81, 50, 0.18);
    }
    .bdi-header h1 {
        color: #FFFFFF !important;
        font-size: 1.9rem !important;
        font-weight: 800 !important;
        margin: 0 0 4px 0 !important;
        letter-spacing: -0.3px;
    }
    .bdi-header p {
        color: #DFF3E7 !important;
        font-size: 1rem !important;
        margin: 0 !important;
        font-weight: 400;
    }
    .bdi-header .bdi-badge {
        display: inline-block;
        background: rgba(255,255,255,0.15);
        color: #FFFFFF !important;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        margin-top: 10px;
        margin-right: 6px;
        border: 1px solid rgba(255,255,255,0.25);
    }

    section[data-testid="stSidebar"] {
        background-color: #0F5132 !important;
        border-right: 1px solid #0B3D27;
    }
    section[data-testid="stSidebar"] * { color: #F1F7F3 !important; }
    section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 { color: #FFFFFF !important; font-weight: 700 !important; }
    section[data-testid="stSidebar"] .stMultiSelect div[data-baseweb="select"] {
        background-color: rgba(255,255,255,0.08) !important;
        border-radius: 8px !important;
    }

    div[data-testid="stTabs"] { margin-top: 6px; }
    div[data-testid="stTabs"] button p, div[data-testid="stTabs"] button span {
        color: #4A5D57 !important;
        font-weight: 600 !important;
        font-size: 1.0rem !important;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] p, div[data-testid="stTabs"] button[aria-selected="true"] span {
        color: #0F5132 !important;
        font-weight: 800 !important;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] { border-bottom: 3px solid #157347 !important; }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #E1E7E4; flex-wrap: wrap; }

    h1, h2, h3, h4, h5, h6, h1 span, h2 span, h3 span { color: #0F5132 !important; background-color: transparent !important; font-weight: 700 !important; }
    h3 { font-size: 1.25rem !important; margin-top: 0.4rem !important; }

    .section-divider { border: none; border-top: 1px solid #DDE5E1; margin: 28px 0 22px 0; }
    .section-tag {
        display: inline-block;
        background-color: #E7F4EC;
        color: #0F5132 !important;
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.6px;
        text-transform: uppercase;
        padding: 3px 10px;
        border-radius: 6px;
        margin-bottom: 6px;
    }
    .section-sub { color: #5B6E67 !important; font-size: 0.88rem !important; margin: -4px 0 10px 0 !important; }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E5EBE8;
        border-left: 4px solid #157347;
        border-radius: 12px;
        padding: 14px 18px 10px 18px;
        box-shadow: 0 2px 8px rgba(15, 81, 50, 0.06);
    }
    [data-testid="stMetricLabel"] p, [data-testid="stMetricLabel"] div {
        color: #5B6E67 !important; font-size: 0.85rem !important; font-weight: 600 !important; text-transform: uppercase;
    }
    [data-testid="stMetricValue"] div { color: #0F5132 !important; font-weight: 800 !important; font-size: 1.9rem !important; }

    div[data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        border: 1px solid #E5EBE8;
        border-radius: 14px;
        padding: 12px 8px 4px 8px;
        box-shadow: 0 2px 10px rgba(15, 81, 50, 0.05);
        margin-bottom: 18px;
    }
    div[data-testid="stDataFrame"] { border: 1px solid #E5EBE8; border-radius: 12px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# CONSTANTES Y PALETAS DE COLORES
# ---------------------------------------------------------
USER_COLORS = {
    'Ruso': '#157347', 'Harry': '#2FA66B', 'BDI': '#3AAFB9',
    'Gian': '#0B3D27', 'Toto': '#5BC49A', 'Mariano': '#A9C9A4'
}
BROKER_COLORS = {
    'Balanz': '#0B3D66', 'BMB': '#3E92CC', 'IOL': '#D6336C', 'Inviu': '#2FA66B', 'Sin Broker': '#AEB6B2'
}
TIER_COLORS = {
    '0 a 50K USD': '#0F5132', '50 a 100K USD': '#2FA66B', '100k a 250k USD': '#3AAFB9',
    '250k a 500k USD': '#8FBF74', 'Mas de 500k USD': '#C9A227', 'Sin Etiqueta Monto': '#B9C2BD'
}

BROKERS = ['Balanz', 'BMB', 'IOL', 'Inviu']
TIERS = ['0 a 50K USD', '50 a 100K USD', '100k a 250k USD', '250k a 500k USD', 'Mas de 500k USD']
DAY_MAP = {
    'Monday': 'Lunes', 'Tuesday': 'Martes', 'Wednesday': 'Miércoles',
    'Thursday': 'Jueves', 'Friday': 'Viernes', 'Saturday': 'Sábado', 'Sunday': 'Domingo'
}
DAY_ORDER_LABORAL = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes']

MESES_ES_MAP = {
    1: '01 - Enero', 2: '02 - Febrero', 3: '03 - Marzo', 4: '04 - Abril',
    5: '05 - Mayo', 6: '06 - Junio', 7: '07 - Julio', 8: '08 - Agosto',
    9: '09 - Septiembre', 10: '10 - Octubre', 11: '11 - Noviembre', 12: '12 - Diciembre'
}
MESES_ORDEN = [MESES_ES_MAP[m] for m in range(1, 13)]
NOMBRE_MES = {1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril', 5: 'Mayo', 6: 'Junio',
              7: 'Julio', 8: 'Agosto', 9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'}

# Escala del mapa de calor en verdes BDI (de papel a verde institucional).
BDI_HEATSCALE = [
    [0.00, '#FFFFFF'], [0.12, '#EDF7F1'], [0.28, '#CFE9DA'], [0.45, '#9FD3B6'],
    [0.62, '#5FBB8C'], [0.78, '#2FA66B'], [0.90, '#157347'], [1.00, '#0B3D27']
]

# Etiquetas comerciales que no son broker ni segmento patrimonial.
# ORDEN = PRIORIDAD: la primera que matchea gana, así "Membresia PLUS" no cae en "Membresia".
SERVICIOS = ['Membresia PLUS', 'Membresia', 'Premium', 'Agro', 'Consultoria', '+1 Cuenta']
SERVICIO_COLORS = {'Membresia PLUS': '#0B3D27', 'Membresia': '#157347', 'Premium': '#C9A227',
                   'Agro': '#8FBF74', 'Consultoria': '#3AAFB9', '+1 Cuenta': '#2FA66B'}

# Estado comercial del contacto (clave para leer la conexión Comercial).
ESTADOS = ['Potencial Cliente', 'EX CLIENTE', 'no es cliente', 'No califica']

# Colores de reserva para asesores que aparezcan más adelante y no estén en USER_COLORS.
PALETA_ASESORES = ['#1F8A5C', '#3E92CC', '#C9A227', '#8FBF74', '#D6336C', '#0B3D66', '#5BC49A', '#A9C9A4']

# ===========================================================
# DESENLACE DEL LEAD (solo línea comercial)
# ===========================================================
# La distinción que define si el número comercial sirve o no:
#
#   GANA EL COMERCIAL (lead nuevo convertido):
#     «Membresia - Comercial»   → vendió una membresía
#     «Consultoria - Comercial» → vendió una consultoría
#     «Derivado a asesor»       → lo pasó a la mesa de asesores
#
#   NO ES LEAD (cliente que ya tenía el servicio y escribe por una consulta):
#     «Membresia», «Membresia BDI», «Membresia PLUS», «Consultoria»
#     Por eso existen las etiquetas "- Comercial": para no contar como ganado
#     a alguien que ya era cliente.
#
#   NO APLICA:
#     «No califica» → interés real que no llega a los mínimos requeridos.
#
# Todo lo demás (sin etiqueta o con cualquier otra) cae en "Sin definir".
# La comparación es por igualdad exacta sobre la etiqueta normalizada, así
# «Consultoria - Comercial» nunca se confunde con «Consultoria» a secas.
TAG_MEMBRESIA_COMERCIAL = 'membresiacomercial'
TAG_CONSULTORIA_COMERCIAL = 'consultoriacomercial'
TAGS_DERIVADO = ('derivado', 'derivadoaasesor', 'derivadoasesor', 'derivadoaasesores')
TAGS_CLIENTE_EXISTENTE = ('membresia', 'membresiabdi', 'membresiaplus', 'consultoria')
TAG_NO_CALIFICA = 'nocalifica'
# «Potencial Cliente» es la que el equipo usa en la práctica para el lead que
# todavía está en gestión (17 usos en el export del 03/11); las otras quedan
# por compatibilidad si alguien las escribe de otra forma.
TAGS_EN_PROCESO = ('enproceso', 'engestion', 'seguimiento', 'enseguimiento',
                   'potencialcliente', 'potencialclientes')
# El que fue cliente y se fue, o el que explícitamente no lo es, no son leads
# nuevos ni ganados: se separan para que no inflen ni el embudo ni la conversión.
TAGS_EX_CLIENTE = ('excliente', 'exclientes', 'noescliente', 'nocliente')

DES_MEMBRESIA = 'Membresía - Comercial'
DES_CONSULTORIA = 'Consultoría - Comercial'
DES_DERIVADO = 'Derivado a asesor'
DES_NO_CALIFICA = 'No califica'
DES_EN_PROCESO = 'En proceso'
DES_SIN_DEFINIR = 'Sin definir'
DES_CLIENTE = 'Consulta de cliente existente'

# Las tres que cuentan como lead ganado, en el orden en que se muestran en el embudo.
DESENLACES_GANADOS = [DES_MEMBRESIA, DES_CONSULTORIA, DES_DERIVADO]
DESENLACES = DESENLACES_GANADOS + [DES_NO_CALIFICA, DES_EN_PROCESO, DES_SIN_DEFINIR]
DESENLACE_COLORS = {
    DES_MEMBRESIA: '#0F5132', DES_CONSULTORIA: '#C9A227', DES_DERIVADO: '#3AAFB9',
    DES_NO_CALIFICA: '#D6336C', DES_EN_PROCESO: '#8FBF74', DES_SIN_DEFINIR: '#C9D2CE',
    DES_CLIENTE: '#B9C2BD'
}
COLOR_ETAPA_1 = '#157347'
COLOR_ETAPA_2 = '#5FBB8C'
COLOR_ETAPA_3 = '#2FA66B'

def normalizar_tag(texto):
    """'Membresía - Comercial' → 'membresiacomercial'. Inmune a acentos, guiones y espacios."""
    limpio = unicodedata.normalize('NFKD', str(texto)).encode('ascii', 'ignore').decode('ascii')
    return re.sub(r'[^a-z0-9]', '', limpio.lower())
ESTADO_COLORS = {'Potencial Cliente': '#C9A227', 'EX CLIENTE': '#AEB6B2', 'no es cliente': '#D6336C'}

# Conexiones (líneas de WhatsApp). Los colores se asignan por volumen en runtime,
# así una línea nueva se pinta sola sin tocar el código.
CONEXION_PALETA = ['#0F5132', '#C9A227', '#3AAFB9', '#8FBF74', '#D6336C', '#0B3D66', '#5BC49A']

# ===========================================================
# CALENDARIO DE PUBLICACIONES
# ===========================================================
# Una planilla más en la MISMA carpeta de Drive, con las fechas de lo que se
# publica (videos, reels, mailings). No cambia nada del vínculo con Drive: es
# una lectura adicional. Columnas esperadas, con nombres tolerantes:
#     fecha | titulo | canal
# Si el archivo no existe, la app funciona igual y lo dice.
EVENTOS_PATRONES = ('evento', 'publicacion', 'publicaciones', 'calendario')
EVENTOS_COLS = {
    'fecha': ('fecha', 'date', 'dia', 'día', 'fechapublicacion', 'fechadepublicacion'),
    'titulo': ('titulo', 'título', 'nombre', 'publicacion', 'publicación', 'contenido',
               'descripcion', 'descripción', 'que', 'qué'),
    'canal': ('canal', 'plataforma', 'medio', 'donde', 'dónde', 'red'),
}
# La ventana de cada publicación termina cuando empieza la siguiente: mientras
# no salga nada nuevo, lo que entra sigue siendo arrastre de lo último. No hay
# tope de días a propósito — todo se mide contra la línea de base, así que una
# ventana larga da observado ≈ esperado y el incremental tiende a cero solo.
# Un día se marca como pico solo si cumple LAS DOS condiciones:
#   - supera el umbral de Poisson sobre su propio día de semana, y
#   - el exceso en leads absolutos llega a este piso.
# Sin el piso, un sábado que pasa de 1 a 4 leads se marcaba como pico: tres
# personas de más no son una campaña. El piso es poco más de medio día normal.
PICO_EXCESO_MINIMO = 5
# Semanas mínimas de ese día de semana antes de confiar en una línea de base.
PICO_BASE_MINIMA = 3

# ===========================================================
# LOS DOS NEGOCIOS QUE ENTRAN POR LA MISMA PUERTA
# ===========================================================
# Un lead que escribe al comercial termina en uno de dos lugares distintos, y no
# son el mismo cliente ni el mismo negocio:
#
#   ASESORAMIENTO → se reasigna a la mesa de asesores. Opera por un broker y lo
#                   que busca es que le manejen la cartera. Ingreso recurrente
#                   por asesoramiento.
#   PRODUCTO      → compra una membresía o una consultoría al comercial, sin
#                   pasar a la mesa. Ingreso directo.
#
# Son excluyentes por construcción: la cascada de desenlaces evalúa primero las
# etiquetas de venta, así que un reasignado que además cerró producto cuenta
# como producto. Verificado sobre el export del 03/11: 0 casos ambiguos.
NEG_ASESORAMIENTO = 'Asesoramiento (broker)'
NEG_PRODUCTO = 'Membresía / Consultoría'
NEGOCIO_COLORS = {NEG_ASESORAMIENTO: '#3AAFB9', NEG_PRODUCTO: '#0F5132'}

def negocio_de(desenlace):
    """A cuál de los dos negocios pertenece un desenlace ganado."""
    if desenlace == DES_DERIVADO:
        return NEG_ASESORAMIENTO
    if desenlace in (DES_MEMBRESIA, DES_CONSULTORIA):
        return NEG_PRODUCTO
    return None

NOMBRE_A_NUM = {
    'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6,
    'julio': 7, 'agosto': 8, 'septiembre': 9, 'setiembre': 9, 'octubre': 10,
    'noviembre': 11, 'diciembre': 12
}

DRIVE_FOLDER_ID = "1CYKA6e2R_enmSVHpTrUdCFyGiZ_pKZH2"

# Lista de respaldo. Solo se usa si NO hay credenciales de Service Account.
ARCHIVOS_DRIVE_DIRECTOS = {
    '1 Enero.xlsx': '1zFNQvWpxMwlU_E-18WsTjsVa-E-14MkH',
    '2 Febrero.xlsx': '1unvZXggYzOB-xe-N1CeoYHTMz0QssfSj',
    '3 Marzo.xlsx': '1IUnaC_s51MHd2609yfcpUaxMhPcScxkp',
    '4 Abril.xlsx': '17Mmdng_JeNPXgHcOYlLK_2Edj8d3BQBt',
    '5 Mayo.xlsx': '1fkDQJejM25KzwiApnmRat_-IqdgKrdE0',
    '6 Junio.xlsx': '1ZBNevn_X5nBDQDBjHc7HrM1EaYQp2yn1',
    '7 Julio.xlsx': '1M_Ydu3-UGkcV8epF5UzjTLkXr03Jh6Gn',
    '8 Agosto (20/08).xlsx': '1VfXGVcWD9bfJrEYAALylDpyNqU1RizxM'
}

EXCLUIR_CONTACTOS = ['Soporte IOL', 'Caroline Pascuzzi - Soporte IOL', 'Caroline Pascuzzi - Soporte Inviu']

# ===========================================================
# JORNADA LABORAL BDI — 9:30 a 17:30, lunes a viernes, sin feriados AR.
# Todo tiempo de respuesta y de resolución se mide SOLO dentro de esta ventana.
# Para cambiar el horario, se tocan únicamente estas cuatro constantes.
# ===========================================================
HORARIO_INICIO = time(9, 30)
HORARIO_FIN = time(17, 30)
MINUTOS_JORNADA = ((HORARIO_FIN.hour * 60 + HORARIO_FIN.minute) -
                   (HORARIO_INICIO.hour * 60 + HORARIO_INICIO.minute))
HORAS_JORNADA = MINUTOS_JORNADA / 60.0
HORA_GRAF_INI = HORARIO_INICIO.hour          # 9  → primera franja del heatmap
HORA_GRAF_FIN = HORARIO_FIN.hour             # 17 → última franja del heatmap
HORARIO_TXT = f"{HORARIO_INICIO.strftime('%H:%M')} a {HORARIO_FIN.strftime('%H:%M')}"
ORIGEN_BUSDAY = np.datetime64('2020-01-01', 'D')

DATA_DIR = "./data_drive"
MANIFEST_PATH = os.path.join(DATA_DIR, "_manifest.json")
COLS_MINIMAS = ['createdAt', 'contactNumber']

# ID real de cada conversación en el export de Whaticket.
# OJO: 'chatId' NO sirve — es el hilo del contacto y se repite en todas sus conversaciones
# (en el export de enero: 1.934 conversationId únicos contra apenas 722 chatId).
COL_ID = 'conversationId'
COLS_DEDUP_FALLBACK = ['chatId', 'contactNumber', 'createdAt', 'firstSentMessageAt', 'user']

# -----------------------------------------------------------
# FUNCIONES AUXILIARES DE PRESENTACIÓN
# -----------------------------------------------------------
def apply_bdi_theme(fig, legend_below=False):
    """Tema visual BDI.

    OJO con el orden: esta función se llama DESPUÉS de armar cada gráfico, así que
    no debe tocar `textposition` — antes lo forzaba a 'auto' y pisaba el 'outside'
    de cada trace, lo que metía las etiquetas adentro de la barra y las achicaba
    hasta volverlas ilegibles. `uniformtext` con mode='show' impide ese encogido.
    """
    fig.update_layout(
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=15),
        title=dict(font=dict(color='#0F5132', size=20), x=0.01, xanchor='left'),
        xaxis=dict(title_font=dict(color='#3F4F49', size=15), tickfont=dict(color='#4A5D57', size=14),
                   gridcolor='#EAF0ED'),
        yaxis=dict(title_font=dict(color='#3F4F49', size=15), tickfont=dict(color='#4A5D57', size=14),
                   gridcolor='#EAF0ED'),
        legend=dict(
            title_font=dict(color='#0F5132', size=14), font=dict(color='#3F4F49', size=14),
            orientation='h' if legend_below else 'v', yanchor='top', y=-0.18 if legend_below else 1,
            xanchor='center' if legend_below else 'left', x=0.5 if legend_below else 1.02,
            bgcolor='rgba(0,0,0,0)'
        ),
        uniformtext=dict(minsize=13, mode='show'),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(t=70, b=55, l=60, r=50), bargap=0.28,
        hoverlabel=dict(bgcolor='#0F5132', font_color='white', font_size=14)
    )
    fig.update_traces(textfont=dict(size=15), selector=dict(type="bar"))
    fig.update_traces(textfont=dict(size=15), selector=dict(type="pie"))
    fig.update_traces(marker=dict(line=dict(color='#FFFFFF', width=2)), selector=dict(type="pie"))
    return fig

def section_header(tag, title, subtitle=None):
    sub_html = f'<p class="section-sub">{subtitle}</p>' if subtitle else ""
    st.markdown(f'<div class="section-tag">{tag}</div><h3 style="margin-top:0;">{title}</h3>{sub_html}', unsafe_allow_html=True)

def add_reference_line(fig, value, orientation='v', label='Promedio'):
    if pd.isna(value): return fig
    if orientation == 'v':
        fig.add_vline(x=value, line_width=2, line_dash="dot", line_color="#C9A227",
                      annotation_text=f"{label}: {value:.1f}", annotation_position="top right",
                      annotation_font=dict(color="#8A6D00", size=11))
    else:
        fig.add_hline(y=value, line_width=2, line_dash="dot", line_color="#C9A227",
                      annotation_text=f"{label}: {value:.1f}", annotation_position="top left",
                      annotation_font=dict(color="#8A6D00", size=11))
    return fig

def divider():
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# -----------------------------------------------------------
# FUNCIONES AUXILIARES DE DATOS
# -----------------------------------------------------------
def time_str_to_minutes(val):
    """'27:35:52' -> 1655.87 minutos. El CRM no rellena con ceros y las horas pueden pasar de 24."""
    if pd.isna(val):
        return np.nan
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return float(val)
    partes = str(val).strip().split(':')
    try:
        if len(partes) == 3:
            h, m, s = (int(p) for p in partes)
            return h * 60 + m + s / 60.0
        if len(partes) == 2:
            m, s = (int(p) for p in partes)
            return m + s / 60.0
    except (ValueError, TypeError):
        return np.nan
    return np.nan

def etiqueta_periodo(ts):
    """'2026-01 · Enero'. Incluye el año para que enero 2027 no se mezcle con enero 2026."""
    if pd.isna(ts):
        return 'Sin Período'
    return f"{ts.year}-{ts.month:02d} · {NOMBRE_MES[ts.month]}"

def extract_etiquetas(tag_str, catalogo):
    """Primera coincidencia gana, respetando el orden del catálogo.

    Evita que 'Membresia PLUS' se cuente además como 'Membresia'.
    """
    if pd.isna(tag_str):
        return []
    encontradas = []
    for bruta in str(tag_str).split(','):
        t = bruta.strip().lower()
        if not t:
            continue
        for etiqueta in catalogo:
            if etiqueta.lower() in t:
                if etiqueta not in encontradas:
                    encontradas.append(etiqueta)
                break
    return encontradas

def extract_brokers(tag_str):
    if pd.isna(tag_str): return []
    tags = [t.strip() for t in str(tag_str).split(',')]
    return [b for b in BROKERS if any(b.lower() == t.lower() or b.lower() in t.lower() for t in tags)]

def extract_tier(tag_str):
    if pd.isna(tag_str): return 'Sin Etiqueta Monto'
    tags = [t.strip() for t in str(tag_str).split(',')]
    for tier in TIERS:
        if any(tier.lower() in t.lower() for t in tags): return tier
    return 'Sin Etiqueta Monto'

def extract_month_from_filename(filename):
    fn = str(filename).lower()
    for name, num in NOMBRE_A_NUM.items():
        if name in fn:
            return MESES_ES_MAP[num]
    match = re.search(r'(\b\d{1,2}\b)', fn)
    if match:
        num = int(match.group(1))
        if 1 <= num <= 12:
            return MESES_ES_MAP[num]
    return 'Mes No Especificado'

def col_segura(df, nombre):
    """Devuelve la columna si existe; si no, una serie de NaN del mismo largo."""
    if nombre in df.columns:
        return df[nombre]
    return pd.Series(np.nan, index=df.index)

def nombre_seguro(nombre):
    return re.sub(r'[\\/:*?"<>|]', '_', str(nombre))

def es_xlsx_valido(path):
    """Un .xlsx real es un ZIP: empieza con 'PK'. Descarta HTML de error de Drive."""
    try:
        if os.path.getsize(path) < 5000:
            return False
        with open(path, 'rb') as f:
            return f.read(2) == b'PK'
    except OSError:
        return False


# -----------------------------------------------------------
# TIEMPOS EN HORARIO LABORAL
# -----------------------------------------------------------
def feriados_np(anios):
    try:
        fer = holidays.AR(years=sorted({int(a) for a in anios if a and a > 2000}))
        return np.array(sorted(fer.keys()), dtype='datetime64[D]')
    except Exception:
        return np.array([], dtype='datetime64[D]')

def _minutos_acumulados(ts, feriados):
    """Minutos de jornada transcurridos desde ORIGEN_BUSDAY hasta cada timestamp.

    Un chat que entra a las 20:00 cuenta como si hubiese llegado al cierre: el reloj
    laboral arranca recién a las 9:30 del siguiente día hábil.
    """
    fechas = ts.dt.normalize().values.astype('datetime64[D]')
    dias_previos = np.busday_count(ORIGEN_BUSDAY, fechas, holidays=feriados).astype(float)
    habil = np.is_busday(fechas, holidays=feriados)
    minuto_del_dia = (ts.dt.hour * 60 + ts.dt.minute + ts.dt.second / 60.0).values
    desde_apertura = minuto_del_dia - (HORARIO_INICIO.hour * 60 + HORARIO_INICIO.minute)
    dentro = np.clip(desde_apertura, 0, MINUTOS_JORNADA)
    dentro = np.where(habil, dentro, 0.0)
    return dias_previos * MINUTOS_JORNADA + dentro

def minutos_laborales(inicio, fin, feriados):
    """Minutos de jornada entre dos timestamps. NaN si falta alguno."""
    out = pd.Series(np.nan, index=inicio.index, dtype='float64')
    mask = inicio.notna() & fin.notna()
    if not mask.any():
        return out
    a = _minutos_acumulados(inicio[mask], feriados)
    b = _minutos_acumulados(fin[mask], feriados)
    out.loc[mask] = np.clip(b - a, 0, None)
    return out

def en_horario_laboral(ts, feriados):
    """True si el timestamp cae dentro de la jornada de un día hábil."""
    res = pd.Series(False, index=ts.index)
    mask = ts.notna()
    if not mask.any():
        return res
    t = ts[mask]
    fechas = t.dt.normalize().values.astype('datetime64[D]')
    habil = np.is_busday(fechas, holidays=feriados)
    minuto = (t.dt.hour * 60 + t.dt.minute).values
    apertura = HORARIO_INICIO.hour * 60 + HORARIO_INICIO.minute
    cierre = HORARIO_FIN.hour * 60 + HORARIO_FIN.minute
    res.loc[mask] = habil & (minuto >= apertura) & (minuto < cierre)
    return res

# -----------------------------------------------------------
# CAPA 1 · CONEXIÓN Y LISTADO DE ARCHIVOS EN DRIVE
# -----------------------------------------------------------
@st.cache_resource(show_spinner=False)
def servicio_drive():
    """Cliente autenticado de Drive, o None si no hay credenciales.

    Se usa TANTO para listar como para descargar. Descargar con las mismas
    credenciales evita tener que compartir cada planilla como pública:
    alcanza con que la carpeta esté compartida con la Service Account.
    """
    try:
        tiene_sa = "gcp_service_account" in st.secrets
    except Exception:
        return None
    if not tiene_sa:
        return None
    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        creds = service_account.Credentials.from_service_account_info(
            st.secrets["gcp_service_account"],
            scopes=['https://www.googleapis.com/auth/drive.readonly']
        )
        return build('drive', 'v3', credentials=creds, cache_discovery=False)
    except Exception:
        return None

@st.cache_data(ttl=120, show_spinner=False)
def listar_archivos_drive():
    """Devuelve (archivos, log, listado_en_vivo).

    `listado_en_vivo` indica si la lista vino de la API. Si es False estamos con la
    lista fija de respaldo y NO se debe borrar nada local: la carpeta podría tener
    planillas que el respaldo desconoce.
    """
    log, archivos = [], {}
    service = servicio_drive()

    if service is None:
        log.append(("warn", "No hay credenciales `gcp_service_account` cargadas: "
                            "no se detectan archivos nuevos de forma automática."))
    else:
        try:
            page_token = None
            hojas_google = []
            while True:
                res = service.files().list(
                    q=f"'{DRIVE_FOLDER_ID}' in parents and trashed=false",
                    fields="nextPageToken, files(id, name, modifiedTime, mimeType)",
                    pageSize=200,
                    pageToken=page_token,
                    supportsAllDrives=True,
                    includeItemsFromAllDrives=True
                ).execute()
                for item in res.get('files', []):
                    mime = item.get('mimeType', '')
                    es_xlsx = item['name'].lower().endswith('.xlsx')
                    # Drive puede convertir un .xlsx subido en Hoja de cálculo de Google.
                    # Esas NO terminan en .xlsx y quedaban invisibles: hay que exportarlas.
                    es_sheet = mime == 'application/vnd.google-apps.spreadsheet'
                    if not (es_xlsx or es_sheet):
                        continue
                    nombre = item['name'] if es_xlsx else f"{item['name']}.xlsx"
                    if nombre in archivos:   # colisión entre una Sheet y un .xlsx del mismo nombre
                        nombre = f"{item['name']} ({item['id'][:6]}).xlsx"
                    archivos[nombre] = {'id': item['id'], 'modified': item.get('modifiedTime'),
                                        'mime': mime, 'sheet': es_sheet}
                    if es_sheet:
                        hojas_google.append(item['name'])
                page_token = res.get('nextPageToken')
                if not page_token:
                    break

            log.append(("ok", f"Drive API conectada · {len(archivos)} planillas detectadas en la carpeta."))
            if hojas_google:
                log.append(("ok", f"{len(hojas_google)} archivo(s) son Hojas de cálculo de Google "
                                  f"({', '.join(hojas_google)}): se exportan a .xlsx al vuelo."))
            if archivos:
                return archivos, log, True
            log.append(("error", "La carpeta respondió vacía. Verificá que esté compartida "
                                 "con el mail de la Service Account."))
        except Exception as e:
            log.append(("error", f"Falló el listado de Drive → {type(e).__name__}: {e}"))

    archivos = {n: {'id': i, 'modified': None, 'mime': '', 'sheet': False}
                for n, i in ARCHIVOS_DRIVE_DIRECTOS.items()}
    log.append(("warn", f"Usando la lista fija de {len(archivos)} IDs. Las planillas nuevas de Drive "
                        "no aparecen hasta configurar la Service Account."))
    return archivos, log, False

# -----------------------------------------------------------
# CAPA 2 · DESCARGA Y SINCRONIZACIÓN LOCAL
# -----------------------------------------------------------
def _bajar_con_api(service, meta, destino):
    """Descarga autenticada. No requiere que el archivo sea público."""
    from googleapiclient.http import MediaIoBaseDownload
    if meta.get('sheet'):
        pedido = service.files().export_media(
            fileId=meta['id'],
            mimeType='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    else:
        pedido = service.files().get_media(fileId=meta['id'], supportsAllDrives=True)
    with io.FileIO(destino, 'wb') as fh:
        bajador = MediaIoBaseDownload(fh, pedido, chunksize=5 * 1024 * 1024)
        terminado = False
        while not terminado:
            _, terminado = bajador.next_chunk()

def sincronizar_archivos(archivos, forzar=False, listado_en_vivo=False):
    """Descarga a un archivo temporal y solo reemplaza la copia buena si el .xlsx es válido.

    Regla de oro: nunca dejar al usuario sin datos. Si una descarga falla y existe una
    copia local previa, esa copia se conserva y se avisa.
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    log = []
    service = servicio_drive()

    manifest = {}
    if os.path.exists(MANIFEST_PATH):
        try:
            with open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
                manifest = json.load(f)
        except Exception:
            manifest = {}

    esperados = set()

    for nombre, meta in archivos.items():
        safe = nombre_seguro(nombre)
        esperados.add(safe)
        path = os.path.join(DATA_DIR, safe)
        tmp = path + ".descarga"
        remoto = meta.get('modified')
        local = manifest.get(safe, {})
        hay_copia = es_xlsx_valido(path)

        al_dia = (
            hay_copia
            and local.get('id') == meta['id']
            and (remoto is None or local.get('modified') == remoto)
        )
        if al_dia and not forzar:
            continue

        error = None
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
            if service is not None:
                _bajar_con_api(service, meta, tmp)
            else:
                # Sin credenciales solo queda gdown, que exige el archivo público.
                if gdown.download(id=meta['id'], output=tmp, quiet=True) is None:
                    error = ("La descarga anónima falló. Sin Service Account, el archivo "
                             "tiene que estar compartido como «Cualquiera con el enlace».")
            if error is None and not es_xlsx_valido(tmp):
                error = "Lo descargado no es un .xlsx válido."
        except Exception as e:
            error = f"{type(e).__name__}: {e}"

        if error is None:
            os.replace(tmp, path)          # reemplazo atómico: recién acá se pisa la copia buena
            manifest[safe] = {'id': meta['id'], 'modified': remoto,
                              'descargado': datetime.now().strftime('%d/%m/%Y %H:%M')}
            log.append(("ok", f"«{nombre}» descargado / actualizado."))
        else:
            if os.path.exists(tmp):
                os.remove(tmp)
            if hay_copia:
                log.append(("warn", f"«{nombre}»: no se pudo actualizar ({error}). "
                                    "Se mantiene la copia local anterior."))
            else:
                log.append(("error", f"«{nombre}»: {error}"))

    # Limpieza SOLO con listado en vivo: con la lista fija borraríamos planillas legítimas.
    if listado_en_vivo:
        for f in glob.glob(os.path.join(DATA_DIR, "*.xlsx")):
            base = os.path.basename(f)
            if base not in esperados:
                try:
                    os.remove(f)
                    manifest.pop(base, None)
                    log.append(("warn", f"«{base}» ya no está en Drive: se eliminó la copia local."))
                except OSError:
                    pass

    try:
        with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, ensure_ascii=False)
    except Exception:
        pass

    return log, manifest

def firma_local():
    """Huella de los archivos locales. Cambia cuando cambia cualquier planilla → invalida el caché."""
    out = []
    for f in sorted(glob.glob(os.path.join(DATA_DIR, "*.xlsx"))):
        out.append((os.path.basename(f), os.path.getsize(f), int(os.path.getmtime(f))))
    return tuple(out)

# -----------------------------------------------------------
# CAPA 3 · LECTURA Y PROCESAMIENTO
# -----------------------------------------------------------
@st.cache_data(show_spinner="Leyendo planillas…")
def es_archivo_eventos(nombre):
    """El calendario de publicaciones vive en la misma carpeta que los exports."""
    base = normalizar_tag(os.path.splitext(nombre)[0])
    return any(p in base for p in EVENTOS_PATRONES)

def leer_planillas(firma):
    dfs, log = [], []
    for nombre, _, _ in firma:
        # El calendario de publicaciones no es un export del CRM. Se saltea en
        # silencio: sin esto, caería en el control de columnas mínimas y
        # ensuciaría el log con un error que no es un error.
        if es_archivo_eventos(nombre):
            continue
        path = os.path.join(DATA_DIR, nombre)
        try:
            d = pd.read_excel(path)
        except Exception as e:
            log.append(("error", f"«{nombre}» no se pudo abrir → {type(e).__name__}: {e}"))
            continue
        if d.empty:
            log.append(("warn", f"«{nombre}» está vacío."))
            continue
        faltantes = [c for c in COLS_MINIMAS if c not in d.columns]
        if faltantes:
            log.append(("error", f"«{nombre}» no tiene las columnas {faltantes}. Se omite (¿cambió el export del CRM?)."))
            continue
        d['archivo_origen'] = nombre
        d['mes_archivo'] = extract_month_from_filename(nombre)
        dfs.append(d)
        log.append(("ok", f"«{nombre}»: {len(d):,} filas leídas."))
    if not dfs:
        return pd.DataFrame(), log
    return pd.concat(dfs, ignore_index=True), log

@st.cache_data(show_spinner=False)
def leer_eventos(firma):
    """Calendario de publicaciones desde la planilla de Drive.

    Tolerante a propósito: lo va a editar gente distinta a mano. Acepta variantes
    del nombre de cada columna, fechas en cualquier formato que pandas entienda,
    y filas a medio llenar. Lo que no se entiende se descarta avisando cuál fila,
    en vez de romper el tablero entero.
    """
    log = []
    for nombre, _, _ in firma:
        if not es_archivo_eventos(nombre):
            continue
        try:
            d = pd.read_excel(os.path.join(DATA_DIR, nombre))
        except Exception as e:
            log.append(("error", f"«{nombre}» no se pudo abrir → {type(e).__name__}: {e}"))
            continue

        mapa = {}
        for destino, variantes in EVENTOS_COLS.items():
            for c in d.columns:
                if normalizar_tag(c) in [normalizar_tag(v) for v in variantes]:
                    mapa[c] = destino
                    break
        d = d.rename(columns=mapa)
        if 'fecha' not in d.columns:
            log.append(("error", f"«{nombre}» no tiene una columna de fecha reconocible. "
                                 f"Columnas encontradas: {list(d.columns)[:6]}. "
                                 "Renombrá la de fechas a «fecha»."))
            continue

        d['fecha'] = pd.to_datetime(d['fecha'], errors='coerce', dayfirst=True)
        malas = int(d['fecha'].isna().sum())
        d = d[d['fecha'].notna()].copy()
        if malas:
            log.append(("warn", f"«{nombre}»: {malas} fila(s) con fecha ilegible, se omiten."))
        if d.empty:
            log.append(("warn", f"«{nombre}» no tiene ninguna fila con fecha válida."))
            continue

        d['titulo'] = (d['titulo'].astype(str).str.strip() if 'titulo' in d.columns
                       else 'Publicación')
        d.loc[d['titulo'].isin(['', 'nan', 'None']), 'titulo'] = 'Publicación'
        d['canal'] = (d['canal'].astype(str).str.strip() if 'canal' in d.columns else '')
        d.loc[d['canal'].isin(['nan', 'None']), 'canal'] = ''
        d['dia'] = d['fecha'].dt.normalize()
        d = d.sort_values('fecha').reset_index(drop=True)
        log.append(("ok", f"Calendario «{nombre}»: {len(d)} publicación(es) cargadas."))
        return d[['fecha', 'dia', 'titulo', 'canal']], log

    log.append(("warn", "No hay calendario de publicaciones en la carpeta de Drive. "
                        "Subí un «eventos.xlsx» con columnas fecha, titulo y canal para "
                        "poder marcar los días en el gráfico."))
    return pd.DataFrame(columns=['fecha', 'dia', 'titulo', 'canal']), log

# ===========================================================
# CAPA 2 BIS · LECTURA EN VIVO POR LA API DE WHATICKET
# ===========================================================
# Qué se puede y qué no, leído de la especificación OpenAPI 1.0.0:
#
#   SÍ se puede                        Endpoint
#   · etiquetas por contacto           GET /contacts   (tags completas, filtro de fecha)
#   · qué línea y qué asesor           GET /tickets    (connectionExternalId, userId)
#   · cuándo escribió cada contacto    GET /tickets    (createdAt)
#   · ausencias del equipo             GET /reports/away-periods
#   · agregados oficiales              GET /reports/conversations
#
#   NO se puede
#   · tiempos de primera respuesta y de resolución  → no están en ningún endpoint
#   · el conversationId real (un ticket que reabre son varias conversaciones)
#   · isNewContact / startedByContact / resolvedByInactivity
#
# Por eso esto NO reemplaza el Excel: alimenta el análisis COMERCIAL, que se
# calcula por contacto, etiqueta, línea y fecha. Todo lo de velocidad y SLA de
# asesores sigue saliendo de las planillas.
#
# La API devuelve las etiquetas como lista de objetos; acá se arman como el
# string separado por comas que ya usa el resto del código, para poder
# reutilizar procesar() y analizar_captacion() sin tocarlas.
WK_BASE = "https://api.whaticket.com/api/v1"
WK_TIMEOUT = 30
WK_PAGINAS_MAX = 80          # tope duro: 80 páginas x 100 = 8.000 registros

def wk_token():
    """Token desde los secrets de Streamlit. Nunca desde el código ni el repo."""
    try:
        t = st.secrets.get("WHATICKET_TOKEN", "")
    except Exception:
        t = ""
    return str(t).strip() or None

def wk_get(path, params=None):
    """Una llamada a la API. Devuelve (json, error_legible)."""
    import requests
    tok = wk_token()
    if not tok:
        return None, ("Falta `WHATICKET_TOKEN` en los secrets de la app. "
                      "Agregalo en Settings → Secrets.")
    try:
        r = requests.get(f"{WK_BASE}{path}",
                         headers={"Authorization": f"Bearer {tok}",
                                  "Accept": "application/json"},
                         params=params or {}, timeout=WK_TIMEOUT)
    except Exception as e:
        return None, f"No se pudo llegar a la API → {type(e).__name__}: {e}"
    if r.status_code == 401:
        return None, "El token no es válido o fue revocado (401)."
    if r.status_code == 403:
        return None, (f"El token no tiene permiso para `{path}` (403). "
                      "Revisá el perfil asociado en Whaticket.")
    if r.status_code == 429:
        return None, "Demasiadas llamadas seguidas (429). Esperá un minuto."
    if r.status_code >= 400:
        return None, f"La API respondió {r.status_code} en `{path}`: {r.text[:200]}"
    try:
        return r.json(), None
    except Exception:
        return None, f"La respuesta de `{path}` no es JSON válido."

@st.cache_data(ttl=600, show_spinner=False)
def wk_me():
    return wk_get("/me")

@st.cache_data(ttl=600, show_spinner=False)
def wk_catalogos():
    """Nombres de conexiones y usuarios, para no mostrar uuids en pantalla."""
    cx, e1 = wk_get("/connections")
    us, e2 = wk_get("/users")
    conex = {c['id']: c.get('name', c['id']) for c in (cx or {}).get('connections', [])}
    usrs = {u['id']: u.get('name', u['id']) for u in (us or {}).get('users', [])}
    return conex, usrs, [e for e in (e1, e2) if e]

@st.cache_data(ttl=600, show_spinner="Trayendo contactos y etiquetas…")
def wk_contactos(desde=None, hasta=None):
    """Todos los contactos con sus etiquetas, paginando de a 100.

    Las etiquetas se concatenan con coma para que queden idénticas a la columna
    `tags` del Excel, y así todo el parseo que ya existe funciona igual.
    """
    filas, pagina, errores = [], 1, []
    while pagina <= WK_PAGINAS_MAX:
        p = {"pageNumber": pagina}
        if desde:
            p["dateFrom"] = str(desde)
        if hasta:
            p["dateTo"] = str(hasta)
        datos, err = wk_get("/contacts", p)
        if err:
            errores.append(err)
            break
        lote = datos.get("contacts", [])
        for c in lote:
            filas.append({
                "contactNumber": str(c.get("number") or "").strip(),
                "contactName": c.get("name") or "Sin Nombre",
                "contacto_creado": c.get("createdAt"),
                "tags": ", ".join(t.get("name", "") for t in (c.get("tags") or [])
                                  if t.get("name")),
            })
        if not datos.get("hasMore") or not lote:
            break
        pagina += 1
    return pd.DataFrame(filas), errores

@st.cache_data(ttl=600, show_spinner="Trayendo chats…")
def wk_tickets(desde_iso):
    """Chats paginados hacia atrás hasta cubrir el período pedido.

    `/tickets` no tiene filtro de fecha: se pagina por cursor sobre `updatedAt`
    descendente y se corta cuando ya pasamos la fecha de inicio. Por eso conviene
    pedir ventanas cortas: para 30 días suelen alcanzar unas pocas páginas.
    """
    filas, cursor, errores, paginas = [], None, [], 0
    corte = pd.to_datetime(desde_iso, utc=True, errors='coerce')
    while paginas < WK_PAGINAS_MAX:
        p = {"status": "open,pending,closed"}
        if cursor:
            p["cursorUpdatedAt"], p["cursorId"] = cursor
        datos, err = wk_get("/tickets", p)
        if err:
            errores.append(err)
            break
        lote = datos.get("tickets", [])
        if not lote:
            break
        for t in lote:
            cont = t.get("contact") or {}
            filas.append({
                "ticketId": t.get("id"),
                "contactNumber": str(cont.get("number") or "").strip(),
                "contactName": cont.get("name") or "Sin Nombre",
                "connectionId": t.get("connectionExternalId"),
                "userId": t.get("userId"),
                "createdAt": t.get("createdAt"),
                "updatedAt": t.get("updatedAt"),
                "status": t.get("status"),
            })
        paginas += 1
        ult = lote[-1]
        # El corte mira updatedAt porque es el orden del cursor; createdAt puede
        # ser mucho más viejo en un chat que se reabrió hace poco.
        if pd.notna(corte) and pd.to_datetime(ult.get("updatedAt"), utc=True,
                                              errors='coerce') < corte:
            break
        if not datos.get("hasMore"):
            break
        cursor = (ult.get("updatedAt"), ult.get("id"))
    if paginas >= WK_PAGINAS_MAX:
        errores.append(f"Se cortó en {WK_PAGINAS_MAX} páginas ({WK_PAGINAS_MAX*100:,} chats). "
                       "Pedí un período más corto.")
    return pd.DataFrame(filas), errores

def wk_armar_df(tickets, contactos, conex, usrs):
    """Arma una tabla con la MISMA forma que el Excel, para que todo el
    procesamiento que ya existe la consuma sin cambios.

    Las columnas que la API no expone (tiempos de respuesta y resolución) quedan
    vacías a propósito: es preferible un hueco declarado a un número inventado.
    """
    if tickets.empty:
        return pd.DataFrame()
    d = tickets.copy()
    if not contactos.empty:
        d = d.merge(contactos[["contactNumber", "tags"]].drop_duplicates("contactNumber"),
                    on="contactNumber", how="left")
    else:
        d["tags"] = None
    d["conversationId"] = d["ticketId"]       # un ticket = una conversación acá
    d["chatId"] = d["ticketId"]
    d["connection"] = d["connectionId"].map(conex).fillna(d["connectionId"])
    d["user"] = d["userId"].map(usrs)
    for c in ("firstSentMessageAt", "resolvedAt", "assignedAt", "leftChatbotAt",
              "responseTime", "workingHoursResponseTime", "resolutionTime",
              "workingHoursResolutionTime", "csat", "conversationTags",
              "isNewContact", "startedByContact", "resolvedByInactivity",
              "department", "queue"):
        if c not in d.columns:
            d[c] = np.nan
    d["archivo_origen"] = "[API] Whaticket en vivo"
    d["mes_archivo"] = None
    return d

def dias_habiles_efectivos(serie_fechas):
    """Días hábiles reales de los meses presentes, respetando meses parciales.

    Evita el error de tomar min→max cuando se filtran meses no contiguos
    (ej. enero + agosto no son 8 meses de días hábiles).
    """
    fechas = serie_fechas.dropna()
    if fechas.empty:
        return 1
    anios = sorted({int(a) for a in fechas.dt.year.unique() if a > 2000})
    feriados = holidays.AR(years=anios) if anios else holidays.AR()
    dias = set()
    for _, grupo in fechas.groupby(fechas.dt.to_period('M')):
        for d in pd.date_range(grupo.min().date(), grupo.max().date()):
            if d.weekday() < 5 and d.date() not in feriados:
                dias.add(d.date())
    return max(len(dias), 1)


# -----------------------------------------------------------
# ANÁLISIS DE CAPTACIÓN (líneas comerciales / top of funnel)
# -----------------------------------------------------------
# El tramo "Sin respuesta" se eliminó a propósito: una conversación que se acepta y se
# resuelve sin contestar suele ser un "gracias" de la noche anterior, no una falla de
# atención. Contarla como tal inflaba el indicador. El semáforo se calcula ahora sobre
# las conversaciones que sí tuvieron respuesta, y la base se declara al pie.
TRAMOS_FRT = [
    ('Menos de 5 min', 0, 5, '#0F5132'),
    ('5 a 15 min', 5, 15, '#2FA66B'),
    ('15 a 60 min', 15, 60, '#8FBF74'),
    ('Más de 60 min', 60, np.inf, '#C9A227'),
]
TRAMO_COLORS = {t[0]: t[3] for t in TRAMOS_FRT}
ORDEN_TRAMOS = [t[0] for t in TRAMOS_FRT]

def clasificar_tramo(frt):
    if pd.isna(frt):
        return None
    for nombre, desde, hasta, _ in TRAMOS_FRT:
        if desde <= frt < hasta:
            return nombre
    return 'Más de 60 min'

def analizar_captacion(df_linea, df_historia, linea):
    """Convierte las conversaciones de una línea de captación en una tabla de LEADS.

    Un lead = un contacto único. Se clasifica contra el historial completo de las
    OTRAS líneas para separar tres cosas que no son lo mismo:
      - Lead nuevo sin derivar todavía
      - Lead derivado (después aparece hablando con un asesor)
      - Cliente que ya existía y escribió al número equivocado (no es captación)
    """
    if df_linea.empty:
        return pd.DataFrame()

    otras = df_historia[df_historia['conexion'] != linea]
    primera_otra = otras.groupby('contactNumber')['createdAt_dt'].min()

    filas = []
    for contacto, g in df_linea.groupby('contactNumber'):
        g = g.sort_values('createdAt_dt')
        primer_chat = g['createdAt_dt'].min()
        frt = g['FRT_min'].min()          # el mejor intento de respuesta al lead
        ref = primera_otra.get(contacto, pd.NaT)

        if pd.notna(ref) and ref < primer_chat:
            estado = 'Ya era cliente'
            horas = np.nan
        elif pd.notna(ref) and ref > primer_chat:
            estado = 'Derivado a asesores'
            horas = (ref - primer_chat).total_seconds() / 3600
        else:
            estado = 'Sin derivar'
            horas = np.nan

        # Desenlace comercial. Se juntan las etiquetas de TODAS las conversaciones del
        # lead: la etiqueta de cierre se carga al final de la charla, no en el primer chat.
        crudas = [t.strip() for x in g['tags'].dropna().astype(str) for t in x.split(',') if t.strip()]
        normalizadas = {normalizar_tag(t) for t in crudas}

        # Momento exacto del desenlace. Para las etiquetas de venta es la primera
        # conversación del lead que la lleva; para la derivación, el primer chat
        # en la línea de asesores. Se guarda aparte de la fecha de entrada porque
        # el gráfico de atribución fecha todo por ENTRADA: lo que trae un video es
        # gente que escribe, y el cierre llega después.
        def _cuando(tag):
            hit = g[g['tags'].fillna('').astype(str).map(
                lambda s: tag in {normalizar_tag(t) for t in s.split(',') if t.strip()})]
            return hit['createdAt_dt'].min() if len(hit) else pd.NaT

        if TAG_MEMBRESIA_COMERCIAL in normalizadas:
            desenlace = DES_MEMBRESIA
            cuando = _cuando(TAG_MEMBRESIA_COMERCIAL)
        elif TAG_CONSULTORIA_COMERCIAL in normalizadas:
            desenlace = DES_CONSULTORIA
            cuando = _cuando(TAG_CONSULTORIA_COMERCIAL)
        elif normalizadas & set(TAGS_CLIENTE_EXISTENTE):
            # Ya tenía membresía o consultoría: escribe por una consulta, no es un lead.
            desenlace = DES_CLIENTE
            cuando = pd.NaT
        elif normalizadas & set(TAGS_EX_CLIENTE):
            # «EX CLIENTE» / «no es cliente»: tampoco es un lead nuevo captado.
            desenlace = DES_CLIENTE
            cuando = pd.NaT
        elif TAG_NO_CALIFICA in normalizadas:
            desenlace = DES_NO_CALIFICA
            cuando = pd.NaT
        elif (normalizadas & set(TAGS_DERIVADO)) or estado == 'Derivado a asesores':
            # Vale la etiqueta manual o la evidencia: el contacto aparece después
            # conversando en la línea de asesores.
            desenlace = DES_DERIVADO
            cuando = ref if estado == 'Derivado a asesores' else pd.NaT
        elif normalizadas & set(TAGS_EN_PROCESO):
            # Conversación abierta: todavía no se decidió. No es lo mismo que no etiquetar.
            desenlace = DES_EN_PROCESO
            cuando = pd.NaT
        else:
            desenlace = DES_SIN_DEFINIR
            cuando = pd.NaT

        # Monto y broker se toman de la UNIÓN de etiquetas del contacto: el perfil
        # suele cargarse en una conversación distinta de la que lleva el cierre.
        tiers_lead = [t for t in TIERS if normalizar_tag(t) in normalizadas]
        brokers_lead = sorted({b for x in g['brokers'].dropna()
                               for b in (x if isinstance(x, (list, tuple, set)) else [x])
                               if str(b).strip()})

        filas.append({
            'contactNumber': contacto,
            'contactName': g['contactName'].iloc[0],
            'Asesor': g['user'].mode()[0] if not g['user'].mode().empty else g['user'].iloc[0],
            'Primer Chat': primer_chat,
            'Conversaciones': g[COL_ID].nunique(),
            'FRT_min': frt,
            'Tramo': clasificar_tramo(frt),
            'Respondido': pd.notna(frt),
            'Estado': estado,
            'Desenlace': desenlace,
            'Fecha Desenlace': cuando,
            'Horas a Desenlace': ((cuando - primer_chat).total_seconds() / 3600
                                  if pd.notna(cuando) and pd.notna(primer_chat) else np.nan),
            'Monto': tiers_lead[0] if tiers_lead else 'Sin dato',
            'Broker': brokers_lead[0] if brokers_lead else 'Sin dato',
            'Etiquetas': ', '.join(sorted(set(crudas))),
            'Horas a Derivación': horas,
            'hora_ingreso': primer_chat.hour if pd.notna(primer_chat) else np.nan,
            'fecha': primer_chat.date() if pd.notna(primer_chat) else None,
            'fuera_horario': not bool(g['en_horario'].iloc[0]),
            'FRT_real': g['FRT_real_min'].min(),
        })
    return pd.DataFrame(filas)


def metricas_usuario_linea(df_linea, etiqueta_linea=None):
    """Métricas de cada asesor DENTRO de una sola línea.

    Nunca se mezclan conexiones: un mismo asesor rinde distinto en la línea de cartera
    que en la comercial, y promediarlas esconde las dos cosas.
    """
    if df_linea.empty:
        return pd.DataFrame()
    total = df_linea[COL_ID].nunique()
    dias = dias_habiles_efectivos(df_linea['createdAt_dt'])
    m = df_linea.groupby('user').agg(
        Chats=(COL_ID, 'nunique'),
        Contactos=('contactNumber', 'nunique'),
        FRT_Mediano=('FRT_min', 'median'),
        FRT_p90=('FRT_min', lambda s: s.quantile(0.9)),
        Resolucion_Mediana=('res_time_wh_min', 'median'),
        Nuevos=('isNewContact', 'sum'),
    ).reset_index()
    m['% de la Línea'] = m['Chats'] / total * 100 if total else np.nan
    m['Chats/Día'] = m['Chats'] / dias if dias else np.nan
    m['Chats/Contacto'] = m['Chats'] / m['Contactos']
    if etiqueta_linea is not None:
        m.insert(1, 'Conexión', etiqueta_linea)
    return m.sort_values('Chats', ascending=False)

def metricas_usuario_por_conexion(df):
    """Una fila por asesor y conexión."""
    partes = [metricas_usuario_linea(g, conexion) for conexion, g in df.groupby('conexion')]
    partes = [p for p in partes if not p.empty]
    if not partes:
        return pd.DataFrame()
    return pd.concat(partes, ignore_index=True).sort_values(['Conexión', 'Chats'], ascending=[True, False])

def _lineas_con_volumen(df):
    """Conexiones con volumen suficiente para analizarse como una línea.

    Sin este filtro, UNA fila suelta sin connectionId se convierte en una
    "conexión" con 100% de contactos nuevos y le gana la detección de captación
    a la línea comercial real. Pasó con el export del 03/11: una fila con
    connectionId vacío daba isNewContact=1.0 contra el 0.66 del comercial, y toda
    la solapa comercial habría analizado esa única conversación.
    """
    if df.empty or 'conexion' not in df.columns:
        return pd.Series(dtype=int)
    vol = df.groupby('conexion')[COL_ID].nunique()
    vol = vol[vol.index != 'Sin Conexión']
    piso = max(10, int(0.005 * df[COL_ID].nunique()))
    return vol[vol >= piso] if (vol >= piso).any() else vol

def detectar_linea_captacion(df):
    """La línea con mayor proporción de contactos nuevos es, por definición, la de captación."""
    vol = _lineas_con_volumen(df)
    if vol.empty:
        return None
    cand = df[df['conexion'].isin(vol.index)]
    return cand.groupby('conexion')['isNewContact'].mean().sort_values(ascending=False).index[0]

def detectar_linea_principal(df):
    """La línea de cartera: la de mayor volumen de conversaciones."""
    vol = _lineas_con_volumen(df)
    return None if vol.empty else vol.sort_values(ascending=False).index[0]

def resumen_por_conexion(df):
    """Métricas normalizadas por línea. Cada conexión se mide sobre SUS días activos,
    porque una línea nueva arranca a mitad de mes y el volumen crudo no es comparable."""
    filas = []
    for conexion, g in df.groupby('conexion'):
        conv = g[COL_ID].nunique()
        contactos = g['contactNumber'].nunique()
        dias = dias_habiles_efectivos(g['createdAt_dt'])
        filas.append({
            'Conexión': conexion,
            'Conversaciones': conv,
            'Contactos': contactos,
            'Chats/Contacto': conv / contactos if contactos else np.nan,
            'Días Hábiles': dias,
            'Chats/Día': conv / dias if dias else np.nan,
            '% Nuevos': g['isNewContact'].mean() * 100,
            'FRT Mediano': g['FRT_min'].median(),
            'Resolución Mediana': g['res_time_wh_min'].median(),
            '% Inicia Cliente': g['startedByContact'].mean() * 100,
            'Desde': g['createdAt_dt'].min(),
            'Hasta': g['createdAt_dt'].max(),
        })
    res = pd.DataFrame(filas).sort_values('Conversaciones', ascending=False).reset_index(drop=True)
    return res

def procesar(df, dedup=True):
    """Normaliza y deriva columnas. Se aplica UNA sola vez sobre Drive + subidas manuales."""
    log = []
    if df.empty:
        return df, log

    filas_iniciales = len(df)

    if 'contactName' in df.columns:
        df = df[~df['contactName'].isin(EXCLUIR_CONTACTOS)]
    excluidos = filas_iniciales - len(df)
    if excluidos:
        log.append(("ok", f"{excluidos:,} filas excluidas por contactos de soporte."))

    # Deduplicación por el ID real de la conversación.
    if dedup:
        antes = len(df)
        if COL_ID in df.columns:
            df = df.drop_duplicates(subset=[COL_ID], keep='last')
            criterio = f"`{COL_ID}`"
        else:
            claves = [c for c in COLS_DEDUP_FALLBACK if c in df.columns]
            df = df.drop_duplicates(subset=claves, keep='last') if claves else df
            criterio = f"huella compuesta {claves}"
            log.append(("warn", f"El export no trae `{COL_ID}`: se deduplica con {criterio}."))
        removidas = antes - len(df)
        if removidas:
            pct = removidas / antes * 100
            log.append(("warn" if pct > 5 else "ok",
                        f"{removidas:,} conversaciones repetidas eliminadas ({pct:.1f}%) por {criterio}."))
    else:
        log.append(("warn", "Deduplicación desactivada: los días solapados entre planillas se cuentan dos veces."))

    df = df.reset_index(drop=True)

    # --- Fechas
    df['createdAt_dt'] = pd.to_datetime(col_segura(df, 'createdAt'), errors='coerce')
    df['firstSentMessageAt_dt'] = pd.to_datetime(col_segura(df, 'firstSentMessageAt'), errors='coerce')
    df['resolvedAt_dt'] = pd.to_datetime(col_segura(df, 'resolvedAt'), errors='coerce')

    sin_fecha = df['createdAt_dt'].isna().sum()
    if sin_fecha:
        log.append(("warn", f"{sin_fecha:,} filas sin `createdAt` válido: quedan fuera del análisis temporal."))

    df['fecha_corta'] = df['createdAt_dt'].dt.date
    df['periodo'] = df['createdAt_dt'].apply(etiqueta_periodo)
    df['mes_nombre'] = df['createdAt_dt'].dt.month.map(MESES_ES_MAP)

    df['dia_semana'] = df['createdAt_dt'].dt.day_name().map(DAY_MAP)
    df['hora'] = df['createdAt_dt'].dt.hour
    df['hora_30m'] = df['createdAt_dt'].dt.floor('30min').dt.strftime('%H:%M')

    # --- Tiempos
    # El reloj de calendario queda como referencia (lo que espera el cliente en la vida real),
    # pero TODAS las métricas del tablero usan la versión en jornada laboral.
    df['FRT_real_min'] = (df['firstSentMessageAt_dt'] - df['createdAt_dt']).dt.total_seconds() / 60.0
    df.loc[df['FRT_real_min'] < 0, 'FRT_real_min'] = np.nan
    df['res_real_min'] = (df['resolvedAt_dt'] - df['createdAt_dt']).dt.total_seconds() / 60.0
    df.loc[df['res_real_min'] < 0, 'res_real_min'] = np.nan

    fer = feriados_np(df['createdAt_dt'].dt.year.dropna().unique())
    df['FRT_min'] = minutos_laborales(df['createdAt_dt'], df['firstSentMessageAt_dt'], fer)
    df['res_time_wh_min'] = minutos_laborales(df['createdAt_dt'], df['resolvedAt_dt'], fer)
    df['en_horario'] = en_horario_laboral(df['createdAt_dt'], fer)

    # Si el CRM no trae resolvedAt, se cae a su propio cálculo de horario laboral.
    faltan_res = df['res_time_wh_min'].isna()
    if faltan_res.any():
        df.loc[faltan_res, 'res_time_wh_min'] = (
            col_segura(df, 'workingHoursResolutionTime')[faltan_res].apply(time_str_to_minutes))

    df['res_time_min'] = df['res_real_min']
    df['resp_time_min'] = col_segura(df, 'responseTime').apply(time_str_to_minutes)

    # --- Etiquetas
    df['brokers'] = col_segura(df, 'tags').apply(extract_brokers)
    df['tier'] = col_segura(df, 'tags').apply(extract_tier)
    df['servicios'] = col_segura(df, 'tags').apply(lambda t: extract_etiquetas(t, SERVICIOS))
    df['estados'] = col_segura(df, 'tags').apply(lambda t: extract_etiquetas(t, ESTADOS))

    # --- Conexiones (líneas de WhatsApp)
    # Se agrupan por `connectionId`, NO por el nombre: el CRM permite renombrar la línea
    # y el mismo número figuró como "Conexión principal" y después como "Asesores BDI".
    # Sin esto, una misma línea aparecería partida en dos series a lo largo del año.
    if 'connectionId' in df.columns and df['connectionId'].notna().any():
        con_id = df.dropna(subset=['connectionId']).sort_values('createdAt_dt')
        nombres_actuales = con_id.groupby('connectionId')['connection'].last()
        df['conexion'] = df['connectionId'].map(nombres_actuales)
        df['conexion'] = df['conexion'].fillna(col_segura(df, 'connection')).fillna('Sin Conexión')

        historicos = con_id.groupby('connectionId')['connection'].nunique()
        for cid, cant in historicos[historicos > 1].items():
            previos = sorted(set(con_id[con_id['connectionId'] == cid]['connection'].dropna()))
            actual = nombres_actuales[cid]
            otros = [p for p in previos if p != actual]
            log.append(("ok", f"La línea «{actual}» figuró antes como {', '.join(otros)}: "
                              "se unifica por `connectionId` para no partir la serie histórica."))
    else:
        df['conexion'] = col_segura(df, 'connection').fillna('Sin Conexión')

    df['departamento'] = col_segura(df, 'department').fillna('Sin Departamento')

    # --- Identificadores y flags
    if COL_ID not in df.columns:
        df[COL_ID] = np.arange(len(df)).astype(str)
    # Conversaciones sin asesor asignado: quedaron en el chatbot o se cerraron solas.
    # No representan el trabajo de nadie, así que no entran en ninguna métrica.
    if 'user' not in df.columns:
        log.append(("error", "El export no trae la columna `user`: no se puede atribuir ninguna conversación."))
        df['user'] = pd.NA
    df['user'] = df['user'].astype('object').where(df['user'].notna(), pd.NA)
    vacios = df['user'].isna() | (df['user'].astype(str).str.strip() == '')
    if vacios.any():
        sin_resp = int(df.loc[vacios, 'firstSentMessageAt_dt'].isna().sum())
        log.append(("warn", f"{int(vacios.sum()):,} conversaciones sin asesor asignado quedaron fuera del "
                            f"análisis ({sin_resp} de ellas nunca recibieron respuesta). "
                            "Son chats que no salieron del chatbot o se cerraron sin tomarse."))
        df = df[~vacios].reset_index(drop=True)
    if 'contactName' not in df.columns:
        df['contactName'] = 'Sin Nombre'
    df['contactName'] = df['contactName'].fillna('Sin Nombre')

    df['isNewContact'] = col_segura(df, 'isNewContact').fillna(False).astype(bool)
    df['resolvedByInactivity'] = col_segura(df, 'resolvedByInactivity').fillna(False).astype(bool)
    df['startedByContact'] = col_segura(df, 'startedByContact').fillna(False).astype(bool)

    log.append(("ok", f"Base final: {len(df):,} conversaciones de {filas_iniciales:,} filas leídas."))
    return df, log


# -----------------------------------------------------------
# GRÁFICO COMPARTIDO: COMPOSICIÓN PATRIMONIAL POR ASESOR
# -----------------------------------------------------------
def fig_composicion_mensual(d, periodos_orden, top_n=5, para_pdf=False):
    """Barras apiladas por mes, partidas por asesor.

    Regla de legibilidad: los primeros `top_n` asesores de cada mes SIEMPRE muestran
    nombre, cantidad y porcentaje. Se intenta en dos líneas adentro de la porción; si
    no hay alto, en una línea; y si tampoco entra, en una etiqueta fuera de la barra
    con una flecha que señala su porción. En un PDF no hay hover, así que ningún dato
    puede quedar escondido.
    """
    comp = d.groupby(['periodo', 'user'])[COL_ID].nunique().reset_index(name='Chats')
    if comp.empty:
        return None
    comp['Pct'] = comp['Chats'] / comp.groupby('periodo')['Chats'].transform('sum') * 100
    comp = comp.sort_values(['periodo', 'Chats'], ascending=[True, False])
    comp['Rango'] = comp.groupby('periodo').cumcount()

    periodos_x = [p for p in periodos_orden if p in set(comp['periodo'])]
    orden_u = comp.groupby('user')['Chats'].sum().sort_values(ascending=False).index.tolist()
    total_max = comp.groupby('periodo')['Chats'].sum().max() or 1

    alto = 700 if para_pdf else 660
    alto_plot = alto - 250                     # alto aproximado del área de trazado
    px_por_chat = alto_plot / total_max
    ALTO_DOS_LINEAS, ALTO_UNA_LINEA = 32, 16

    # Base acumulada de cada porción: las trazas se apilan en el orden de `orden_u`.
    base = {p: 0.0 for p in periodos_x}
    centros, fuera = {}, []

    fig = go.Figure()
    for asesor in orden_u:
        g = comp[comp['user'] == asesor].set_index('periodo').reindex(periodos_x)
        chats = g['Chats'].fillna(0)
        pct = g['Pct'].fillna(0)
        rango = g['Rango'].fillna(99)
        textos = []
        for p, c, pc, rk in zip(periodos_x, chats, pct, rango):
            centro = base[p] + c / 2
            centros[(p, asesor)] = centro
            base[p] += c
            if c <= 0 or rk >= top_n:
                textos.append("")
                continue
            alto_seg = c * px_por_chat
            if alto_seg >= ALTO_DOS_LINEAS:
                textos.append(f"{asesor}<br>{int(c)} · {pc:.0f}%")
            elif alto_seg >= ALTO_UNA_LINEA:
                textos.append(f"{asesor} {int(c)} · {pc:.0f}%")
            else:
                textos.append("")
                fuera.append((p, asesor, int(c), pc, centro))
        fig.add_bar(
            x=periodos_x, y=chats, name=asesor, text=textos,
            marker=dict(color=USER_COLORS.get(asesor), line=dict(color='#FFFFFF', width=1.5)),
            textposition='inside', insidetextanchor='middle',
            textfont=dict(color='#FFFFFF', size=14 if para_pdf else 13,
                          family='Inter, Segoe UI, sans-serif'),
            textangle=0, cliponaxis=False,
            customdata=np.stack([pct.values], axis=-1),
            hovertemplate=f"<b>{asesor}</b><br>%{{x}}<br>Chats: %{{y}}"
                          "<br>Peso del mes: %{customdata[0]:.1f}%<extra></extra>"
        )

    # Lo que no entró adentro se lleva al espacio libre ARRIBA de su barra, apilado, con
    # una flecha hasta la porción. Antes salía al costado y se superponía con la barra
    # vecina y con otras etiquetas del mismo mes.
    totales = comp.groupby('periodo')['Chats'].sum().to_dict()
    por_periodo = {}
    for p, asesor, c, pc, centro in sorted(fuera, key=lambda t: (t[0], -t[4])):
        n = por_periodo.get(p, 0)
        por_periodo[p] = n + 1
        # Distancia en píxeles desde la porción hasta la zona despejada sobre la barra.
        salto = (totales.get(p, 0) - centro) * px_por_chat + 26 + n * 27
        fig.add_annotation(
            x=p, y=centro, xref='x', yref='y',
            text=f"<b>{asesor}</b> {c} · {pc:.0f}%",
            showarrow=True, arrowhead=2, arrowsize=1, arrowwidth=1.3,
            arrowcolor=USER_COLORS.get(asesor, '#5B6E67'),
            ax=0, ay=-salto, xanchor='center',
            font=dict(size=12 if para_pdf else 11, color='#1A252C'),
            bgcolor='rgba(255,255,255,0.94)',
            bordercolor=USER_COLORS.get(asesor, '#DDE5E1'), borderwidth=1, borderpad=3
        )

    fig.update_layout(
        barmode='stack', bargap=0.18,
        title=dict(text="Reparto de la Carga entre Asesores, Mes a Mes",
                   font=dict(color='#0F5132', size=20), x=0.01, xanchor='left'),
        height=alto, xaxis_title="", yaxis_title="Conversaciones",
        xaxis=dict(tickangle=-25, tickfont=dict(size=14)),
        yaxis=dict(range=[0, total_max * (1.30 if fuera else 1.06)]),
        uniformtext=dict(minsize=11, mode='show')
    )
    return fig

# -----------------------------------------------------------
# ATRIBUCIÓN DE LEADS A PUBLICACIONES
# -----------------------------------------------------------
def serie_diaria_leads(leads, hasta=None):
    """Leads por día, fechados por el PRIMER mensaje del contacto, sin huecos.

    Fechar por entrada y no por cierre es la decisión central: lo que mueve una
    publicación es gente que escribe. El cierre llega después (mediana 1 día,
    p90 12), y fechar por cierre corre el efecto hacia adelante y lo reparte.
    """
    if leads.empty or 'Primer Chat' not in leads.columns:
        return pd.DataFrame(columns=['dia', 'leads', 'ganados', 'dow', 'parcial'])
    e = pd.to_datetime(leads['Primer Chat']).dt.normalize()
    ini, fin = e.min(), (pd.Timestamp(hasta).normalize() if hasta is not None else e.max())
    idx = pd.date_range(ini, fin, freq='D')
    gan = leads['Desenlace'].isin(DESENLACES_GANADOS)
    ases = leads['Desenlace'] == DES_DERIVADO
    prod = leads['Desenlace'].isin([DES_MEMBRESIA, DES_CONSULTORIA])
    s = pd.DataFrame({'dia': idx})
    s['leads'] = s['dia'].map(e.value_counts()).fillna(0).astype(int)
    s['ganados'] = s['dia'].map(e[gan].value_counts()).fillna(0).astype(int)
    s['asesoramiento'] = s['dia'].map(e[ases].value_counts()).fillna(0).astype(int)
    s['producto'] = s['dia'].map(e[prod].value_counts()).fillna(0).astype(int)
    s['dow'] = s['dia'].dt.dayofweek
    # El último día del export siempre está cortado a la hora en que se bajó:
    # cuenta como dato parcial y no puede ensuciar ninguna línea de base.
    s['parcial'] = s['dia'] == s['dia'].max()
    return s

def eventos_en_rango(eventos, serie):
    """Separa las publicaciones que caen dentro del período con datos.

    Una publicación anterior a que existiera la línea comercial no se puede
    atribuir: no hay serie contra la cual compararla. Se informa aparte en vez
    de mostrarla con cero leads, que se leería como que no funcionó.
    """
    if eventos.empty or serie.empty:
        return eventos.iloc[0:0], eventos
    dentro = eventos['dia'].between(serie['dia'].min(), serie['dia'].max())
    return eventos[dentro].copy(), eventos[~dentro].copy()

def _ventanas(eventos, serie):
    """Ventana de cada publicación: desde su día hasta el día anterior a la
    siguiente publicación. La última corre hasta donde llegan los datos.

    El corte lo marca la publicación que viene, no una cantidad fija de días:
    mientras no salga nada nuevo, lo que entra sigue siendo arrastre de lo
    último que se publicó. Así las ventanas nunca se superponen y la suma de
    todas no puede pasarse del total de leads.

    No lleva tope: una ventana larga no distorsiona nada, porque todo se mide
    contra la línea de base. Si entre dos publicaciones pasan 40 días, esos 40
    días van a dar observado ≈ esperado y el incremental tiende a cero solo.
    """
    if eventos.empty or serie.empty:
        return []
    fin_serie = serie['dia'].max()
    dias_ev = sorted(eventos['dia'].unique())
    out = []
    for i, d0 in enumerate(dias_ev):
        tope = (dias_ev[i + 1] - pd.Timedelta(days=1)) if i + 1 < len(dias_ev) else fin_serie
        out.append((pd.Timestamp(d0), min(pd.Timestamp(tope), fin_serie)))
    return out

def linea_base(serie, ventanas, semanas=4, minimo=PICO_BASE_MINIMA):
    """Esperado de cada día: mediana de ESE día de la semana en las semanas previas.

    Dos cuidados que cambian el resultado:
      - Los días que caen dentro de la ventana de una publicación no entran en la
        base. Si entraran, cada evento elevaría su propio esperado y se borraría.
      - El último día del export está cortado y tampoco entra.
    El lunes corre al 166% del promedio y el domingo al 59%: comparar contra un
    promedio plano marca "picos" que son simplemente lunes.
    """
    s = serie.copy()
    dentro = pd.Series(False, index=s.index)
    for a, b in ventanas:
        dentro |= s['dia'].between(a, b)
    s['limpio'] = (~dentro) & (~s['parcial'])
    # Se guarda cuántos días quedaron libres: si las publicaciones son muy
    # seguidas, casi todos los días pertenecen a alguna ventana y la base se
    # calcula con poca evidencia. Eso SUBESTIMA los incrementales, porque el
    # esperado termina contaminado por el efecto de las propias publicaciones.
    s.attrs['dias_limpios'] = int(s['limpio'].sum())

    esperado = []
    for i, r in s.iterrows():
        prev = s[(s['dow'] == r['dow']) & (s['dia'] < r['dia']) & s['limpio']]['leads']
        if len(prev) < minimo:
            prev = s[(s['dow'] == r['dow']) & (s['dia'] < r['dia']) & (~s['parcial'])]['leads']
        esperado.append(prev.tail(semanas).median() if len(prev) >= minimo else np.nan)
    s['esperado'] = esperado
    # Umbral de Poisson: con conteos chicos el desvío es la raíz del esperado.
    s['umbral'] = s['esperado'] + 2 * np.sqrt(s['esperado'].clip(lower=1))
    s['exceso'] = s['leads'] - s['esperado']
    s['pico'] = ((s['leads'] > s['umbral']) & (s['exceso'] >= PICO_EXCESO_MINIMO)
                 & (~s['parcial']) & s['esperado'].notna())
    return s

def atribuir(leads, eventos, serie_base):
    """Una fila por publicación: observados, esperados, incrementales y ganados."""
    if eventos.empty or leads.empty:
        return pd.DataFrame()
    e = pd.to_datetime(leads['Primer Chat']).dt.normalize()
    ventanas = _ventanas(eventos, serie_base)
    s = linea_base(serie_base, ventanas)
    filas = []
    for (a, b), (_, ev) in zip(ventanas, eventos.drop_duplicates('dia').iterrows()):
        tramo = s[s['dia'].between(a, b)]
        en_ventana = e.between(a, b)
        sub = leads[en_ventana.values]
        obs = int(tramo['leads'].sum())
        esp = tramo['esperado'].sum()
        gan = int(sub['Desenlace'].isin(DESENLACES_GANADOS).sum())
        filas.append({
            'Fecha': a, 'Publicación': ev['titulo'], 'Canal': ev['canal'],
            'Días': len(tramo),
            'Leads observados': obs,
            'Esperados sin publicar': round(esp, 1) if pd.notna(esp) else np.nan,
            'Incrementales': round(obs - esp, 1) if pd.notna(esp) else np.nan,
            'Ganados': gan,
            'Parcial': bool(tramo['parcial'].any()),
        })
    return pd.DataFrame(filas)

def fig_leads_con_eventos(serie, eventos, para_pdf=False):
    """Barras diarias de leads con las publicaciones marcadas.

    Cada barra lleva su número impreso y cada publicación su etiqueta: en el PDF
    no hay hover, así que nada puede quedar solo en el tooltip.
    """
    if serie.empty:
        return None
    s = serie.copy()
    perdidos = s['leads'] - s['ganados']
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=s['dia'], y=perdidos, name='No convertidos aún',
        marker=dict(color='#C9D2CE', line=dict(color='#FFFFFF', width=0.5)),
        hovertemplate="%{x|%d/%m}<br>%{y} sin convertir<extra></extra>"))
    fig.add_trace(go.Bar(
        x=s['dia'], y=s['asesoramiento'], name=NEG_ASESORAMIENTO,
        marker=dict(color=NEGOCIO_COLORS[NEG_ASESORAMIENTO], line=dict(color='#FFFFFF', width=0.5)),
        hovertemplate="%{x|%d/%m}<br>%{y} a la mesa de asesores<extra></extra>"))
    fig.add_trace(go.Bar(
        x=s['dia'], y=s['producto'], name=NEG_PRODUCTO,
        marker=dict(color=NEGOCIO_COLORS[NEG_PRODUCTO], line=dict(color='#FFFFFF', width=0.5)),
        hovertemplate="%{x|%d/%m}<br>%{y} membresías o consultorías<extra></extra>"))
    # Los números van ARRIBA de la barra, en dos renglones. Adentro del segmento
    # plotly los rotaba 90° en cuanto la porción era finita, y un número de
    # costado en un PDF es un número perdido. El segundo renglón desglosa los dos
    # negocios: «(2+3)» son 2 de asesoramiento y 3 de producto.
    etiquetas = [f"{t}<br>({a}+{p})" if (a or p) else (str(t) if t else '')
                 for t, a, p in zip(s['leads'], s['asesoramiento'], s['producto'])]
    fig.add_trace(go.Scatter(
        x=s['dia'], y=s['leads'], mode='text', text=etiquetas,
        textposition='top center', textfont=dict(size=10 if para_pdf else 9, color='#1A252C'),
        showlegend=False, hoverinfo='skip'))

    if 'esperado' in s.columns and s['esperado'].notna().any():
        fig.add_trace(go.Scatter(
            x=s['dia'], y=s['esperado'], mode='lines', name='Esperado para ese día de semana',
            line=dict(color='#C9A227', width=2, dash='dot'),
            hovertemplate="%{x|%d/%m}<br>esperado %{y:.1f}<extra></extra>"))

    tope = max(s['leads'].max(), 1)
    # Las etiquetas de publicación se escalonan en alturas distintas SOLO cuando
    # dos publicaciones están tan cerca en el tiempo que sus carteles chocarían.
    # Escalonar siempre dejaba carteles flotando lejos de su línea sin necesidad.
    evs = eventos.drop_duplicates('dia').sort_values('dia')
    evs = evs[evs['dia'].between(s['dia'].min(), s['dia'].max())]
    total_dias = max((s['dia'].max() - s['dia'].min()).days, 1)
    nivel, previo = 0, None
    for _, ev in evs.iterrows():
        # Título y canal en renglones separados: en una sola línea el cartel se
        # cortaba a mitad de palabra («...cartera - Noviembre · YouT»).
        titulo = _acortar(pd.Series([ev['titulo']]), 34).iloc[0]
        etiqueta = (f"<b>{titulo}</b>" if not ev['canal'] else
                    f"<b>{titulo}</b><br><span style='font-size:9.5px'>{ev['canal']}</span>")
        # Ancho aproximado del cartel, en días del eje, para saber si se pisa.
        ancho_dias = len(titulo) * 0.52 * total_dias / 92
        if previo is not None and (ev['dia'] - previo).days < ancho_dias:
            nivel = (nivel + 1) % 3
        else:
            nivel = 0
        previo = ev['dia']
        # La línea va al BORDE IZQUIERDO de la barra de ese día, no a su centro:
        # trazada en el centro partía al medio el número impreso arriba («36 (5)»
        # se leía «3₆($)») y además tapaba la barra que justamente hay que mirar.
        borde = ev['dia'] - pd.Timedelta(hours=12)
        fig.add_vline(x=borde, line=dict(color='#D6336C', width=1.5, dash='dash'))
        fig.add_annotation(
            x=borde, y=tope * (1.46 - 0.15 * nivel), text=etiqueta,
            showarrow=True, arrowhead=0, arrowwidth=1.2, arrowcolor='#D6336C',
            ax=0, ay=-12, font=dict(size=11 if para_pdf else 10, color='#D6336C'),
            bgcolor='rgba(255,255,255,0.93)', bordercolor='#F2C9D7', borderwidth=1,
            borderpad=3, align='center', xanchor='center')

    fig.update_layout(
        barmode='stack', height=480, bargap=0.22,
        title=dict(text="<b>Leads que entraron cada día y qué publicación los precede</b>",
                   font=dict(color='#0F5132', size=20), x=0.01, xanchor='left'),
        xaxis=dict(title="", tickformat='%d/%m', dtick=86400000.0 * 2, tickangle=-45,
                   tickfont=dict(size=10), showgrid=False),
        yaxis=dict(title="Leads nuevos", range=[0, tope * 1.70],
                   showgrid=True, gridcolor='#EEF3F0', zeroline=False),
        legend=dict(orientation='h', yanchor='top', y=-0.28, xanchor='center', x=0.5,
                    title=dict(text="Arriba de cada barra: leads del día y, entre paréntesis, "
                                    "asesoramiento + producto   ")),
        margin=dict(t=95, b=110, l=60, r=30),
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=12),
        uniformtext=dict(minsize=9, mode='show'))
    return fig

def composicion_por_evento(leads, eventos, serie, hoy=None):
    """Una fila por publicación con la apertura de sus leads en los dos negocios.

    Incluye la madurez de la ventana: un evento de hace tres días tiene menos
    conversiones que uno de hace un mes por el solo hecho de ser reciente, no
    porque haya traído peor gente. Comparar mixes sin mirar eso es el error
    clásico. Con los lags medidos: 50% se resuelve en 1 día, 81% a los 7, 91% a
    los 14.
    """
    if eventos.empty or leads.empty:
        return pd.DataFrame()
    e = pd.to_datetime(leads['Primer Chat']).dt.normalize()
    hoy = pd.Timestamp(hoy).normalize() if hoy is not None else serie['dia'].max()
    filas = []
    for (a, b), (_, ev) in zip(_ventanas(eventos, serie),
                               eventos.drop_duplicates('dia').iterrows()):
        sub = leads[e.between(a, b).values]
        if sub.empty:
            continue
        # El que ya era cliente sale del embudo ANTES de abrir las categorías.
        # Si no, un contacto que ya era cliente y encima quedó sin etiquetar se
        # contaba dos veces y los segmentos sumaban más que los leads reales:
        # las barras del mix se pasaban del 100%.
        es_cliente = ((sub['Desenlace'] == DES_CLIENTE) |
                      (sub['Estado'] == 'Ya era cliente'))
        reales = sub[~es_cliente]
        d = reales['Desenlace']
        dias_madurez = int((hoy - b).days)
        filas.append({
            'dia': a, 'orden': a,
            'etiqueta': (f"<b>{_acortar(pd.Series([ev['titulo']]), 32).iloc[0]}</b>"
                         f"<br><span style='font-size:10.5px;color:#8A9A93'>"
                         f"{a:%d/%m}{' · ' + ev['canal'] if ev['canal'] else ''}"
                         f"</span>"),
            'titulo': ev['titulo'], 'canal': ev['canal'],
            'Escribieron': len(sub),
            'Ya eran clientes': int(es_cliente.sum()),
            NEG_ASESORAMIENTO: int((d == DES_DERIVADO).sum()),
            NEG_PRODUCTO: int(d.isin([DES_MEMBRESIA, DES_CONSULTORIA]).sum()),
            'No califica': int((d == DES_NO_CALIFICA).sum()),
            # Todo lo demás: en proceso, sin etiquetar, o cualquier desenlace que
            # no sea de los de arriba. Así los cuatro segmentos suman exactamente
            # los leads reales, sin huecos ni superposición.
            'Sin resolver aún': int(len(reales) - ((d == DES_DERIVADO).sum()
                                                   + d.isin([DES_MEMBRESIA, DES_CONSULTORIA]).sum()
                                                   + (d == DES_NO_CALIFICA).sum())),
            'dias_madurez': dias_madurez,
            # Con los lags medidos, a los 14 días ya se resolvió el 91%.
            'maduro': dias_madurez >= 14,
        })
    out = pd.DataFrame(filas)
    if out.empty:
        return out
    out['Leads reales'] = out['Escribieron'] - out['Ya eran clientes']
    out['Ganados'] = out[NEG_ASESORAMIENTO] + out[NEG_PRODUCTO]
    out['Conversión %'] = np.where(out['Leads reales'] > 0,
                                   out['Ganados'] / out['Leads reales'] * 100, np.nan)
    return out.sort_values('orden')

def fig_mix_por_evento(comp, modo='Cantidad', para_pdf=False):
    """Barras horizontales apiladas: qué tipo de cliente trajo cada publicación.

    En «Cantidad» se ve el tamaño; en «Mix %» se comparan publicaciones de
    distinto volumen, que es lo que hace falta para decidir qué contenido
    repetir. Cada segmento lleva su número escrito.
    """
    if comp.empty:
        return None
    partes = [NEG_ASESORAMIENTO, NEG_PRODUCTO, 'No califica', 'Sin resolver aún']
    colores = {NEG_ASESORAMIENTO: NEGOCIO_COLORS[NEG_ASESORAMIENTO],
               NEG_PRODUCTO: NEGOCIO_COLORS[NEG_PRODUCTO],
               'No califica': '#D6336C', 'Sin resolver aún': '#C9D2CE'}
    # plotly dibuja la primera categoría abajo: invertir deja la lista en orden
    # cronológico leyendo de arriba hacia abajo.
    c = comp.iloc[::-1]
    base = c['Leads reales'].replace(0, np.nan)
    fig = go.Figure()
    for p in partes:
        val = c[p] / base * 100 if modo == 'Mix %' else c[p]
        txt = [(f"{n} · {v:.0f}%" if modo == 'Mix %' else str(int(n))) if n else ''
               for n, v in zip(c[p], (c[p] / base * 100).fillna(0))]
        fig.add_trace(go.Bar(
            y=c['etiqueta'], x=val, name=p, orientation='h',
            marker=dict(color=colores[p], line=dict(color='#FFFFFF', width=1)),
            text=txt, textposition='inside', insidetextanchor='middle',
            textangle=0, textfont=dict(size=12 if para_pdf else 11, color='#FFFFFF'),
            hovertemplate=f"<b>{p}</b><br>%{{x:.0f}}<extra></extra>"))

    # Total y madurez al final de cada barra: el número que cierra la lectura.
    # Dos renglones para que el dato duro no compita con el aviso de madurez.
    tope = (100 if modo == 'Mix %' else c['Leads reales'].max())
    for y, (_, r) in zip(c['etiqueta'], c.iterrows()):
        cierre = (f" · <b>{r['Conversión %']:.0f}%</b> cierre"
                  if pd.notna(r['Conversión %']) else "")
        cola = f"<b>{int(r['Leads reales'])}</b> leads{cierre}"
        if not r['maduro']:
            cola += (f"<br><span style='color:#C9A227'>⏳ {int(r['dias_madurez'])} días · "
                     f"todavía madurando</span>")
        fig.add_annotation(x=tope * 1.025, y=y, text=cola, showarrow=False,
                           xanchor='left', align='left',
                           font=dict(size=11.5 if para_pdf else 10.5, color='#5B6E67'))
    alto = max(140 + 92 * len(c), 300)
    fig.update_layout(
        barmode='stack', height=alto, bargap=0.42,
        title=dict(text=("<b>Qué tipo de cliente trajo cada publicación</b>"
                         + ("" if modo == 'Cantidad' else "  ·  mix comparable")),
                   font=dict(color='#0F5132', size=20), x=0.01, xanchor='left'),
        xaxis=dict(title=("% de los leads reales" if modo == 'Mix %' else "Leads reales"),
                   range=[0, tope * 1.42], showgrid=True, gridcolor='#EEF3F0',
                   zeroline=False),
        yaxis=dict(title="", tickfont=dict(size=12.5), ticklabelposition='outside'),
        legend=dict(orientation='h', yanchor='top', y=-0.16 - 0.34 / len(c),
                    xanchor='center', x=0.5, traceorder='normal',
                    font=dict(size=12)),
        margin=dict(t=90, b=100, l=265, r=50),
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=12),
        uniformtext=dict(minsize=9, mode='show'))
    return fig

def fig_embudo_evento(fila, para_pdf=False):
    """Embudo de una publicación, en el mismo lenguaje que el embudo general:
    escribieron → leads reales → ganados, con el último escalón partido en los
    dos negocios. Las pérdidas de cada paso se anotan a la derecha."""
    if fila is None:
        return None
    escr = int(fila['Escribieron']); cli = int(fila['Ya eran clientes'])
    real = int(fila['Leads reales'])
    a = int(fila[NEG_ASESORAMIENTO]); p = int(fila[NEG_PRODUCTO])
    gan = a + p
    if escr <= 0:
        return None

    fig = go.Figure()
    filas = [
        ("Escribieron", [("Escribieron", escr, COLOR_ETAPA_1)], f"−{cli} ya eran clientes"),
        ("Leads reales", [("Leads reales", real, COLOR_ETAPA_2)],
         f"−{real - gan} sin cerrar todavía"),
        ("Leads ganados", [(NEG_ASESORAMIENTO, a, NEGOCIO_COLORS[NEG_ASESORAMIENTO]),
                           (NEG_PRODUCTO, p, NEGOCIO_COLORS[NEG_PRODUCTO])], ""),
    ]
    vistos = set()
    for i, (nombre, segs, perdida) in enumerate(filas):
        ancho = sum(v for _, v, _ in segs)
        # Espaciador transparente para que cada escalón quede centrado.
        fig.add_trace(go.Bar(y=[nombre], x=[(escr - ancho) / 2], orientation='h',
                             marker=dict(color='rgba(0,0,0,0)'), showlegend=False,
                             hoverinfo='skip'))
        for et, v, col in segs:
            fig.add_trace(go.Bar(
                y=[nombre], x=[v], orientation='h', name=et,
                marker=dict(color=col, line=dict(color='#FFFFFF', width=1.5)),
                # Adentro va SOLO el número: «Asesoramiento (broker) 14» no entra
                # en el segmento y plotly se comía el número, que es el dato. El
                # nombre lo pone la leyenda.
                text=[str(v)] if v else [''],
                textposition='inside', insidetextanchor='middle', textangle=0,
                textfont=dict(size=14 if para_pdf else 13, color='#FFFFFF'),
                showlegend=(len(segs) > 1 and et not in vistos),
                hovertemplate=f"<b>{et}</b><br>%{{x}}<extra></extra>"))
            vistos.add(et)
        # Los segmentos chicos no entran: el número se escribe afuera.
        if len(segs) > 1:
            x0 = (escr - ancho) / 2
            for et, v, _ in segs:
                if 0 < v < escr * 0.07:
                    fig.add_annotation(x=x0 + v / 2, y=nombre, text=str(v), showarrow=True,
                                       arrowhead=0, arrowwidth=1, arrowcolor='#5B6E67',
                                       ax=0, ay=-26, font=dict(size=11, color='#1A252C'))
                x0 += v
        if perdida:
            fig.add_annotation(x=escr * 1.02, y=nombre, text=perdida, showarrow=False,
                               xanchor='left', font=dict(size=11, color='#8A9A93'))
        if ancho and i < 2:
            fig.add_annotation(x=escr / 2, y=nombre, text=str(ancho), showarrow=False,
                               font=dict(size=14, color='#FFFFFF', family='Inter'))
        if i == 2:
            # El total del último escalón va afuera: adentro compite con los dos
            # números de los segmentos.
            pct = f" · {gan / real * 100:.0f}% de los leads reales" if real else ""
            fig.add_annotation(x=escr * 1.02, y=nombre, text=f"{gan} ganados{pct}",
                               showarrow=False, xanchor='left',
                               font=dict(size=11, color='#0F5132'))

    fig.update_layout(
        barmode='stack', height=320,
        title=dict(text=f"«{fila['titulo']}» · del primer mensaje a la venta",
                   font=dict(color='#0F5132', size=17), x=0.01, xanchor='left'),
        xaxis=dict(visible=False, range=[0, escr * 1.30]),
        yaxis=dict(title="", autorange='reversed', tickfont=dict(size=12)),
        legend=dict(orientation='h', yanchor='top', y=-0.1, xanchor='center', x=0.5),
        margin=dict(t=70, b=70, l=110, r=40),
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=12),
        uniformtext=dict(minsize=10, mode='show'))
    return fig

def fig_reasignaciones_perfil(r, para_pdf=False):
    """Reasignaciones por tramo de patrimonio, abiertas por broker.

    Es el único desenlace comercial con el perfil cargado: para pasarle un lead
    a la mesa hay que saber cuánto maneja y en qué broker opera, así que la
    etiqueta se pone sí o sí. En las ventas de producto esa etiqueta no existe.

    El eje conserva el ORDEN DE LOS TRAMOS, no se ordena por volumen: el orden
    de los tramos es información y reordenarlos por cantidad la destruye.
    """
    if r.empty:
        return None
    orden_tramos = [t for t in TIERS if t in set(r['Monto'])]
    if 'Sin dato' in set(r['Monto']):
        orden_tramos = orden_tramos + ['Sin dato']
    brokers = [b for b in BROKERS if b in set(r['Broker'])]
    brokers += sorted(set(r['Broker']) - set(brokers) - {'Sin dato'})
    if 'Sin dato' in set(r['Broker']):
        brokers.append('Sin dato')

    tabla = pd.crosstab(r['Monto'], r['Broker']).reindex(
        index=orden_tramos, columns=brokers).fillna(0).astype(int)
    total = int(tabla.values.sum())
    paleta = dict(BROKER_COLORS)
    paleta['Sin dato'] = '#C9D2CE'
    reserva = [c for c in PALETA_ASESORES if c not in paleta.values()]

    fig = go.Figure()
    for i, b in enumerate(brokers):
        fig.add_trace(go.Bar(
            y=tabla.index, x=tabla[b], name=b, orientation='h',
            marker=dict(color=paleta.get(b, reserva[i % len(reserva)]),
                        line=dict(color='#FFFFFF', width=1)),
            text=[str(v) if v else '' for v in tabla[b]],
            textposition='inside', insidetextanchor='middle', textangle=0,
            textfont=dict(size=12 if para_pdf else 11, color='#FFFFFF'),
            hovertemplate=f"<b>{b}</b><br>%{{y}}<br>%{{x}} reasignaciones<extra></extra>"))

    # Total y peso de cada tramo, escritos al final de la barra.
    fila_tot = tabla.sum(axis=1)
    for tramo, v in fila_tot.items():
        if v:
            fig.add_annotation(x=v + fila_tot.max() * 0.025, y=tramo,
                               text=f"<b>{int(v)}</b> · {v / total * 100:.0f}%",
                               showarrow=False, xanchor='left',
                               font=dict(size=12 if para_pdf else 11, color='#5B6E67'))
    fig.update_layout(
        barmode='stack', height=max(150 + 62 * len(tabla), 310), bargap=0.38,
        title=dict(text="<b>Qué patrimonio y qué broker se le pasa a la mesa</b>",
                   font=dict(color='#0F5132', size=20), x=0.01, xanchor='left'),
        xaxis=dict(title="Leads reasignados", range=[0, max(fila_tot.max(), 1) * 1.30],
                   showgrid=True, gridcolor='#EEF3F0', zeroline=False),
        yaxis=dict(title="", autorange='reversed', tickfont=dict(size=12.5)),
        legend=dict(orientation='h', yanchor='top', y=-0.16, xanchor='center', x=0.5,
                    traceorder='normal', title=dict(text="Broker   ")),
        margin=dict(t=90, b=95, l=155, r=60),
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=12),
        uniformtext=dict(minsize=9, mode='show'))
    return fig

def fig_patrimonio_por_asesor(d, para_pdf=False):
    """Una torta por asesor con su mix de segmentos patrimoniales.

    Se arma como subplots en una sola figura (en vez de N gráficos sueltos) para
    que comparta leyenda y se pueda exportar al PDF de una sola pieza. Las
    etiquetas muestran cantidad y porcentaje sin depender del hover.
    """
    from plotly.subplots import make_subplots

    dd = d[d['tier'] != 'Sin Etiqueta Monto']
    if dd.empty:
        return None
    orden = dd.groupby('user')[COL_ID].nunique().sort_values(ascending=False).index.tolist()
    if not orden:
        return None

    # Grilla equilibrada y acotada a 2 filas hasta 10 asesores. Con la regla vieja
    # (3 columnas fijas) el séptimo asesor abría una tercera fila: la imagen pasaba
    # a 563 pt de alto contra un marco de 498 y el PDF entero no se podía generar.
    # Primero se decide la cantidad de filas, y las columnas se reparten parejas
    # para no dejar una última fila casi vacía.
    n = len(orden)
    filas = 1 if n <= 4 else 2 if n <= 10 else 3
    cols = int(np.ceil(n / filas))
    # Cuantas más columnas, menos lugar tiene cada torta: la tipografía acompaña
    # para que las etiquetas no se pisen entre porciones vecinas.
    cuerpo = (16 if cols <= 3 else 14 if cols == 4 else 12) if para_pdf else \
             (12 if cols <= 3 else 11 if cols == 4 else 10)

    fig = make_subplots(
        rows=filas, cols=cols,
        specs=[[{'type': 'domain'} for _ in range(cols)] for _ in range(filas)],
        subplot_titles=[f"{a} · {dd[dd['user'] == a][COL_ID].nunique():,} chats" for a in orden],
        vertical_spacing=0.17, horizontal_spacing=0.07
    )
    for i, asesor in enumerate(orden):
        g = dd[dd['user'] == asesor].groupby('tier')[COL_ID].nunique().reindex(TIERS).fillna(0)
        g = g[g > 0]          # una porción de valor 0 no es información: imprimía "0 0%"
        fig.add_trace(go.Pie(
            labels=list(g.index), values=list(g.values), hole=0.38,
            marker=dict(colors=[TIER_COLORS[t] for t in g.index],
                        line=dict(color='#FFFFFF', width=2)),
            texttemplate='%{value}<br>%{percent}', textposition='auto',
            textfont=dict(size=cuerpo),
            insidetextorientation='horizontal',
            outsidetextfont=dict(size=cuerpo - 2, color='#1A252C'),
            sort=False, showlegend=(i == 0), automargin=True,
            hovertemplate="<b>%{label}</b><br>%{value} chats (%{percent})<extra></extra>"
        ), row=i // cols + 1, col=i % cols + 1)

    for ann in fig.layout.annotations:
        ann.font = dict(color='#0F5132', size=(cuerpo - 1 if para_pdf else cuerpo + 2),
                        family='Inter, Segoe UI, sans-serif')
    fig.update_layout(
        title=dict(text="Mix Patrimonial de la Cartera de Cada Asesor",
                   font=dict(color='#0F5132', size=20), x=0.01, xanchor='left'),
        legend=dict(orientation='h', yanchor='top', y=-0.06, xanchor='center', x=0.5,
                    font=dict(size=13), title=dict(text="Segmento (USD)")),
        height=max(330 * filas, 380),
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=14),
        margin=dict(t=90, b=90, l=30, r=30),
        uniformtext=dict(minsize=10, mode='show')
    )
    return fig

def grafico(fig, titulo, seccion, alto=None):
    """Dibuja el gráfico en pantalla. El PDF arma los suyos aparte, desde datos
    filtrados por conexión, para que un reporte de asesores no arrastre comercial."""
    st.plotly_chart(fig, **ANCHO)



# ===========================================================
# REPORTE PDF
# ===========================================================
# Las figuras del PDF se arman acá, aparte de las de pantalla y SIEMPRE sobre un
# dataframe ya filtrado por conexión: así un reporte "Solo Asesores" no arrastra
# ni un chat del comercial. Además se dibujan con márgenes y tipografías pensados
# para papel — en pantalla sobra lugar, en A4 apaisado no.
# ===========================================================

def _tema_pdf(fig, alto, leyenda=False, izq=70, inf=70):
    """Normaliza una figura para impresión: fondo blanco, tipografía grande y
    suficiente aire abajo para que la leyenda no se monte sobre el título del eje."""
    fig.update_layout(
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=15),
        title=dict(font=dict(color='#0F5132', size=19), x=0.01, xanchor='left'),
        paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
        height=alto, margin=dict(t=64, b=inf, l=izq, r=60),
        uniformtext=dict(minsize=10, mode='show'),
        showlegend=leyenda
    )
    if leyenda:
        # La leyenda va MUY por debajo del eje y el margen inferior se agranda en
        # consecuencia: con y=-0.22 el título del eje X quedaba escrito encima.
        fig.update_layout(margin=dict(t=64, b=max(inf, 135), l=izq, r=60),
                          legend=dict(orientation='h', yanchor='top', y=-0.34,
                                      xanchor='center', x=0.5, font=dict(size=13),
                                      bgcolor='rgba(0,0,0,0)'))
    fig.update_xaxes(gridcolor='#EAF0ED', title_font=dict(color='#3F4F49', size=14),
                     tickfont=dict(color='#4A5D57', size=13), title_standoff=14)
    fig.update_yaxes(gridcolor='#EAF0ED', title_font=dict(color='#3F4F49', size=14),
                     tickfont=dict(color='#4A5D57', size=13))
    return fig

def _acortar(serie, largo=26):
    return serie.astype(str).map(lambda t: t if len(t) <= largo else t[:largo - 1] + '…')

def _item(titulo, desc, fig, ancho='full', ratio=0.34, solo=False):
    """`solo=True` reserva una página entera para ese gráfico."""
    return {'tipo': 'fig', 'titulo': titulo, 'desc': desc, 'obj': fig,
            'ancho': ancho, 'ratio': ratio, 'solo': solo}

# ===========================================================
# COMPARACIÓN MES A MES · BLOQUE DE ASESORES
# ===========================================================
# Mirar el período completo de punta a punta esconde exactamente lo que hay que
# gestionar: si el equipo mejoró o empeoró. Un FRT mediano de 18 minutos sobre
# cuatro meses no dice nada; 24 en septiembre y 12 en octubre, sí.
#
# Cada métrica declara hacia dónde queda mejor. Sin eso, un gráfico de variación
# pinta de verde una suba del FRT, que es justo lo contrario de una mejora.
MAS_ES_MEJOR, MENOS_ES_MEJOR, NEUTRO = 'mas', 'menos', 'neutro'
METRICAS_MES = [
    ('Conversaciones',            'conv',    MAS_ES_MEJOR,   '{:,.0f}'),
    ('Clientes atendidos',        'cont',    MAS_ES_MEJOR,   '{:,.0f}'),
    ('Asesores activos',          'nases',   NEUTRO,         '{:,.0f}'),
    ('Chats por cliente',         'cpc',     NEUTRO,         '{:,.2f}'),
    ('Chats por día hábil',       'cpd',     NEUTRO,         '{:,.1f}'),
    ('Chats por asesor y día',    'cpad',    NEUTRO,         '{:,.1f}'),
    ('FRT mediano (min)',         'frt',     MENOS_ES_MEJOR, '{:,.0f}'),
    ('FRT p90 (min)',             'frt90',   MENOS_ES_MEJOR, '{:,.0f}'),
    ('Resolución mediana (min)',  'res',     MENOS_ES_MEJOR, '{:,.0f}'),
    ('% resueltas dentro del día', 'mismodia', MAS_ES_MEJOR, '{:,.0f}%'),
]
COLOR_MEJORA, COLOR_EMPEORA, COLOR_IGUAL = '#157347', '#D6336C', '#8A9A93'

def metricas_por_mes(d, periodos_orden=None):
    """Matriz de indicadores por mes. Es la base de todas las comparaciones.

    Los días hábiles se cuentan mes por mes: comparar un mes de 22 días hábiles
    contra uno de 18 usando el total del período inflaría al más corto.
    """
    if d.empty or 'periodo' not in d.columns:
        return pd.DataFrame()
    filas = []
    for mes, g in d.groupby('periodo'):
        conv = g[COL_ID].nunique()
        cont = g['contactNumber'].nunique()
        dias = dias_habiles_efectivos(g['createdAt_dt']) or np.nan
        nases = g['user'].nunique()
        res = g['res_time_wh_min'].dropna()
        filas.append({
            'periodo': mes, 'conv': conv, 'cont': cont, 'nases': nases,
            'cpc': conv / cont if cont else np.nan,
            'cpd': conv / dias if dias else np.nan,
            'cpad': conv / dias / nases if dias and nases else np.nan,
            'frt': g['FRT_min'].median(),
            'frt90': g['FRT_min'].quantile(0.9),
            'res': res.median() if len(res) else np.nan,
            'mismodia': (res <= MINUTOS_JORNADA).mean() * 100 if len(res) else np.nan,
        })
    m = pd.DataFrame(filas)
    if periodos_orden:
        orden = [p for p in periodos_orden if p in set(m['periodo'])]
        m['__o'] = m['periodo'].map({p: i for i, p in enumerate(orden)})
        m = m.sort_values('__o').drop(columns='__o')
    else:
        m = m.sort_values('periodo')
    return m.reset_index(drop=True)

def cobertura_del_mes(d_mes, mes):
    """Qué parte del mes tiene datos: (es_parcial, hábiles con datos, hábiles del mes).

    Sin este control, el mes en curso siempre parece un derrumbe. Con el export
    del 11/11, noviembre mostraba −89% de conversaciones contra octubre: no es
    una caída, es que faltan dos tercios del mes. Los indicadores por día sí
    son comparables; los totales absolutos, no.
    """
    if d_mes.empty:
        return True, 0, 0
    try:
        ini = pd.Timestamp(f"{mes[:7]}-01")
    except Exception:
        return False, 0, 0
    fin_mes = ini + pd.offsets.MonthEnd(0)
    ultimo = pd.to_datetime(d_mes['createdAt_dt']).max().normalize()
    if pd.isna(ultimo):
        return False, 0, 0
    fer = feriados_np([ini.year])
    habiles_mes = int(np.busday_count(ini.date(), (fin_mes + pd.Timedelta(days=1)).date(),
                                      holidays=fer))
    habiles_con = int(np.busday_count(ini.date(), (ultimo + pd.Timedelta(days=1)).date(),
                                      holidays=fer))
    return (habiles_con < habiles_mes), habiles_con, habiles_mes

def _variacion(actual, previo, direccion):
    """(texto, color, mejora) de la variación entre dos valores.

    `mejora` es None cuando la métrica es neutra: ahí la variación se informa
    pero no se juzga, porque más chats por cliente puede ser fricción o puede
    ser interés, y el gráfico no tiene cómo saberlo.
    """
    if pd.isna(actual) or pd.isna(previo) or previo == 0:
        return "sin base previa", COLOR_IGUAL, None
    delta = actual - previo
    pct = delta / abs(previo) * 100
    if abs(pct) < 0.5:
        return "igual que el mes previo", COLOR_IGUAL, None
    if direccion == NEUTRO:
        return f"{pct:+.0f}% vs mes previo", COLOR_IGUAL, None
    mejora = (delta > 0) if direccion == MAS_ES_MEJOR else (delta < 0)
    return (f"{pct:+.0f}% vs mes previo", COLOR_MEJORA if mejora else COLOR_EMPEORA, mejora)

# Métricas que son un TOTAL del mes: en un mes incompleto no se pueden comparar
# contra un mes entero. Las de ritmo (por día, por asesor) y las de tiempo sí.
METRICAS_ABSOLUTAS = {'conv', 'cont'}

def kpis_mes_comparado(matriz, mes, parcial=False):
    """Los indicadores del mes elegido, cada uno con su variación."""
    if matriz.empty or mes not in set(matriz['periodo']):
        return []
    i = matriz.index[matriz['periodo'] == mes][0]
    act = matriz.loc[i]
    prev = matriz.loc[i - 1] if i > 0 else None
    out = []
    for etiqueta, clave, direccion, fmt in METRICAS_MES:
        v = act[clave]
        valor = "s/d" if pd.isna(v) else fmt.format(v)
        if prev is None:
            out.append((etiqueta, valor, ("primer mes del histórico", COLOR_IGUAL)))
        elif parcial and clave in METRICAS_ABSOLUTAS:
            # Un total parcial contra un mes entero no es una caída, es un mes a medio
            # terminar. Se informa el valor y se dice que no se puede comparar.
            out.append((etiqueta, valor, ("mes incompleto · no comparable", COLOR_IGUAL)))
        else:
            txt, col, _ = _variacion(v, prev[clave], direccion)
            out.append((etiqueta, valor, (txt, col)))
    return out

def meses_parciales(d, matriz):
    """Qué meses del histórico están incompletos. El promedio los tiene que ignorar."""
    if matriz.empty:
        return set()
    return {m for m in matriz['periodo']
            if cobertura_del_mes(d[d['periodo'] == m], m)[0]}

def fig_evolucion_destacada(matriz, mes, clave='conv', etiqueta="Conversaciones",
                            para_pdf=False, parciales=None):
    """Serie mensual con el mes elegido resaltado y el promedio como referencia.

    Cada barra lleva su valor y su distancia al promedio, impresos: en el PDF no
    hay hover y la referencia visual sola no permite cuantificar.
    """
    if matriz.empty:
        return None
    m = matriz.dropna(subset=[clave])
    if m.empty:
        return None
    # El promedio se calcula SOLO con meses completos. Si entrara un mes a medio
    # terminar, bajaría la referencia y todos los meses enteros parecerían
    # mejores de lo que son.
    parciales = parciales or set()
    completos = m[~m['periodo'].isin(parciales)]
    prom = (completos if not completos.empty else m)[clave].mean()
    colores = ['#157347' if p == mes else
               '#E8D9A8' if p in parciales else '#C6DED1' for p in m['periodo']]
    textos = [f"<b>{v:,.0f}</b><br>" +
              ("mes incompleto" if p in parciales else f"{(v/prom-1)*100:+.0f}% vs prom")
              for v, p in zip(m[clave], m['periodo'])]
    fig = go.Figure(go.Bar(
        x=m['periodo'], y=m[clave], marker=dict(color=colores,
                                                line=dict(color='#FFFFFF', width=1)),
        text=textos, textposition='outside', cliponaxis=False,
        textfont=dict(size=11 if para_pdf else 10, color='#1A252C'),
        hovertemplate="%{x}<br>%{y:,.0f}<extra></extra>"))
    fig.add_hline(y=prom, line=dict(color='#C9A227', width=2, dash='dash'))
    nota = "" if completos.empty or len(completos) == len(m) else "<br>(meses completos)"
    fig.add_annotation(x=1.0, xref='paper', y=prom,
                       text=f"<b>Promedio {prom:,.0f}</b>{nota}",
                       showarrow=False, xanchor='left', xshift=6, align='left',
                       font=dict(size=11, color='#A8861F'))
    fig.update_layout(
        height=400, bargap=0.42,
        title=dict(text=f"<b>{etiqueta} mes a mes</b>  ·  {mes} resaltado",
                   font=dict(color='#0F5132', size=19), x=0.01, xanchor='left'),
        xaxis=dict(title="", tickangle=-25, tickfont=dict(size=11), showgrid=False),
        yaxis=dict(title=etiqueta, showgrid=True, gridcolor='#EEF3F0', zeroline=False,
                   range=[0, m[clave].max() * 1.30]),
        margin=dict(t=80, b=70, l=70, r=110), showlegend=False,
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=12),
        uniformtext=dict(minsize=9, mode='show'))
    return fig

def fig_variacion_metricas(matriz, mes, contra='anterior', para_pdf=False, parcial=False):
    """Cuánto mejoró o empeoró cada indicador, con el color puesto por la
    DIRECCIÓN de mejora y no por el signo.

    Una suba del FRT es una suba, pero no es una mejora. Pintarla de verde
    porque el número creció sería el error más caro de todo el reporte.
    """
    if matriz.empty or mes not in set(matriz['periodo']):
        return None
    i = matriz.index[matriz['periodo'] == mes][0]
    act = matriz.loc[i]
    if contra == 'anterior':
        if i == 0:
            return None
        base, nombre_base = matriz.loc[i - 1], matriz.loc[i - 1, 'periodo']
    else:
        otros = matriz.drop(index=i)
        if otros.empty:
            return None
        base, nombre_base = otros.mean(numeric_only=True), "el promedio del resto"

    filas = []
    for etiqueta, clave, direccion, fmt in METRICAS_MES:
        a, b = act[clave], base[clave]
        if pd.isna(a) or pd.isna(b) or b == 0:
            continue
        # En un mes incompleto los totales se dejan afuera del gráfico: una barra
        # de −89% que solo refleja que faltan días arruina la lectura de todo el resto.
        if parcial and clave in METRICAS_ABSOLUTAS:
            continue
        pct = (a - b) / abs(b) * 100
        if direccion == NEUTRO:
            col, juicio = COLOR_IGUAL, "sin dirección"
        else:
            mejora = (a > b) if direccion == MAS_ES_MEJOR else (a < b)
            col = COLOR_MEJORA if mejora else COLOR_EMPEORA
            juicio = "mejora" if mejora else "empeora"
        filas.append({'m': etiqueta, 'pct': pct, 'col': col, 'juicio': juicio,
                      'det': f"{fmt.format(a)} vs {fmt.format(b)}"})
    if not filas:
        return None
    v = pd.DataFrame(filas).iloc[::-1]
    tope = max(v['pct'].abs().max(), 1)
    # Los dos valores que originan el porcentaje van en la etiqueta del eje, no
    # sueltos en el lienzo: ahí quedan siempre pegados a su fila y no hay que
    # estirar el eje para hacerles lugar. Un porcentaje sin los números que lo
    # generan se lee mal cuando la base es chica.
    v['etiqueta'] = [f"{m}<br><span style='font-size:9.5px;color:#8A9A93'>{d}</span>"
                     for m, d in zip(v['m'], v['det'])]
    fig = go.Figure(go.Bar(
        y=v['etiqueta'], x=v['pct'], orientation='h',
        marker=dict(color=v['col'], line=dict(color='#FFFFFF', width=1)),
        text=[f"<b>{p:+.0f}%</b>" for p in v['pct']],
        textposition='outside', cliponaxis=False,
        textfont=dict(size=11 if para_pdf else 10),
        hovertemplate="%{y}<br>%{x:+.1f}%<extra></extra>"))
    fig.add_vline(x=0, line=dict(color='#8A9A93', width=1.2))
    if parcial:
        fig.add_annotation(x=0.5, xref='paper', y=1.045, yref='paper', showarrow=False,
                           text="Mes incompleto: los totales quedan fuera, solo se comparan "
                                "ritmos y tiempos",
                           font=dict(size=10.5, color='#A8861F'))
    fig.update_layout(
        height=max(210 + 48 * len(v), 360), bargap=0.34,
        title=dict(text=f"<b>Contra {nombre_base}</b>",
                   font=dict(color='#0F5132', size=17), x=0.01, xanchor='left'),
        xaxis=dict(title="Variación contra la base", range=[-tope * 1.45, tope * 1.45],
                   zeroline=False, showgrid=True, gridcolor='#EEF3F0', ticksuffix='%'),
        yaxis=dict(title="", tickfont=dict(size=11)),
        margin=dict(t=92, b=62, l=200, r=30), showlegend=False,
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=12),
        uniformtext=dict(minsize=9, mode='show'))
    return fig

def fig_asesor_mes_vs_previo(d, mes, mes_previo, para_pdf=False):
    """Volumen de cada asesor en el mes elegido contra el anterior.

    Incluye a quien trabajó en cualquiera de los dos meses: si alguien dejó de
    aparecer, ese cero es justamente el dato que hay que ver.
    """
    if d.empty or not mes_previo:
        return None
    act = d[d['periodo'] == mes].groupby('user')[COL_ID].nunique()
    prev = d[d['periodo'] == mes_previo].groupby('user')[COL_ID].nunique()
    todos = sorted(set(act.index) | set(prev.index))
    if not todos:
        return None
    comp = pd.DataFrame({'Asesor': todos,
                         'act': [int(act.get(a, 0)) for a in todos],
                         'prev': [int(prev.get(a, 0)) for a in todos]})
    comp = comp.sort_values('act', ascending=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=comp['Asesor'], x=comp['prev'], name=mes_previo, orientation='h',
        marker=dict(color='#C6DED1', line=dict(color='#FFFFFF', width=1)),
        text=comp['prev'], textposition='outside', cliponaxis=False,
        textfont=dict(size=10), hovertemplate="%{y}<br>%{x} chats<extra></extra>"))
    fig.add_trace(go.Bar(
        y=comp['Asesor'], x=comp['act'], name=mes, orientation='h',
        marker=dict(color='#157347', line=dict(color='#FFFFFF', width=1)),
        text=comp['act'], textposition='outside', cliponaxis=False,
        textfont=dict(size=10, color='#0F5132'),
        hovertemplate="%{y}<br>%{x} chats<extra></extra>"))
    tope = max(comp[['act', 'prev']].values.max(), 1)
    for _, r in comp.iterrows():
        if r['prev'] == 0:
            txt, col = "nuevo", COLOR_MEJORA
        elif r['act'] == 0:
            txt, col = "sin actividad", COLOR_EMPEORA
        else:
            pct = (r['act'] - r['prev']) / r['prev'] * 100
            txt = f"{pct:+.0f}%"
            col = COLOR_MEJORA if pct > 0 else COLOR_EMPEORA if pct < 0 else COLOR_IGUAL
        fig.add_annotation(x=tope * 1.16, y=r['Asesor'], text=f"<b>{txt}</b>",
                           showarrow=False, xanchor='left', font=dict(size=11, color=col))
    fig.update_layout(
        barmode='group', height=max(190 + 52 * len(comp), 330), bargap=0.3, bargroupgap=0.1,
        title=dict(text=f"<b>Cada asesor: {mes} contra {mes_previo}</b>",
                   font=dict(color='#0F5132', size=19), x=0.01, xanchor='left'),
        xaxis=dict(title="Conversaciones", range=[0, tope * 1.38], showgrid=True,
                   gridcolor='#EEF3F0', zeroline=False),
        yaxis=dict(title="", tickfont=dict(size=11.5)),
        legend=dict(orientation='h', yanchor='top', y=-0.1, xanchor='center', x=0.5),
        margin=dict(t=80, b=75, l=135, r=90),
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=12),
        uniformtext=dict(minsize=9, mode='show'))
    return fig

# -----------------------------------------------------------
# EVOLUCIÓN POR ASESOR
# -----------------------------------------------------------
# El bloque global dice si el equipo mejoró; estos dos dicen quién. Sin esto,
# un mes "igual que el anterior" puede esconder que uno se llevó el doble de
# carga y otro desapareció.
AZUL_MENOS = '#3AAFB9'     # métricas donde menos es mejor: color propio para que
                           # una barra larga no se lea como un logro
METRICAS_ASESOR = [
    ('Conversaciones',      'conv',  MAS_ES_MEJOR,   '{:,.0f}'),
    ('% del total del mes', 'share', MAS_ES_MEJOR,   '{:,.1f}%'),
    ('FRT mediano',         'frt',   MENOS_ES_MEJOR, '{:,.0f} min'),
    ('Resolución mediana',  'res',   MENOS_ES_MEJOR, '{:,.0f} min'),
]

def metricas_por_asesor(d, mes):
    """Indicadores de cada asesor en un mes. La participación se calcula sobre
    el total de ESE mes, no sobre el total del período."""
    g = d[d['periodo'] == mes]
    if g.empty:
        return pd.DataFrame(columns=['Asesor', 'conv', 'share', 'frt', 'res'])
    total = g[COL_ID].nunique()
    out = g.groupby('user').agg(conv=(COL_ID, 'nunique'),
                                frt=('FRT_min', 'median'),
                                res=('res_time_wh_min', 'median')).reset_index()
    out['share'] = out['conv'] / total * 100 if total else np.nan
    return out.rename(columns={'user': 'Asesor'})

def _var_asesor(actual, previo, direccion):
    """Texto y color de la variación de un asesor, con los casos de borde que
    importan: el que recién entra y el que dejó de aparecer."""
    if pd.isna(previo) or previo == 0:
        return (COLOR_MEJORA, "nuevo") if pd.notna(actual) and actual > 0 else (COLOR_IGUAL, "")
    if pd.isna(actual) or actual == 0:
        return COLOR_EMPEORA, "sin actividad"
    pct = (actual - previo) / abs(previo) * 100
    if abs(pct) < 0.5:
        return COLOR_IGUAL, "="
    mejor = (actual > previo) if direccion == MAS_ES_MEJOR else (actual < previo)
    return (COLOR_MEJORA if mejor else COLOR_EMPEORA), f"{pct:+.0f}%"

def fig_tablero_asesores(d_linea, mes, mes_previo, para_pdf=False):
    """Una fila por asesor con cuatro indicadores, su posición dentro del equipo
    y su variación contra el mes anterior.

    La marca dorada sobre cada barra es el promedio del equipo: con esa
    referencia, cada barra se interpreta sola sin tener que buscar la fila del
    promedio abajo.
    """
    A = metricas_por_asesor(d_linea, mes)
    B = (metricas_por_asesor(d_linea, mes_previo) if mes_previo
         else pd.DataFrame(columns=A.columns))
    if A.empty and B.empty:
        return None
    nombres = sorted(set(A['Asesor']) | set(B['Asesor']),
                     key=lambda x: -float(A.set_index('Asesor')['conv'].get(x, 0) or 0))
    D = pd.DataFrame({'Asesor': nombres})
    for c in ('conv', 'share', 'frt', 'res'):
        D[c] = D['Asesor'].map(A.set_index('Asesor')[c]) if not A.empty else np.nan
        D[c + '_p'] = D['Asesor'].map(B.set_index('Asesor')[c]) if not B.empty else np.nan
    for c in ('conv', 'share'):
        D[c] = D[c].fillna(0)
        D[c + '_p'] = D[c + '_p'].fillna(0)
    # El promedio del equipo ignora a los que no trabajaron ese mes: incluir
    # ceros de gente ausente bajaría la referencia y haría ver bien a todos.
    prom = {c: D[c].replace(0, np.nan).mean() for c in ('conv', 'share', 'frt', 'res')}
    prom_p = {c: D[c + '_p'].replace(0, np.nan).mean() for c in ('conv', 'share', 'frt', 'res')}

    filas = nombres + ['__EQUIPO__']
    n = len(filas)
    fig = go.Figure()
    ANCHO_COL, X0 = 0.225, 0.155
    pista = ANCHO_COL - 0.045

    for ci, (titulo, clave, direccion, fmt) in enumerate(METRICAS_ASESOR):
        x0 = X0 + ci * ANCHO_COL
        serie = list(D[clave]) + [prom[clave]]
        serie_p = list(D[clave + '_p']) + [prom_p[clave]]
        tope = np.nanmax([v for v in serie if pd.notna(v)] + [1])
        fig.add_annotation(x=x0, y=1.055, xref='paper', yref='paper',
                           text=f"<b>{titulo.upper()}</b>", showarrow=False,
                           xanchor='left', font=dict(size=11.5, color='#0F5132'))
        for ri, (nombre, v, vp) in enumerate(zip(filas, serie, serie_p)):
            y = 1 - (ri + 0.5) / n
            equipo = nombre == '__EQUIPO__'
            fig.add_shape(type='rect', xref='paper', yref='paper', x0=x0, x1=x0 + pista,
                          y0=y - 0.036, y1=y - 0.022, fillcolor='#F0F5F2',
                          line=dict(width=0), layer='below')
            largo = 0 if (pd.isna(v) or not tope) else (v / tope) * pista
            if largo > 0:
                fig.add_shape(type='rect', xref='paper', yref='paper', x0=x0, x1=x0 + largo,
                              y0=y - 0.036, y1=y - 0.022, line=dict(width=0), layer='below',
                              fillcolor=('#C9A227' if equipo else
                                         '#157347' if direccion == MAS_ES_MEJOR else AZUL_MENOS))
            if not equipo and pd.notna(prom[clave]) and tope:
                xm = x0 + (prom[clave] / tope) * pista
                fig.add_shape(type='line', xref='paper', yref='paper', x0=xm, x1=xm,
                              y0=y - 0.040, y1=y - 0.018, line=dict(color='#C9A227', width=1.6))
            fig.add_annotation(x=x0, y=y + 0.030, xref='paper', yref='paper',
                               text=f"<b>{'—' if pd.isna(v) else fmt.format(v)}</b>",
                               showarrow=False, xanchor='left',
                               font=dict(size=15 if equipo else 14.5,
                                         color='#C9A227' if equipo else '#1A252C'))
            col, var = _var_asesor(v, vp, direccion)
            if var:
                fig.add_annotation(x=x0 + pista, y=y + 0.032, xref='paper', yref='paper',
                                   text=f"<b>{var}</b>", showarrow=False, xanchor='right',
                                   font=dict(size=12, color=col))
                if pd.notna(vp) and var != 'nuevo':
                    fig.add_annotation(x=x0 + pista, y=y + 0.008, xref='paper', yref='paper',
                                       text=f"desde {fmt.format(vp)}", showarrow=False,
                                       xanchor='right', font=dict(size=9, color='#8A9A93'))

    for ri, nombre in enumerate(filas):
        y = 1 - (ri + 0.5) / n
        equipo = nombre == '__EQUIPO__'
        fig.add_annotation(x=0.0, y=y + 0.012, xref='paper', yref='paper',
                           text=f"<b>{'PROMEDIO DEL EQUIPO' if equipo else nombre}</b>",
                           showarrow=False, xanchor='left',
                           font=dict(size=11 if equipo else 14,
                                     color='#C9A227' if equipo else '#0F5132'))
        if ri < n - 1:
            fig.add_shape(type='line', xref='paper', yref='paper', x0=0, x1=1,
                          y0=y - 0.058, y1=y - 0.058,
                          line=dict(color='#E5EBE8', width=1), layer='below')
    fig.add_shape(type='rect', xref='paper', yref='paper', x0=-0.012, x1=1.012,
                  y0=0.004, y1=1 - (n - 1) / n - 0.012, fillcolor='#FDF9EC',
                  line=dict(width=0), layer='below')

    base = f"contra {mes_previo}" if mes_previo else "sin mes anterior con qué comparar"
    fig.update_layout(
        height=150 + 90 * n, width=1500,
        title=dict(text=f"<b>Cada asesor en {mes}</b>"
                        f"<br><span style='font-size:12.5px;color:#8A9A93'>Valor del mes, "
                        f"barra de posición dentro del equipo y variación {base}. El verde es "
                        f"mejora y el rojo retroceso según la dirección de cada indicador.<br>"
                        f"La marca dorada sobre cada barra es el promedio del equipo, y las "
                        f"barras celestes son los indicadores donde menos es mejor.</span>",
                   font=dict(color='#0F5132', size=22), x=0.005, xanchor='left', y=0.975),
        xaxis=dict(visible=False, range=[0, 1]), yaxis=dict(visible=False, range=[0, 1]),
        margin=dict(t=158, b=20, l=25, r=55), showlegend=False,
        paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C'))
    return fig

def fig_evolucion_por_asesor(d_linea, mes, periodos_orden, para_pdf=False):
    """Un panel por asesor con su participación en cada mes del histórico.

    Va en PARTICIPACIÓN y no en conversaciones a propósito: en valores absolutos,
    con alguien en 643 y otro en 2, los asesores chicos quedan planos e ilegibles
    bajo una escala compartida, y con escala libre dejan de ser comparables.

    La línea punteada de cada panel es el PROMEDIO DE ESE ASESOR en los meses en
    que trabajó, no una meta de reparto parejo: comparar a cada uno contra sí
    mismo responde «¿está en su nivel?», que es la pregunta real. Los meses sin
    actividad quedan fuera de ese promedio, porque si no alguien que entró en
    octubre arrastraría ceros de meses en los que no existía.
    """
    meses = [m for m in periodos_orden if m in set(d_linea['periodo'])]
    if not meses:
        return None
    por_mes = {m: metricas_por_asesor(d_linea, m).set_index('Asesor')['share']
               for m in meses}
    act = metricas_por_asesor(d_linea, mes)
    nombres = sorted({a for s in por_mes.values() for a in s.index},
                     key=lambda x: -float(act.set_index('Asesor')['share'].get(x, 0) or 0))
    if not nombres:
        return None

    serie = {a: [float(por_mes[m].get(a, 0) or 0) for m in meses] for a in nombres}
    tope = max([v for a in serie for v in serie[a]] + [1]) * 1.32
    # El promedio propio va en el TÍTULO de cada panel y no como etiqueta sobre
    # la línea: ahí se montaba encima del valor del último mes.
    propios = {}
    for a in nombres:
        activos = [v for v in serie[a] if v > 0]
        propios[a] = float(np.mean(activos)) if activos else np.nan
    titulos = [(f"{a}<br><span style='font-size:10px;color:#A8861F'>su promedio "
                f"{propios[a]:.1f}%</span>") if pd.notna(propios[a]) and
               len([v for v in serie[a] if v > 0]) > 1 else a
               for a in nombres]

    ncols = 3 if len(nombres) <= 6 else 4
    nfilas = int(np.ceil(len(nombres) / ncols))
    fig = make_subplots(rows=nfilas, cols=ncols, subplot_titles=titulos,
                        horizontal_spacing=0.055, vertical_spacing=0.21)
    etiquetas = [m.split('·')[-1].strip()[:3] for m in meses]

    for k, a in enumerate(nombres):
        r, c = k // ncols + 1, k % ncols + 1
        vals = serie[a]
        activos = [v for v in vals if v > 0]
        propio = propios[a]
        fig.add_trace(go.Bar(
            x=etiquetas, y=vals,
            marker=dict(color=['#157347' if m == mes else '#C6DED1' for m in meses],
                        line=dict(color='#FFFFFF', width=1)),
            text=[f"{v:.1f}%" if v else "0" for v in vals],
            textposition='outside', cliponaxis=False, textfont=dict(size=10),
            showlegend=False, hovertemplate="%{x}<br>%{y:.1f}%<extra></extra>"), r, c)
        if pd.notna(propio) and len(activos) > 1:
            fig.add_hline(y=propio, line=dict(color='#C9A227', width=1.8, dash='dash'),
                          row=r, col=c)
        fig.update_yaxes(range=[0, tope], showgrid=True, gridcolor='#EEF3F0',
                         zeroline=False, ticksuffix='%', tickfont=dict(size=9), row=r, col=c)
        fig.update_xaxes(tickfont=dict(size=10.5), showgrid=False, row=r, col=c)
    for ann in fig.layout.annotations[:len(nombres)]:
        ann.font = dict(size=13.5, color='#0F5132', family='Inter, Segoe UI, sans-serif')

    fig.update_layout(
        height=175 + 350 * nfilas, width=1500, bargap=0.34,
        title=dict(text="<b>Cómo evolucionó la participación de cada asesor</b>"
                        f"<br><span style='font-size:12.5px;color:#8A9A93'>Porcentaje de las "
                        f"conversaciones del mes que tomó cada uno, en todos los meses del "
                        f"histórico, con {mes} resaltado.<br>La línea punteada es el promedio "
                        f"de cada asesor en los meses que trabajó: por encima cargó más que su "
                        f"propio nivel habitual, por debajo menos.</span>",
                   font=dict(color='#0F5132', size=22), x=0.005, xanchor='left', y=0.975),
        margin=dict(t=150, b=40, l=55, r=25),
        paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C'),
        uniformtext=dict(minsize=8, mode='show'))
    return fig

# -----------------------------------------------------------
# DESCARGABLES EN EXCEL
# -----------------------------------------------------------
# Las dos tablas comerciales que se miran para trabajar -- a quiénes se
# reasignó y qué se vendió -- se exportan con el mismo armador, así los dos
# archivos salen con la misma forma y una sola función que mantener.
from openpyxl.styles import Font, PatternFill, Alignment


def a_excel(hojas):
    """Arma un .xlsx en memoria a partir de {nombre_de_hoja: DataFrame}.

    Pensado para que el archivo se pueda usar apenas se abre: encabezado con el
    color de la marca, primera fila fijada, autofiltro y columnas al ancho del
    contenido. Las fechas van como texto ya formateado para que Excel no las
    reinterprete según la configuración regional de cada máquina.
    """
    buf = io.BytesIO()
    relleno = PatternFill('solid', fgColor='0F5132')
    with pd.ExcelWriter(buf, engine='openpyxl') as w:
        for nombre, dfh in hojas.items():
            if dfh is None or dfh.empty:
                dfh = pd.DataFrame({'Sin datos': ['No hay filas para los filtros elegidos']})
            hoja = str(nombre)[:31]            # Excel no admite nombres más largos
            dfh.to_excel(w, sheet_name=hoja, index=False)
            ws = w.sheets[hoja]
            for celda in ws[1]:
                celda.font = Font(color='FFFFFF', bold=True, size=11)
                celda.fill = relleno
                celda.alignment = Alignment(vertical='center', wrap_text=True)
            ws.freeze_panes = 'A2'
            ws.auto_filter.ref = ws.dimensions
            for col in ws.columns:
                largo = max((len(str(c.value)) for c in col if c.value is not None), default=10)
                ws.column_dimensions[col[0].column_letter].width = min(max(largo + 3, 12), 46)
            ws.row_dimensions[1].height = 24
    buf.seek(0)
    return buf.getvalue()


def _fecha_txt(serie, fmt='%d/%m/%Y %H:%M'):
    """Fecha como texto: Excel no la reinterpreta según la región de la máquina."""
    return pd.to_datetime(serie, errors='coerce').dt.strftime(fmt).fillna('—')


def _tel_txt(serie):
    """El teléfono como texto limpio.

    En el Excel del CRM el número viene como float, así que un `astype(str)`
    directo deja «5492215380597.0» y eso no se puede ni buscar ni copiar al
    WhatsApp. Se saca el decimal y se fuerza texto para que Excel no lo
    convierta a notación científica al abrirlo.
    """
    return (serie.astype(str).str.strip()
            .str.replace(r'\.0$', '', regex=True)
            .replace({'nan': '—', 'None': '—', '': '—'}))


def _demora_txt(horas):
    return horas.map(lambda h: '—' if pd.isna(h) else
                     (f"{h:.0f} h" if h < 48 else f"{h / 24:.0f} días"))


def tablas_reasignaciones(reas):
    """Las reasignaciones: una hoja con el detalle y otra con el resumen.

    Es la misma tabla que se ve en pantalla, con dos columnas más que ahí no
    entran (el teléfono y la fecha exacta en que el lead apareció en la mesa)
    porque en el Excel sí sirven para buscar y para cruzar con el broker.
    """
    if reas.empty:
        return pd.DataFrame(), pd.DataFrame()
    d = reas.sort_values('Primer Chat', ascending=False)
    det = pd.DataFrame({
        'Lead': d['contactName'],
        'Teléfono': _tel_txt(d['contactNumber']),
        'Monto': d['Monto'],
        'Broker': d['Broker'],
        'Atendió en comercial': d['Asesor'].fillna('Sin asignar'),
        'Primer mensaje': _fecha_txt(d['Primer Chat']),
        'Apareció en la mesa': _fecha_txt(d['Fecha Desenlace']),
        'Demora a la mesa': _demora_txt(d['Horas a Derivación']),
        'Horas a la mesa': d['Horas a Derivación'].round(1),
        'Chats': d['Conversaciones'],
        'Etiquetas': d['Etiquetas'],
    })
    res = (d.groupby(['Monto', 'Broker']).size().reset_index(name='Reasignaciones')
           .sort_values('Reasignaciones', ascending=False))
    res['% de la selección'] = (res['Reasignaciones'] / len(d) * 100).round(1)
    return det, res


def tablas_ganados(leads):
    """Lo que cerró el comercial: membresías y consultorías, con su perfil.

    Deja afuera las reasignaciones a propósito: son el otro negocio, tienen su
    propio descargable y sus propias columnas.
    """
    if leads.empty:
        return pd.DataFrame(), pd.DataFrame()
    g = leads[leads['Desenlace'].isin([DES_MEMBRESIA, DES_CONSULTORIA])]
    if g.empty:
        return pd.DataFrame(), pd.DataFrame()
    g = g.sort_values('Primer Chat', ascending=False)
    det = pd.DataFrame({
        'Cliente': g['contactName'],
        'Teléfono': _tel_txt(g['contactNumber']),
        'Qué contrató': g['Desenlace'],
        'Cerró': g['Asesor'].fillna('Sin asignar'),
        'Primer mensaje': _fecha_txt(g['Primer Chat']),
        'Fecha del cierre': _fecha_txt(g['Fecha Desenlace']),
        'Demora al cierre': _demora_txt(g['Horas a Desenlace']),
        'Horas al cierre': g['Horas a Desenlace'].round(1),
        'FRT (min laborales)': g['FRT_min'].round(0),
        'Chats': g['Conversaciones'],
        'Monto declarado': g['Monto'],
        'Broker': g['Broker'],
        'Etiquetas': g['Etiquetas'],
    })
    res = (g.groupby(['Desenlace', 'Asesor'], dropna=False).size()
           .reset_index(name='Ventas').sort_values('Ventas', ascending=False))
    res['Asesor'] = res['Asesor'].fillna('Sin asignar')
    res = res.rename(columns={'Desenlace': 'Qué contrató', 'Asesor': 'Cerró'})
    return det, res


# -----------------------------------------------------------
# CURVA DE APRENDIZAJE DE LOS CLIENTES NUEVOS
# -----------------------------------------------------------
def tramos_continuos(d, corte_dias=4):
    """Tramos de fechas con datos seguidos.

    Los Excel mensuales pueden dejar huecos: si falta febrero, un cliente dado de
    alta en enero mostraría cero consultas en su segunda semana y aplanaría la
    curva. Un alta solo sirve si su ventana de seguimiento entera cae dentro de
    UN tramo continuo.
    """
    if d.empty:
        return []
    dias = np.sort(pd.to_datetime(d['createdAt_dt']).dt.normalize().unique())
    if len(dias) == 0:
        return []
    tramos, ini, prev = [], dias[0], dias[0]
    for x in dias[1:]:
        if (x - prev) / np.timedelta64(1, 'D') > corte_dias:
            tramos.append((pd.Timestamp(ini), pd.Timestamp(prev)))
            ini = x
        prev = x
    tramos.append((pd.Timestamp(ini), pd.Timestamp(prev)))
    return tramos

def cohorte_clientes_nuevos(d, ventana_dias):
    """Altas utilizables: marcadas por el CRM como contacto nuevo y con la ventana
    de seguimiento completa dentro de un tramo continuo de datos.

    `isNewContact` resultó confiable sobre el export: una sola marca por contacto
    y siempre sobre su primera conversación. Es el único campo que distingue un
    alta real de un cliente viejo que reaparece.
    """
    if d.empty or 'isNewContact' not in d.columns:
        return pd.Series(dtype='datetime64[ns]'), 0
    marcados = d[d['isNewContact'] == True]
    if marcados.empty:
        return pd.Series(dtype='datetime64[ns]'), 0
    alta = marcados.groupby('contactNumber')['createdAt_dt'].min()
    alta = pd.to_datetime(alta)
    tramos = tramos_continuos(d)
    ok = [c for c, t in alta.items()
          if any(a <= t and t + pd.Timedelta(days=ventana_dias) <= b for a, b in tramos)]
    return alta[alta.index.isin(ok)], len(alta) - len(ok)

def curva_relativa_semanal(d, base_madura, min_altas=10, semanas_max=16, seed=7):
    """Ritmo semanal de los clientes nuevos, medido COMO MÚLTIPLO del ritmo de un
    cliente maduro. 1,0 significa «ya consulta como cualquier otro».

    Relativo y no absoluto a propósito: el número absoluto depende del tamaño de
    la cartera y del mes, y no se puede comparar entre períodos. El múltiplo sí.

    Tres decisiones que definen el resultado:

    · La cohorte es VARIABLE: cada alta aporta a la semana `s` solo si esa semana
      entera cae dentro de su tramo continuo de datos. Así se llega mucho más
      lejos en el eje que con cohorte fija, al costo de que `n` baje. Por eso `n`
      se informa semana por semana y la banda se ensancha sola cuando quedan pocos.

    · La banda es un intervalo de confianza del PROMEDIO por bootstrap, no la
      dispersión entre clientes. Con 0,3 consultas por cliente y semana, la
      mayoría de los clientes tiene 0 esa semana: los percentiles darían 0 en
      casi todas y la banda no diría nada. Lo que sí importa acá es cuánta
      confianza merece el promedio, y eso es lo que muestra.

    · La conversación del alta no cuenta: existe por definición.
    """
    if d.empty or not base_madura:
        return pd.DataFrame()
    alta, _ = cohorte_clientes_nuevos(d, 0)
    if len(alta) < min_altas:
        return pd.DataFrame()
    tramos = tramos_continuos(d)
    fin_de = {}
    for c, t in alta.items():
        for a, b in tramos:
            if a <= t <= b:
                fin_de[c] = b
                break

    u = d[d['contactNumber'].isin(alta.index)].copy()
    u['_alta'] = u['contactNumber'].map(alta)
    u['_d'] = (pd.to_datetime(u['createdAt_dt']) - u['_alta']).dt.days
    primera = set(u.sort_values('createdAt_dt').groupby('contactNumber')[COL_ID].first())
    u = u[(u['_d'] >= 0) & (~u[COL_ID].isin(primera))]
    u['_sem'] = u['_d'] // 7
    por = u.groupby(['contactNumber', '_sem'])[COL_ID].nunique()

    semanal_maduro = base_madura * 7
    rng = np.random.default_rng(seed)       # fijo: si no, la banda cambia en cada recarga
    filas = []
    for s in range(semanas_max + 1):
        elegibles = [c for c, t in alta.items()
                     if c in fin_de and t + pd.Timedelta(weeks=s + 1) <= fin_de[c]]
        if len(elegibles) < min_altas:
            break
        v = np.array([float(por.get((c, s), 0)) for c in elegibles])
        bs = np.array([rng.choice(v, len(v), replace=True).mean() for _ in range(800)])
        filas.append({
            'semana': s, 'n': len(elegibles), 'chats': int(v.sum()),
            'tasa': v.mean(), 'ratio': v.mean() / semanal_maduro,
            'lo': np.percentile(bs, 2.5) / semanal_maduro,
            'hi': np.percentile(bs, 97.5) / semanal_maduro,
        })
    return pd.DataFrame(filas)

def semana_de_madurez(curva):
    """Primera semana en la que el intervalo de confianza ya contiene el nivel
    maduro: desde ahí el cliente nuevo deja de distinguirse estadísticamente de
    cualquier otro. Es una respuesta más honesta que «cuando la línea cruza 1»,
    que con pocos casos cruza por azar."""
    if curva.empty:
        return None
    for _, r in curva.iterrows():
        if r['lo'] <= 1.0 <= r['hi']:
            return int(r['semana'])
    return None

def clientes_sin_retorno(d, ventana_dias=21):
    """Proporción de altas que no volvieron a consultar en la ventana."""
    alta, _ = cohorte_clientes_nuevos(d, ventana_dias)
    if len(alta) < 8:
        return None, 0
    u = d[d['contactNumber'].isin(alta.index)].copy()
    u['_alta'] = u['contactNumber'].map(alta)
    u['_d'] = (pd.to_datetime(u['createdAt_dt']) - u['_alta']).dt.days
    primera = set(u.sort_values('createdAt_dt').groupby('contactNumber')[COL_ID].first())
    u = u[(u['_d'] >= 0) & (u['_d'] <= ventana_dias) & (~u[COL_ID].isin(primera))]
    volvieron = u['contactNumber'].nunique()
    return (len(alta) - volvieron) / len(alta), len(alta)

def fig_curva_aprendizaje(curva, para_pdf=False):
    """Cuántas veces más que un cliente maduro consulta un cliente nuevo, semana
    a semana desde su alta, hasta que la diferencia desaparece."""
    if curva.empty:
        return None
    x = curva['semana'].tolist()
    mad = semana_de_madurez(curva)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x + x[::-1], y=curva['hi'].tolist() + curva['lo'].tolist()[::-1],
        fill='toself', fillcolor='rgba(21,115,71,0.18)', mode='lines',
        line=dict(width=0), name='Margen de confianza del promedio', hoverinfo='skip'))
    # Nivel del cliente maduro: la referencia contra la que se mide todo.
    fig.add_hline(y=1.0, line=dict(color='#C9A227', width=2.5, dash='dash'))
    fig.add_annotation(x=0.0, xref='paper', y=1.0, text="<b>Nivel de cliente maduro</b>",
                       showarrow=False, xanchor='left', yanchor='bottom',
                       xshift=4, yshift=4, font=dict(size=11.5, color='#A8861F'))
    if mad is not None:
        # Una línea en el corte, no una franja: sombrear desde la semana 1 teñía
        # siete octavos del gráfico y lo dejaba lavado sin agregar información.
        fig.add_vline(x=mad - 0.5, line=dict(color='#A8861F', width=1.6, dash='dot'))
        fig.add_annotation(x=mad - 0.5, y=1.0, yref='paper', yanchor='top', yshift=-6,
                           text=f"<b>desde la semana {mad}</b><br>"
                                "<span style='font-size:10px'>indistinguible de "
                                "un cliente maduro</span>",
                           showarrow=False, xanchor='left', xshift=7, align='left',
                           font=dict(size=11, color='#A8861F'))
    fig.add_trace(go.Scatter(
        x=x, y=curva['ratio'], mode='lines+markers+text', name='Cliente nuevo',
        line=dict(color='#0F5132', width=3.4),
        marker=dict(size=9, color='#0F5132', line=dict(color='#FFFFFF', width=2)),
        text=[f"<b>{v:.2f}x</b>" for v in curva['ratio']], textposition='top center',
        textfont=dict(size=11.5 if para_pdf else 10.5, color='#0F5132'),
        hovertemplate="semana %{x}<br>%{y:.2f} veces un cliente maduro<extra></extra>"))
    # Cuántas altas sostienen cada punto: sin esto, la cola se lee como si valiera
    # lo mismo que el arranque.
    # En papel las etiquetas del eje son más grandes y el «n=» se les montaba
    # encima: se baja un poco más cuando la figura va al PDF.
    for _, r in curva.iterrows():
        fig.add_annotation(x=r['semana'], y=0, yref='paper',
                           yshift=-38 if para_pdf else -26,
                           text=f"n={int(r['n'])}", showarrow=False,
                           font=dict(size=11 if para_pdf else 9.5, color='#8A9A93'))

    tope = max(curva['hi'].max(), curva['ratio'].max(), 1.0) * 1.22
    sub = (f"Desde la <b>semana {mad}</b> el margen de confianza ya contiene el nivel "
           f"maduro: a partir de ahí un cliente nuevo no se distingue de cualquier otro."
           if mad is not None else
           "Dentro del rango observable todavía no alcanza el nivel de un cliente maduro.")
    fig.update_layout(
        height=480,
        title=dict(text="<b>Cuánto más consulta un cliente nuevo, semana a semana</b>"
                        f"<br><span style='font-size:12.5px;color:#8A9A93'>Ritmo de cada "
                        f"semana desde el alta, medido en veces el ritmo de un cliente ya "
                        f"instalado. {sub}<br>La sombra es el margen de confianza del "
                        f"promedio, no la dispersión entre clientes: se ensancha sola "
                        f"cuando quedan pocas altas con esa antigüedad cumplida.</span>",
                   font=dict(color='#0F5132', size=19), x=0.01, xanchor='left'),
        xaxis=dict(title="Semanas desde el alta", dtick=1, showgrid=True,
                   gridcolor='#EEF3F0', zeroline=False,
                   range=[-0.45, max(x) + 0.45]),
        yaxis=dict(title="Veces el ritmo de un cliente maduro", showgrid=True,
                   gridcolor='#EEF3F0', zeroline=False, range=[0, tope],
                   ticksuffix='x'),
        legend=dict(orientation='h', yanchor='top', y=-0.22, xanchor='center', x=0.5,
                    font=dict(size=11)),
        margin=dict(t=128, b=108, l=75, r=35), hovermode='x unified',
        paper_bgcolor='#FFFFFF' if para_pdf else 'rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter, Segoe UI, sans-serif', color='#1A252C', size=12))
    return fig

def ritmo_cliente_maduro(d, dias_min=14):
    """Consultas por cliente y por día de un cliente ya instalado. Es la línea
    contra la cual se mide si un cliente nuevo ya se normalizó.

    Dos definiciones, de mejor a peor, porque la primera no siempre se puede:

    1. Quienes ya existían ANTES del último tramo continuo de datos. Es la más
       limpia: son clientes con antigüedad comprobada.
    2. Si los datos tienen un solo tramo —no hay «antes»—, todos los contactos
       del tramo salvo las altas recientes. Menos preciso, porque adentro puede
       quedar algún cliente de meses anteriores que no está marcado, pero es
       preferible a no poder dibujar la curva.
    """
    if d.empty:
        return None
    tramos = tramos_continuos(d)
    if not tramos:
        return None
    ini, fin = tramos[-1]
    dias = (fin - ini).days
    if dias < dias_min:
        return None
    reciente = d[pd.to_datetime(d['createdAt_dt']) >= ini]

    previos = set(d[pd.to_datetime(d['createdAt_dt']) < ini]['contactNumber'])
    if len(previos) >= 20:
        sub = reciente[reciente['contactNumber'].isin(previos)]
        return sub[COL_ID].nunique() / len(previos) / max(dias, 1)

    # Respaldo: todos menos las altas del propio tramo.
    nuevos = set(reciente[reciente['isNewContact'] == True]['contactNumber'])
    maduros = set(reciente['contactNumber']) - nuevos
    if len(maduros) < 20:
        return None
    sub = reciente[reciente['contactNumber'].isin(maduros)]
    return sub[COL_ID].nunique() / len(maduros) / max(dias, 1)

def tabla_metricas_meses(matriz, mes, parciales=None):
    """Matriz indicador × mes, con el mes elegido marcado y el promedio al final.

    El promedio se calcula solo sobre meses completos: un mes a medio terminar
    arrastraría los totales hacia abajo y haría parecer que todos los meses
    enteros estuvieron por encima de lo normal.
    """
    if matriz.empty:
        return pd.DataFrame()
    parciales = parciales or set()
    completos = matriz[~matriz['periodo'].isin(parciales)]
    base_prom = completos if not completos.empty else matriz
    filas = []
    for etiqueta, clave, direccion, fmt in METRICAS_MES:
        fila = {'Indicador': etiqueta}
        for _, r in matriz.iterrows():
            cab = r['periodo']
            if r['periodo'] in parciales:
                cab += " (parcial)"
            if r['periodo'] == mes:
                cab = "\u25b8 " + cab
            fila[cab] = "—" if pd.isna(r[clave]) else fmt.format(r[clave])
        prom = base_prom[clave].mean()
        fila['Promedio'] = "—" if pd.isna(prom) else fmt.format(prom)
        filas.append(fila)
    return pd.DataFrame(filas)

def figuras_asesores_mensual(d_linea, linea, mes, periodos_orden):
    """Bloque de asesores de UN mes, con todas sus comparaciones adelante."""
    items = []
    matriz = metricas_por_mes(d_linea, periodos_orden)
    if matriz.empty or mes not in set(matriz['periodo']):
        return items
    i = matriz.index[matriz['periodo'] == mes][0]
    mes_previo = matriz.loc[i - 1, 'periodo'] if i > 0 else None
    parciales = meses_parciales(d_linea, matriz)
    d_mes = d_linea[d_linea['periodo'] == mes]
    dias = dias_habiles_efectivos(d_mes['createdAt_dt'])
    parcial, hab_con, hab_mes = cobertura_del_mes(d_mes, mes)

    base_txt = (f"Cada número se compara contra {mes_previo}. " if mes_previo
                else "Es el primer mes del histórico, así que todavía no hay contra qué comparar. ")
    aviso = ("" if not parcial else
             f"ATENCIÓN: el mes está incompleto — hay datos de {hab_con} de los {hab_mes} "
             f"días hábiles. Los totales no se pueden comparar contra un mes entero y se "
             f"marcan como no comparables; los indicadores por día y los tiempos sí valen. ")
    items.append({'tipo': 'kpis',
                  'titulo': f"{mes} en números · {linea}",
                  'desc': aviso + base_txt + f"Medido sobre {dias} días hábiles con datos, con "
                          f"jornada de {HORARIO_TXT} hs. El color de la variación sigue la "
                          "dirección de mejora de cada indicador, no el signo: una suba del "
                          "FRT es una suba, pero no es una mejora.",
                  'obj': kpis_mes_comparado(matriz, mes, parcial)})

    f = fig_evolucion_destacada(matriz, mes, 'conv', "Conversaciones", para_pdf=True,
                                parciales=parciales)
    if f is not None:
        items.append(_item(
            f"Dónde se ubica {mes} en la serie",
            "Volumen de cada mes del histórico, con el mes analizado resaltado y el promedio "
            "del período como línea de referencia. Debajo de cada barra, su distancia al "
            "promedio. Sirve para separar un mes flojo de una tendencia.", f, ratio=0.235))

    f = fig_variacion_metricas(matriz, mes, 'anterior', para_pdf=True, parcial=parcial)
    if f is not None:
        items.append(_item(
            f"Qué mejoró y qué empeoró respecto del mes anterior",
            "Variación de cada indicador contra el mes previo. El verde es mejora y el rojo "
            "retroceso según la dirección propia de cada métrica: en volumen conviene subir, "
            "en tiempos de respuesta conviene bajar. Al lado de cada barra, los dos valores "
            "absolutos que originan el porcentaje.", f, ancho='medio', ratio=1.05))

    f = fig_variacion_metricas(matriz, mes, 'promedio', para_pdf=True, parcial=parcial)
    if f is not None:
        items.append(_item(
            f"Cómo se compara {mes} contra el resto de los meses",
            "La misma lectura, pero contra el promedio de todos los demás meses en vez del "
            "mes anterior. Distingue un cambio puntual de una diferencia sostenida: un mes "
            "puede mejorar contra el anterior y seguir por debajo de su propia historia.",
            f, ancho='medio', ratio=1.05))

    # Reemplaza al gráfico de barras enfrentadas: dice lo mismo sobre volumen y
    # además agrega participación, FRT y resolución en el mismo espacio.
    f = fig_tablero_asesores(d_linea, mes, mes_previo, para_pdf=True)
    if f is not None:
        items.append(_item(
            f"Cada asesor en {mes}, indicador por indicador",
            "Cuatro indicadores por asesor con su valor del mes, su posición dentro del equipo "
            "y la variación contra el mes anterior. La marca dorada sobre cada barra es el "
            "promedio del equipo, así cada fila se interpreta sin buscar la referencia abajo. "
            "Las barras celestes son los indicadores donde menos es mejor: una barra larga de "
            "FRT no es un logro. Incluye a quien trabajó en cualquiera de los dos meses: si "
            "alguien desaparece, ese cero es el dato.",
            f, ratio=f.layout.height / f.layout.width, solo=True))

    f = fig_evolucion_por_asesor(d_linea, mes, periodos_orden, para_pdf=True)
    if f is not None:
        items.append(_item(
            "Cómo evolucionó la participación de cada asesor",
            "Un panel por asesor con todos los meses del histórico. Va medido en participación "
            "y no en conversaciones porque, con un asesor en 600 chats y otro en 2, los chicos "
            "quedarían planos bajo una escala compartida. La línea punteada de cada panel es el "
            "promedio de ese asesor en los meses que trabajó: compara a cada uno contra su "
            "propio nivel, no contra una meta de reparto que nadie acordó.",
            f, ratio=f.layout.height / f.layout.width, solo=True))

    tm = tabla_metricas_meses(matriz, mes, parciales)
    if not tm.empty:
        items.append({'tipo': 'tabla', 'titulo': "Todos los indicadores, mes por mes",
                      'solo': True,
                      'desc': f"El histórico completo en una sola vista. La columna marcada con ▸ "
                              f"es {mes}; la última es el promedio de todos los meses. "
                              "Permite ver si un valor del mes es excepcional o es el ritmo normal.",
                      'obj': tm})

    # El resto del bloque, ya calculado solo sobre el mes.
    items += figuras_asesores(d_mes, linea, [mes], mensual=True)
    return items

def figuras_asesores(d, linea, periodos_orden, mensual=False):
    """Todo el bloque de asesores, calculado sobre `d` (ya filtrado a esa línea)."""
    items = []
    if d.empty:
        return items

    conv = d[COL_ID].nunique()
    cont = d['contactNumber'].nunique()
    dias = dias_habiles_efectivos(d['createdAt_dt'])
    # En modo mensual estos dos bloques los pone figuras_asesores_mensual con sus
    # comparaciones, y el volumen mes a mes sería una única barra sin contexto.
    if not mensual:
        items.append({'tipo': 'kpis', 'titulo': f"Capacidad instalada · {linea}",
                      'desc': f"Medido sobre {dias} días hábiles reales del período, con jornada de "
                              f"{HORARIO_TXT} hs. Todos los tiempos descuentan noches, fines de semana y feriados.",
                      'obj': [("Conversaciones", f"{conv:,}"), ("Clientes atendidos", f"{cont:,}"),
                              ("Chats por cliente", f"{conv/cont:.2f}" if cont else "s/d"),
                              ("Chats por día hábil", f"{conv/dias:.1f}" if dias else "s/d"),
                              ("Chats por hora", f"{conv/dias/HORAS_JORNADA:.1f}" if dias else "s/d"),
                              ("FRT mediano", f"{d['FRT_min'].median():.0f} min" if d['FRT_min'].notna().any() else "s/d"),
                              ("FRT p90", f"{d['FRT_min'].quantile(0.9):.0f} min" if d['FRT_min'].notna().any() else "s/d"),
                              ("Resolución mediana", f"{d['res_time_wh_min'].median():.0f} min" if d['res_time_wh_min'].notna().any() else "s/d")]})

        # 1 · Volumen mes a mes
        dm = d.groupby('periodo')[COL_ID].nunique().reset_index(name='Chats').sort_values('periodo')
        f = px.bar(dm, x='periodo', y='Chats', text='Chats', color_discrete_sequence=['#157347'],
                   category_orders={'periodo': periodos_orden}, title="Volumen Mensual de Conversaciones")
        f.update_traces(textposition='outside', cliponaxis=False, textfont=dict(size=14))
        _tema_pdf(f, 400, inf=90)
        f.update_layout(xaxis_title="", yaxis_title="Conversaciones", xaxis=dict(tickangle=-25))
        items.append(_item("Volumen de trabajo mes a mes",
                           "Conversaciones únicas iniciadas en cada mes. Es la medida de carga: cuánto "
                           "volumen tuvo que absorber el equipo. Compararlo contra la dotación del mes "
                           "muestra si el crecimiento se está acompañando con gente.", f, ratio=0.235))

    # 2 · Carga horaria
    dh = d[(d['hora'] >= HORA_GRAF_INI) & (d['hora'] <= HORA_GRAF_FIN)]
    if not dh.empty:
        dh = dh.groupby('hora_30m')[COL_ID].nunique().reset_index(name='Chats')
        f = px.area(dh, x='hora_30m', y='Chats', markers=True, color_discrete_sequence=['#157347'],
                    title=f"Carga por Franja Horaria ({HORARIO_TXT} hs)")
        f.update_traces(marker=dict(size=7, color='#0F5132'), line=dict(color='#0F5132', width=2),
                        fillcolor='rgba(21,115,71,0.18)')
        _tema_pdf(f, 400, inf=95)
        f.update_layout(xaxis_title="Franja de 30 minutos", yaxis_title="Conversaciones",
                        xaxis=dict(tickangle=-45))
        items.append(_item("A qué hora del día llega la demanda",
                           "Conversaciones acumuladas del período por franja de media hora. Marca dónde "
                           "poner gente: el pico define la dotación mínima y los valles, el margen para "
                           "tareas que no son atención.", f, ratio=0.235))

    # 3 · Mapa de calor
    dhm = d[(d['hora'] >= HORA_GRAF_INI) & (d['hora'] <= HORA_GRAF_FIN) &
            (~d['dia_semana'].isin(['Sábado', 'Domingo']))]
    if not dhm.empty:
        hc = dhm.groupby(['dia_semana', 'hora'])[COL_ID].nunique().reset_index(name='Chats')
        horas = list(range(HORA_GRAF_INI, HORA_GRAF_FIN + 1))
        pv = hc.pivot(index='dia_semana', columns='hora', values='Chats').reindex(
            index=DAY_ORDER_LABORAL, columns=horas).fillna(0)
        z = pv.values
        zmax = z.max() if z.max() > 0 else 1
        xs = [f"{h:02d}h" for h in horas]
        f = go.Figure(go.Heatmap(z=z, x=xs, y=list(pv.index), colorscale=BDI_HEATSCALE,
                                 xgap=4, ygap=4, zmin=0, zmax=zmax,
                                 colorbar=dict(title=dict(text="Chats", font=dict(size=13)),
                                               thickness=14, len=0.8, outlinewidth=0)))
        anns = []
        for i, dia in enumerate(pv.index):
            for j, h in enumerate(horas):
                v = z[i][j]
                if v:
                    anns.append(dict(x=xs[j], y=dia, text=f"<b>{int(v)}</b>", showarrow=False,
                                     font=dict(color='#FFFFFF' if v / zmax > 0.6 else '#14382A', size=13)))
        f.update_layout(annotations=anns,
                        title=dict(text="Concentración de Conversaciones por Día y Hora",
                                   font=dict(color='#0F5132', size=19), x=0.01))
        _tema_pdf(f, 420, izq=110, inf=40)
        f.update_xaxes(side='top', showgrid=False, ticks='', title=None,
                       tickfont=dict(color='#0F5132', size=14))
        f.update_yaxes(showgrid=False, autorange='reversed', ticks='', title=None,
                       tickfont=dict(color='#0F5132', size=15))
        f.update_layout(plot_bgcolor='#FBFDFC')
        pico = hc.loc[hc['Chats'].idxmax()]
        items.append(_item("Distribución de la demanda por día y hora",
                           f"Cruce de día de semana y hora. El pico del período fue {pico['dia_semana']} "
                           f"a las {int(pico['hora']):02d}:00, con {int(pico['Chats'])} conversaciones. "
                           "Las celdas más intensas marcan las franjas de mayor concentración, que son "
                           "las que conviene tener cubiertas.",
                           f, ratio=0.235))

    # 4 · Composición mensual por asesor
    f = fig_composicion_mensual(d, periodos_orden, top_n=5, para_pdf=True)
    if f is not None:
        _tema_pdf(f, 700, leyenda=True, inf=150)
        f.update_layout(margin=dict(t=70, b=150, l=90, r=150), legend=dict(font=dict(size=15)))
        items.append(_item("Reparto del volumen dentro del equipo, mes a mes",
                           "Cada barra es un mes completo, dividido por asesor. Los cinco de mayor "
                           "volumen de cada mes siempre muestran nombre, cantidad y porcentaje: cuando "
                           "la porción es demasiado fina para escribir adentro, la etiqueta se ubica "
                           "arriba de la barra con una flecha hasta su porción. Sirve para ver cómo se "
                           "distribuye la carga y cómo "
                           "evoluciona esa distribución a lo largo del año.", f, ratio=0.50, solo=True))

    # 5 · Rendimiento por asesor (tabla)
    mu = metricas_usuario_linea(d)
    if not mu.empty:
        tabla = mu[['user', 'Chats', '% de la Línea', 'Chats/Día', 'Contactos', 'Chats/Contacto',
                    'FRT_Mediano', 'FRT_p90', 'Resolucion_Mediana']].rename(columns={
            'user': 'Asesor', '% de la Línea': '% del total', 'Chats/Contacto': 'Chats/cliente',
            'FRT_Mediano': 'FRT med. (min)', 'FRT_p90': 'FRT p90 (min)',
            'Resolucion_Mediana': 'Resolución med. (min)'})
        items.append({'tipo': 'tabla', 'titulo': "Detalle por asesor", 'solo': True,
                      'desc': "Volumen, ritmo diario y tiempos de cada asesor dentro de esta línea. La "
                              "mediana describe la respuesta habitual; el p90, el tiempo que espera el "
                              "10% de conversaciones más demoradas. Una mediana baja junto a un p90 alto "
                              "indica casos puntuales que quedan sin seguimiento, no una demora general.",
                      'obj': tabla})

        orden_p90 = mu.sort_values('FRT_p90', na_position='first')['user'].tolist()
        comp_p = mu.melt(id_vars='user', value_vars=['FRT_Mediano', 'FRT_p90'],
                         var_name='Métrica', value_name='Minutos')
        comp_p['Métrica'] = comp_p['Métrica'].map({'FRT_Mediano': 'Mediana', 'FRT_p90': 'p90 (la cola)'})
        f = px.bar(comp_p, x='Minutos', y='user', color='Métrica', orientation='h', barmode='group',
                   color_discrete_map={'Mediana': '#157347', 'p90 (la cola)': '#C9A227'},
                   category_orders={'user': orden_p90},
                   title="Velocidad de Respuesta en Minutos de Jornada: Mediana vs. p90")
        f.update_traces(texttemplate='%{x:.0f}', textposition='outside', cliponaxis=False,
                        textfont=dict(size=13))
        _tema_pdf(f, 400, leyenda=True, izq=120, inf=120)
        f.update_layout(xaxis_title="", yaxis_title="", legend=dict(title=dict(text="")))
        f.update_yaxes(tickfont=dict(size=15))
        items.append(_item("Tiempo de respuesta habitual y cola, por asesor",
                           "Dos barras por asesor: la mediana de la primera respuesta y el p90. La "
                           "distancia entre ambas muestra cuán uniforme es la atención. Medido en "
                           "minutos de jornada, de modo que un mensaje recibido a las 20:00 empieza a "
                           "contar recién al día hábil siguiente.", f, ratio=0.235))

    # 6 · Semáforo
    tr = d['FRT_min'].apply(clasificar_tramo).value_counts().reindex(ORDEN_TRAMOS).fillna(0).reset_index()
    tr.columns = ['Tramo', 'Chats']
    total_tr = tr['Chats'].sum()
    base_tr = int(d['FRT_min'].notna().sum())
    tr['Texto'] = tr.apply(lambda r: f"{int(r['Chats'])} ({r['Chats']/total_tr*100:.0f}%)" if total_tr else "", axis=1)
    f = px.bar(tr[::-1], x='Chats', y='Tramo', orientation='h', text='Texto', color='Tramo',
               color_discrete_map=TRAMO_COLORS, category_orders={'Tramo': ORDEN_TRAMOS[::-1]},
               title="Tiempo hasta la Primera Respuesta")
    f.update_traces(textposition='outside', cliponaxis=False, textfont=dict(size=14))
    _tema_pdf(f, 380, izq=170)
    f.update_layout(xaxis_title="Conversaciones", yaxis_title="")
    items.append(_item("Distribución del tiempo de primera respuesta",
                       f"La mediana resume, pero no muestra los extremos. Acá está la distribución en "
                       f"cuatro tramos sobre las {base_tr:,} conversaciones que tuvieron respuesta "
                       "registrada. El tramo de más de 60 minutos es el relevante: son conversaciones "
                       "en las que el cliente ya percibió una demora.", f, ratio=0.235))

    # 7 · Patrimonio por asesor
    fp = fig_patrimonio_por_asesor(d, para_pdf=True)
    if fp is not None:
        fp.update_layout(margin=dict(t=80, b=80, l=40, r=40))
        items.append(_item("Composición patrimonial de cada cartera",
                           "Una torta por asesor con la cantidad de conversaciones y el peso de cada "
                           "segmento dentro de su cartera. Atender patrimonios altos y atender volumen "
                           "de tickets chicos son cargas de naturaleza distinta, y esto permite "
                           "distinguirlas.", fp, ratio=fp.layout.height / 1350.0, solo=True))

    # 8 · Brokers y segmentos (tortas, media página cada una)
    dexp = d.explode('brokers')
    dexp = dexp[dexp['brokers'].notna()]
    if not dexp.empty:
        bu = dexp.drop_duplicates(subset=['contactNumber', 'brokers'])['brokers'].value_counts().reset_index()
        bu.columns = ['Broker', 'Personas']
        f = px.pie(bu, values='Personas', names='Broker', hole=0.45, color='Broker',
                   color_discrete_map=BROKER_COLORS, title="Personas Únicas por Broker")
        f.update_traces(texttemplate='<b>%{value}</b><br>%{percent}', textposition='auto',
                        textfont=dict(size=19), outsidetextfont=dict(size=14, color='#1A252C'),
                        marker=dict(line=dict(color='#FFFFFF', width=2)), automargin=True)
        _tema_pdf(f, 560, leyenda=True, izq=20, inf=130)
        # Margen superior generoso: las etiquetas que salen afuera de la torta se
        # escribían encima del título.
        f.update_layout(legend=dict(font=dict(size=16)), margin=dict(t=96, b=130, l=40, r=40))
        items.append(_item("Con qué brokers opera la cartera",
                           "Personas distintas atendidas por broker, no cantidad de conversaciones: "
                           "evita que un cliente muy conversador distorsione el peso de su plataforma.",
                           f, ancho='medio', ratio=0.86))

    dt = d[d['tier'] != 'Sin Etiqueta Monto']
    if not dt.empty:
        tu = dt.drop_duplicates(subset=['contactNumber', 'tier'])['tier'].value_counts().reindex(TIERS).dropna().reset_index()
        tu.columns = ['Segmento', 'Personas']
        f = px.pie(tu, values='Personas', names='Segmento', hole=0.45, color='Segmento',
                   color_discrete_map=TIER_COLORS, category_orders={'Segmento': TIERS},
                   title="Personas Únicas por Segmento Patrimonial")
        f.update_traces(texttemplate='<b>%{value}</b><br>%{percent}', textposition='auto',
                        textfont=dict(size=19), outsidetextfont=dict(size=14, color='#1A252C'),
                        marker=dict(line=dict(color='#FFFFFF', width=2)), automargin=True)
        _tema_pdf(f, 560, leyenda=True, izq=20, inf=150)
        f.update_layout(legend=dict(font=dict(size=15)), margin=dict(t=96, b=150, l=40, r=40))
        items.append(_item("Cómo se reparte el patrimonio de la base",
                           "Clientes distintos por tramo de monto declarado. Es el mapa de a quién se "
                           "está atendiendo, independiente de cuánto escriba cada uno.",
                           f, ancho='medio', ratio=0.86))

    # 9 · Fricción y SLA
    if not dexp.empty:
        fr = dexp.groupby('brokers').agg(Chats=(COL_ID, 'nunique'),
                                         Usuarios=('contactNumber', 'nunique')).reset_index()
        fr['Ratio'] = fr['Chats'] / fr['Usuarios']
        fr = fr.sort_values('Ratio')          # ascendente: plotly apila de abajo hacia arriba
        f = px.bar(fr, x='Ratio', y='brokers', orientation='h', text='Ratio',
                   color='brokers', color_discrete_map=BROKER_COLORS,
                   category_orders={'brokers': fr['brokers'].tolist()},
                   title="Conversaciones por Cliente, según Broker")
        f.update_traces(texttemplate='%{text:.2f}', textposition='outside', cliponaxis=False,
                        textfont=dict(size=17))
        _tema_pdf(f, 360, izq=120)
        f.update_xaxes(tickfont=dict(size=15)); f.update_yaxes(tickfont=dict(size=16))
        f.update_layout(xaxis_title="Chats por cliente único", yaxis_title="")
        items.append(_item("Consultas por cliente según plataforma",
                           "Conversaciones divididas por clientes únicos de cada broker. Un valor alto "
                           "indica que el mismo cliente vuelve a escribir más veces, lo que suele "
                           "responder a fricción operativa de esa plataforma y se trabaja con "
                           "instructivos o soporte.", f, ancho='medio', ratio=0.52))

    if not dt.empty:
        sla = dt.groupby('tier')['FRT_min'].median().reindex(TIERS).dropna().reset_index()
        f = px.bar(sla, x='FRT_min', y='tier', orientation='h', text='FRT_min', color='tier',
                   color_discrete_map=TIER_COLORS, category_orders={'tier': TIERS},
                   title="Tiempo de Respuesta según Patrimonio")
        f.update_traces(texttemplate='%{text:.1f} min', textposition='outside', cliponaxis=False,
                        textfont=dict(size=17))
        _tema_pdf(f, 360, izq=165)
        f.update_xaxes(tickfont=dict(size=15)); f.update_yaxes(tickfont=dict(size=16))
        f.update_layout(xaxis_title="Minutos de jornada (mediana)", yaxis_title="")
        items.append(_item("Tiempo de respuesta según segmento patrimonial",
                           "Mediana de primera respuesta por tramo de monto. Es el SLA que surge de la "
                           "práctica, no del manual. Permite verificar si el orden de atención coincide "
                           "con el que la consultora se propuso.", f, ancho='medio', ratio=0.52))

    # 10 · Intensidad de uso por segmento patrimonial
    if not dt.empty:
        inten = dt.groupby('tier').agg(Chats=(COL_ID, 'nunique'),
                                       Clientes=('contactNumber', 'nunique')).reset_index()
        inten = inten[inten['Clientes'] > 0]
        if not inten.empty:
            inten['Ratio'] = inten['Chats'] / inten['Clientes']
            inten['Texto'] = inten.apply(
                lambda r: f"{r['Ratio']:.2f}  ·  {int(r['Clientes'])} clientes", axis=1)
            promedio = inten['Chats'].sum() / inten['Clientes'].sum()
            f = px.bar(inten, x='Ratio', y='tier', orientation='h', text='Texto', color='tier',
                       color_discrete_map=TIER_COLORS, category_orders={'tier': TIERS},
                       title="Conversaciones por Cliente Único, según Patrimonio")
            f.update_traces(textposition='outside', cliponaxis=False, textfont=dict(size=15))
            f.add_vline(x=promedio, line_width=2, line_dash='dot', line_color='#C9A227',
                        annotation_text=f"Promedio {promedio:.2f}", annotation_position='top right',
                        annotation_font=dict(color='#8A6D00', size=13))
            _tema_pdf(f, 400, izq=175)
            f.update_layout(xaxis_title="Chats por cliente único", yaxis_title="",
                            margin=dict(t=64, b=70, l=175, r=200))
            f.update_yaxes(tickfont=dict(size=15))
            items.append(_item("Cuánta atención consume cada segmento",
                               "Conversaciones divididas por clientes únicos dentro de cada tramo de "
                               "monto. Es intensidad de uso, no tamaño: un segmento chico puede "
                               "demandar mucho más por cliente que uno grande. Junto al valor va la "
                               "cantidad de clientes del tramo, para no sacar conclusiones de bases "
                               "de pocos casos. La línea dorada es el promedio de la cartera etiquetada.",
                               f, ratio=0.26))

    # 11 · Top clientes
    top = d.groupby('contactName').agg(
        Chats=(COL_ID, 'nunique'),
        Asesor=('user', lambda x: x.mode()[0] if not x.mode().empty else '')).reset_index()
    top = top.sort_values('Chats', ascending=False).head(12).sort_values('Chats')
    if not top.empty:
        top['Nombre'] = _acortar(top['contactName'], 34)
        # Con `color=` plotly crea una traza por asesor y el eje categórico respeta el
        # orden dentro de cada traza, no el valor global: el ranking salía desordenado.
        # Hay que fijar el orden del eje a mano.
        orden_nombres = top.sort_values('Chats')['Nombre'].tolist()
        f = px.bar(top, x='Chats', y='Nombre', orientation='h', text='Chats', color='Asesor',
                   color_discrete_map=USER_COLORS,
                   category_orders={'Nombre': orden_nombres},
                   title="Clientes con Mayor Volumen de Consultas")
        f.update_traces(textposition='outside', cliponaxis=False, textfont=dict(size=15))
        _tema_pdf(f, 620, leyenda=True, izq=300, inf=120)
        f.update_layout(xaxis_title="Conversaciones", yaxis_title="", bargap=0.35,
                        legend_title="Asesor habitual")
        items.append(_item("Clientes con mayor volumen de consultas",
                           "Los doce contactos con más conversaciones en el período, con el color del "
                           "asesor que los atiende habitualmente. Sirve para dimensionar cuánto tiempo "
                           "concentran unas pocas cuentas y evaluar si conviene otro canal para ellas.",
                           f, ratio=0.36, solo=True))

    return items

def figuras_comercial(d, linea, df_historia):
    """Bloque comercial, calculado sobre `d` (ya filtrado a la línea comercial)."""
    items = []
    leads = analizar_captacion(d, df_historia, linea)
    if leads.empty:
        return items

    total = len(leads)
    es_cli = ((leads['Desenlace'] == DES_CLIENTE) | (leads['Estado'] == 'Ya era cliente'))
    n_cli = int(es_cli.sum())
    nv = leads[~es_cli]
    n_leads = len(nv)
    n_mem = int((nv['Desenlace'] == DES_MEMBRESIA).sum())
    n_con = int((nv['Desenlace'] == DES_CONSULTORIA).sum())
    n_der = int((nv['Desenlace'] == DES_DERIVADO).sum())
    n_nc = int((nv['Desenlace'] == DES_NO_CALIFICA).sum())
    n_ep = int((nv['Desenlace'] == DES_EN_PROCESO).sum())
    n_sd = int((nv['Desenlace'] == DES_SIN_DEFINIR).sum())
    ganados = n_mem + n_con + n_der
    conv = ganados / n_leads * 100 if n_leads else np.nan

    items.append({'tipo': 'kpis', 'titulo': f"Resultado comercial · {linea}",
                  'desc': "La unidad es el contacto único, no la conversación: en captación la persona "
                          "escribe una vez y no vuelve. La tasa de conversión se calcula sobre leads "
                          "reales, descontando a quienes ya eran clientes.",
                  'obj': [("Escribieron", f"{total:,}"), ("Ya eran clientes", f"{n_cli:,}"),
                          ("Leads reales", f"{n_leads:,}"), ("Leads ganados", f"{ganados:,}"),
                          ("Tasa de conversión", f"{conv:.1f}%" if pd.notna(conv) else "s/d"),
                          ("Membresías", f"{n_mem:,}"), ("Consultorías", f"{n_con:,}"),
                          ("Derivados", f"{n_der:,}"), ("No aplica", f"{n_nc:,}"),
                          ("En proceso", f"{n_ep:,}"), ("Sin definir", f"{n_sd:,}"),
                          ("FRT p90", f"{nv['FRT_min'].quantile(0.9):.0f} min" if nv['FRT_min'].notna().any() else "s/d")]})

    # Embudo
    ys = ['3 · Leads ganados', '2 · Leads reales', '1 · Escribieron al comercial']
    anchos = [ganados, n_leads, total]
    amax = max(total, 1)
    pc = lambda v, b: f"{v/b*100:.0f}%" if b else "s/d"
    f = go.Figure()
    f.add_bar(y=ys, x=[(amax - a) / 2 for a in anchos], orientation='h',
              marker=dict(color='rgba(0,0,0,0)'), showlegend=False, hoverinfo='skip')
    f.add_bar(y=ys, x=[0, n_leads, total], orientation='h',
              marker=dict(color=['rgba(0,0,0,0)', COLOR_ETAPA_2, COLOR_ETAPA_1],
                          line=dict(color='#FFFFFF', width=2)),
              text=['', f"{n_leads} leads reales · {pc(n_leads, total)}", f"{total} contactos únicos"],
              textposition='inside', insidetextanchor='middle',
              textfont=dict(color='#FFFFFF', size=16), showlegend=False)
    acum_g, fuera_g = 0.0, []
    for et, val in [(DES_MEMBRESIA, n_mem), (DES_CONSULTORIA, n_con), (DES_DERIVADO, n_der)]:
        if val and val / amax < 0.06:
            fuera_g.append((et, val, (amax - ganados) / 2 + acum_g + val / 2))
        acum_g += val

    anotados = {et for et, _, _ in fuera_g}
    for et, val in [(DES_MEMBRESIA, n_mem), (DES_CONSULTORIA, n_con), (DES_DERIVADO, n_der)]:
        corto = et.split(' - ')[0].split(' a ')[0]
        f.add_bar(y=ys, x=[val, 0, 0], orientation='h', name=et,
                  marker=dict(color=DESENLACE_COLORS[et], line=dict(color='#FFFFFF', width=2)),
                  text=[f"{corto}<br>{val} · {pc(val, n_leads)}" if (val and et not in anotados) else '', '', ''],
                  textposition='inside', insidetextanchor='middle',
                  textfont=dict(color='#FFFFFF', size=14))
    for k, (et, val, xpos) in enumerate(fuera_g):
        f.add_annotation(x=xpos, y='3 · Leads ganados', xref='x', yref='y',
                         text=f"<b>{et.split(' - ')[0].split(' a ')[0]}</b> {val} · {pc(val, n_leads)}",
                         showarrow=True, arrowhead=2, arrowwidth=1.4,
                         arrowcolor=DESENLACE_COLORS[et], ax=0, ay=46 + k * 28,
                         font=dict(size=12, color='#1A252C'), bgcolor='rgba(255,255,255,0.93)',
                         bordercolor=DESENLACE_COLORS[et], borderwidth=1, borderpad=3)

    f.update_layout(barmode='stack', bargap=0.3,
                    title=dict(text=f"Embudo Comercial · {linea}",
                               font=dict(color='#0F5132', size=19), x=0.01))
    _tema_pdf(f, 440, leyenda=True, izq=230, inf=160)
    f.update_layout(xaxis=dict(visible=False, range=[0, amax * 1.02]),
                    yaxis=dict(showgrid=False, tickfont=dict(color='#0F5132', size=15),
                               categoryorder='array', categoryarray=ys))
    # Las tres filas del embudo quedan a pocos puntos una de otra, así que cada
    # anotación se ancla hacia el lado libre: la de arriba crece hacia arriba y la
    # de abajo hacia abajo. Centradas se pisaban entre sí.
    if n_cli:
        f.add_annotation(xref='paper', x=1.015, y='2 · Leads reales', xanchor='left',
                         yanchor='bottom', yshift=2, text=f"<b>−{n_cli}</b> ya eran clientes",
                         showarrow=False, align='left', font=dict(color='#8A6D00', size=13))
    # El total de los tres grupos sobre los leads reales: es el número que dice si
    # el embudo funciona, y los segmentos solos obligan a sumarlo de memoria. Va
    # en el MISMO bloque que lo que se cae, porque son dos anotaciones sobre la
    # misma fila y por separado se pisaban.
    if n_leads:
        pend_txt = (f"<br><span style='font-size:11.5px;color:#7A867F'>−"
                    f"{n_leads - ganados} sin cerrar todavía</span>"
                    if n_leads - ganados else "")
        f.add_annotation(xref='paper', x=1.015, y='3 · Leads ganados', xanchor='left',
                         yanchor='top', yshift=-2, showarrow=False, align='left',
                         text=f"<b>{ganados} ganados · {ganados/n_leads*100:.1f}%</b><br>"
                              f"<span style='font-size:11.5px;color:#5B6E67'>de los "
                              f"{n_leads} leads reales</span>{pend_txt}",
                         font=dict(color='#0F5132', size=14))
    f.update_layout(margin=dict(t=64, b=160, l=230, r=170))
    items.append(_item("Del primer mensaje a la venta",
                       "Tres escalones: todo lo que entró, lo que era lead de verdad y lo que se ganó. "
                       "El último se abre en las tres formas de ganarlo — membresía, consultoría o "
                       "derivación a un asesor. A la derecha, lo que se cae en cada paso y, sobre el "
                       "último escalón, la conversión total sobre los leads reales.", f, ratio=0.235))

    # Conciliación
    cats = [(DES_MEMBRESIA, n_mem), (DES_CONSULTORIA, n_con), (DES_DERIVADO, n_der),
            (DES_NO_CALIFICA, n_nc), (DES_EN_PROCESO, n_ep), (DES_SIN_DEFINIR, n_sd)]
    f = go.Figure()
    finos = {et for et, val in cats if val and n_leads and val / n_leads < 0.05}
    for et, val in cats:
        if not val:
            continue
        p = val / n_leads * 100 if n_leads else 0
        f.add_bar(y=['Leads reales'], x=[val], orientation='h', name=et,
                  marker=dict(color=DESENLACE_COLORS[et], line=dict(color='#FFFFFF', width=2)),
                  text=[f"{val}<br>{p:.0f}%" if et not in finos else ''], textposition='inside', insidetextanchor='middle',
                  textfont=dict(color='#FFFFFF' if et != DES_SIN_DEFINIR else '#14382A', size=14))
    acum_c = 0.0
    for et, val in cats:
        if val and n_leads and val / n_leads < 0.05:
            f.add_annotation(x=acum_c + val / 2, y='Leads reales', xref='x', yref='y',
                             text=f"<b>{et}</b> {val} · {val/n_leads*100:.0f}%",
                             showarrow=True, arrowhead=2, arrowwidth=1.4,
                             arrowcolor=DESENLACE_COLORS[et], ax=0, ay=-40,
                             font=dict(size=11, color='#1A252C'), bgcolor='rgba(255,255,255,0.93)',
                             bordercolor=DESENLACE_COLORS[et], borderwidth=1, borderpad=3)
        acum_c += val

    f.update_layout(barmode='stack', bargap=0.65,
                    title=dict(text=f"Desglose Completo de los {n_leads} Leads Reales",
                               font=dict(color='#0F5132', size=19), x=0.01))
    _tema_pdf(f, 340, leyenda=True, izq=40, inf=110)
    f.update_layout(xaxis=dict(visible=False), yaxis=dict(showticklabels=False, showgrid=False),
                    margin=dict(t=92, b=135, l=40, r=40))
    items.append(_item("En qué terminó cada lead",
                       "El hueco entre leads y ganados no es una sola cosa. «No aplica» es un descarte "
                       "decidido, «En proceso» una charla abierta y «Sin definir» un desenlace que nadie "
                       "registró. Solo el tercero es un problema de gestión. Cuando llegue a cero, la "
                       "conversión del embudo deja de ser un piso y pasa a ser el número real.",
                       f, ratio=0.235))

    # Semáforo de leads
    tr = nv['Tramo'].value_counts().reindex(ORDEN_TRAMOS).fillna(0).reset_index()
    tr.columns = ['Tramo', 'Leads']
    f = px.bar(tr[::-1], x='Leads', y='Tramo', orientation='h', color='Tramo',
               text=[f"{int(v)} ({v/n_leads*100:.0f}%)" if n_leads else "" for v in tr['Leads'][::-1]],
               color_discrete_map=TRAMO_COLORS, category_orders={'Tramo': ORDEN_TRAMOS[::-1]},
               title="Tiempo hasta Contestarle a un Lead")
    f.update_traces(textposition='outside', cliponaxis=False, textfont=dict(size=14))
    _tema_pdf(f, 380, izq=170)
    f.update_layout(xaxis_title="Leads", yaxis_title="")
    items.append(_item("Tiempo de respuesta a prospectos",
                       "En captación la velocidad pesa más que en cartera: el prospecto todavía no "
                       "tiene relación con nosotros y está comparando. Cada tramo que se corre hacia "
                       "abajo es conversión que se pierde sin dejar rastro.", f, ratio=0.235))

    # Flujo diario
    pd_ = nv.groupby(['fecha', 'Desenlace']).size().reset_index(name='Leads')
    if not pd_.empty:
        f = px.bar(pd_, x='fecha', y='Leads', color='Desenlace', color_discrete_map=DESENLACE_COLORS,
                   category_orders={'Desenlace': DESENLACES}, title="Leads que Entran, Día por Día")
        _tema_pdf(f, 400, leyenda=True, inf=110)
        f.update_layout(barmode='stack', xaxis_title="", yaxis_title="Leads",
                        legend=dict(font=dict(size=15)))
        f.update_xaxes(tickfont=dict(size=15)); f.update_yaxes(tickfont=dict(size=15))
        items.append(_item("Entrada de leads día por día",
                           "Leads nuevos por día, coloreados por cómo terminaron. Sirve para ver si la "
                           "captación es pareja o depende de picos puntuales, y si los días de más "
                           "volumen son también los de peor cierre.", f, ancho='medio', ratio=0.52))

    # Hora de entrada vs demora
    ph = nv.groupby('hora_ingreso').agg(Leads=('contactNumber', 'count'),
                                        FRT=('FRT_min', 'median')).reset_index()
    if not ph.empty:
        f = go.Figure()
        f.add_bar(x=ph['hora_ingreso'], y=ph['Leads'], name='Leads que entran', marker_color='#8FBF74')
        f.add_scatter(x=ph['hora_ingreso'], y=ph['FRT'], name='Demora mediana (min)', yaxis='y2',
                      mode='lines+markers', line=dict(color='#C9A227', width=3), marker=dict(size=8))
        f.update_layout(title=dict(text="Entrada de Leads y Demora, por Hora del Día",
                                   font=dict(color='#0F5132', size=19), x=0.01))
        _tema_pdf(f, 400, leyenda=True, inf=110, izq=70)
        f.update_layout(legend=dict(font=dict(size=15)))
        f.update_layout(xaxis=dict(title="", dtick=1, tickfont=dict(size=14)),
                        yaxis=dict(title="Leads"),
                        yaxis2=dict(title="Minutos", overlaying='y', side='right', showgrid=False,
                                    title_font=dict(color='#8A6D00'), tickfont=dict(color='#8A6D00')))
        items.append(_item("Entrada y demora según hora del día",
                           "Barras: cuántos leads entran en cada hora. Línea dorada: cuánto tardan en "
                           "recibir respuesta. Donde la barra es alta y la línea también, hay demanda "
                           "llegando a una hora en la que nadie está mirando.", f, ancho='medio', ratio=0.52))

    # Tabla por asesor
    pa = nv.groupby('Asesor').agg(
        Leads=('contactNumber', 'nunique'),
        FRT_Mediano=('FRT_min', 'median'),
        FRT_p90=('FRT_min', lambda s: s.quantile(0.9)),
        Membresias=('Desenlace', lambda s: int((s == DES_MEMBRESIA).sum())),
        Consultorias=('Desenlace', lambda s: int((s == DES_CONSULTORIA).sum())),
        Derivados=('Desenlace', lambda s: int((s == DES_DERIVADO).sum())),
        No_Califica=('Desenlace', lambda s: int((s == DES_NO_CALIFICA).sum())),
        En_Proceso=('Desenlace', lambda s: int((s == DES_EN_PROCESO).sum())),
        Sin_Definir=('Desenlace', lambda s: int((s == DES_SIN_DEFINIR).sum())),
    ).reset_index()
    pa['Ganados'] = pa['Membresias'] + pa['Consultorias'] + pa['Derivados']
    pa['% Conv.'] = np.where(pa['Leads'] > 0, pa['Ganados'] / pa['Leads'] * 100, np.nan)
    pa = pa.sort_values('Leads', ascending=False)
    items.append({'tipo': 'tabla', 'titulo': "Detalle por asesor en la línea comercial",
                  'desc': "Leads tomados por cada asesor, tiempos de respuesta y desenlace. Una "
                          "columna «Sin definir» alta no indica menos ventas, sino registro incompleto: "
                          "mientras esa columna tenga peso, la conversión de esa fila es un piso y no "
                          "un resultado comparable.",
                  'obj': pa[['Asesor', 'Leads', 'FRT_Mediano', 'FRT_p90', 'Membresias', 'Consultorias',
                             'Derivados', 'Ganados', '% Conv.', 'No_Califica', 'En_Proceso',
                             'Sin_Definir']].rename(columns={
                      'FRT_Mediano': 'FRT med.', 'FRT_p90': 'FRT p90', 'Membresias': 'Memb.',
                      'Consultorias': 'Consult.', 'No_Califica': 'No aplica',
                      'En_Proceso': 'En proceso', 'Sin_Definir': 'Sin definir'})})

    items += items_curva_aprendizaje(df_historia)
    return items


def items_curva_aprendizaje(df_historia):
    """La curva de aprendizaje, lista para el PDF.

    Va en el reporte comercial porque es el dato que le pone precio a una venta:
    cada alta que firma el comercial consume capacidad de la mesa durante sus
    primeras semanas, y esto dice cuánta y por cuánto tiempo. El cálculo, en
    cambio, sale de la línea de asesores, que es donde el cliente nuevo
    efectivamente consulta: el comercial no vuelve a verlo después del cierre.
    """
    items = []
    if df_historia.empty:
        return items
    linea_pri = detectar_linea_principal(df_historia)
    base = df_historia[df_historia['conexion'] == linea_pri]
    if base.empty:
        return items

    ritmo = ritmo_cliente_maduro(base)
    if ritmo is None or not ritmo:
        return items
    altas, _ = cohorte_clientes_nuevos(base, 0)
    if len(altas) < 8:
        return items

    curva = curva_relativa_semanal(base, ritmo, min_altas=10)
    f = fig_curva_aprendizaje(curva, para_pdf=True)
    if f is None:
        return items

    mad = semana_de_madurez(curva)
    sin_vuelta, _n_v = clientes_sin_retorno(base, 21)
    pico = curva['ratio'].iloc[0]
    exceso = (curva[curva['semana'] < mad]['ratio'].sub(1).clip(lower=0).sum() * ritmo * 7
              if mad is not None else None)

    # Tipografía de impresión: en pantalla se lee acercándose, en papel no.
    f.update_layout(height=520, font=dict(size=14),
                    margin=dict(t=132, b=112, l=82, r=40))
    # El standoff abre lugar para la fila de «n=»: sin esto el título del eje le
    # cae justo encima y en el PDF no hay cómo correrlo con el mouse.
    f.update_xaxes(title_font=dict(color='#3F4F49', size=14), title_standoff=42,
                   tickfont=dict(color='#4A5D57', size=13))
    f.update_yaxes(title_font=dict(color='#3F4F49', size=14),
                   tickfont=dict(color='#4A5D57', size=13))

    items.append({'tipo': 'kpis', 'titulo': "Cuánto cuesta atender un cliente nuevo",
                  'desc': "Medido sobre la línea de asesores, que es donde el cliente nuevo "
                          "consulta después del cierre. Cada número está en veces el ritmo "
                          "de un cliente ya instalado, así que no depende del volumen del "
                          "mes y se puede comparar entre períodos.",
                  'obj': [("Altas seguidas", f"{int(curva['n'].iloc[0]):,}"),
                          ("Pico de la primera semana", f"{pico:.2f}x"),
                          ("Se vuelve indistinguible",
                           f"semana {mad}" if mad is not None else "fuera de rango"),
                          ("Consultas extra por alta",
                           f"{exceso:.1f}" if exceso is not None else "s/d"),
                          ("Ritmo del cliente maduro", f"{ritmo*7:.2f} /sem"),
                          ("No vuelven a consultar",
                           f"{sin_vuelta*100:.0f}%" if sin_vuelta is not None else "s/d")]})

    cierre = (f"Todo el exceso se concentra en las primeras {mad} semana(s): a partir de ahí "
              f"el margen de confianza ya contiene el nivel maduro y la diferencia deja de "
              f"ser distinguible. Cada alta genera alrededor de {exceso:.1f} consultas de "
              f"más que un cliente instalado durante su arranque."
              if mad is not None else
              "Dentro del rango observable la cohorte todavía no baja al nivel de un cliente "
              "maduro: el arranque dura más que las semanas que alcanzan los datos.")
    items.append(_item(
        "Curva de aprendizaje de los clientes nuevos",
        f"Cuántas consultas genera un cliente recién dado de alta en cada una de sus "
        f"primeras semanas, en veces el ritmo de un cliente ya instalado. El pico es de "
        f"{pico:.2f}x. {cierre} El «n» debajo de cada punto es la cantidad de altas que "
        f"sostienen esa semana: donde cae, la banda se ensancha sola y el promedio pasa a "
        f"ser orientativo. Un alta solo entra si su semana cae entera dentro de un tramo "
        f"de datos sin huecos, de modo que un mes faltante en Drive no aplana la curva.",
        f, ratio=0.40))
    return items


def _fig_a_png(fig, ancho_px, alto_px):
    """kaleido 0.2.1 trae su propio chromium: no depende de que haya navegador."""
    return fig.to_image(format='png', width=int(ancho_px), height=int(alto_px), scale=2)

def construir_pdf(bloques, titulo, subtitulo, meta):
    """A4 apaisado. El layout se calcula a mano: cada gráfico declara si ocupa toda
    la página o media, y los de media se emparejan de a dos. Así no quedan hojas
    con un solo gráfico y medio metro de blanco debajo."""
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    Table, TableStyle, PageBreak, KeepTogether, CondPageBreak)

    buf = io.BytesIO()
    W, H = landscape(A4)
    MG = 13 * mm
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=MG, rightMargin=MG,
                            topMargin=17 * mm, bottomMargin=13 * mm,
                            title=titulo, author="BDI Consultora")
    # El marco de texto de reportlab agrega 6 pt de padding por lado por dentro de
    # los márgenes. Sin descontarlos, cada imagen a ancho completo salía 12 pt más
    # ancha que el marco que la tiene que recibir.
    util = W - 2 * MG - 12
    medio = (util - 8 * mm) / 2
    # Alto realmente disponible dentro del marco, con el mismo descuento de padding.
    ALTO_MARCO = H - 17 * mm - 13 * mm - 12
    ALTO_TITULO, ALTO_DESC, ALTO_BANDA = 17, 40, 36

    S = getSampleStyleSheet()
    H1 = ParagraphStyle('H1', parent=S['Title'], fontName='Helvetica-Bold', fontSize=23,
                        textColor=colors.HexColor('#0F5132'), alignment=TA_LEFT,
                        spaceAfter=3, leading=27)
    SUB = ParagraphStyle('SUB', parent=S['Normal'], fontSize=9.5, leading=13,
                         textColor=colors.HexColor('#5B6E67'), spaceAfter=14)
    H2 = ParagraphStyle('H2', parent=S['Heading2'], fontName='Helvetica-Bold', fontSize=15,
                        textColor=colors.white, spaceBefore=0, spaceAfter=0, leading=19)
    TIT = ParagraphStyle('TIT', parent=S['Heading3'], fontName='Helvetica-Bold', fontSize=12,
                         textColor=colors.HexColor('#0F5132'), spaceBefore=0, spaceAfter=2, leading=15)
    DESC = ParagraphStyle('DESC', parent=S['Normal'], fontSize=8.3, leading=11.2,
                          textColor=colors.HexColor('#5B6E67'), spaceAfter=5, alignment=TA_JUSTIFY)

    def banda(texto):
        t = Table([[Paragraph(texto, H2)]], colWidths=[util], rowHeights=[9 * mm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#0F5132')),
            ('LEFTPADDING', (0, 0), (-1, -1), 8), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
        return t

    def encabezado(c, d_):
        c.saveState()
        c.setFillColor(colors.HexColor('#0F5132'))
        c.rect(0, H - 9 * mm, W, 9 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont('Helvetica-Bold', 8.5)
        c.drawString(MG, H - 6.2 * mm, "BDI CONSULTORA · Dashboard de Mensajería")
        c.drawRightString(W - MG, H - 6.2 * mm, titulo)
        c.setStrokeColor(colors.HexColor('#DDE5E1')); c.setLineWidth(0.5)
        c.line(MG, 10 * mm, W - MG, 10 * mm)
        c.setFillColor(colors.HexColor('#8A9A93')); c.setFont('Helvetica', 7)
        c.drawString(MG, 6.5 * mm, meta)
        c.drawRightString(W - MG, 6.5 * mm, f"Página {d_.page}")
        c.restoreState()

    def medidas(item, ancho_pt):
        """Medida final de la imagen en la hoja, respetando la proporción.

        Un gráfico muy alto (las tortas por asesor crecen de fila en fila al sumar
        gente) no puede exceder el marco: reportlab aborta el documento entero con
        LayoutError. Si el alto no entra, manda el alto y el ancho lo acompaña.
        """
        ratio = max(float(item['ratio']), 0.05)
        alto_pt = ancho_pt * ratio
        tope = ALTO_MARCO - ALTO_TITULO - ALTO_DESC - 14   # lugar del título y el texto
        if alto_pt > tope:
            alto_pt = tope
            ancho_pt = alto_pt / ratio
        return ancho_pt, alto_pt

    def img(item, ancho_pt):
        # El lienzo se calcula PROPORCIONAL al ancho final en la hoja. Antes todo se
        # renderizaba a 1450 px: un gráfico de media página se achicaba a la mitad y
        # su tipografía terminaba imprimiéndose a 3,8 pt, ilegible.
        ancho_pt, alto_pt = medidas(item, ancho_pt)
        lienzo = ancho_pt * 1.9
        png = _fig_a_png(item['obj'], lienzo, lienzo * item['ratio'])
        im = Image(io.BytesIO(png), width=ancho_pt, height=alto_pt)
        im.hAlign = 'CENTER'      # si se achicó por alto, queda centrado y no corrido
        return im

    def partes(item, ancho_pt):
        """Título + explicación + gráfico. Como lista plana, porque un KeepTogether
        adentro de una celda de tabla reporta altura infinita y rompe el layout."""
        return [Paragraph(item['titulo'], TIT), Paragraph(item['desc'], DESC),
                img(item, ancho_pt)]

    def celda(item, ancho_pt):
        """Para gráficos a ancho completo: se mantiene unido título, texto y figura."""
        return KeepTogether(partes(item, ancho_pt) + [Spacer(1, 7)])

    def tabla_kpi(pares, ancho_pt, cols=None):
        # Con muchos indicadores conviene 6 columnas: entran en dos filas y dejan
        # lugar para que el primer gráfico comparta la página.
        cols = cols or (6 if len(pares) > 8 else 4)
        datos, fila = [], []
        for par in pares:
            # Dos formas: (etiqueta, valor) o (etiqueta, valor, (variación, color)).
            # La tercera se usa en el reporte mensual, donde cada número lleva
            # debajo cuánto cambió respecto del mes anterior.
            et, val = par[0], par[1]
            var = par[2] if len(par) > 2 else None
            txt = (f"<font size=6.2 color='#5B6E67'>{et.upper()}</font><br/>"
                   f"<font size=13 color='#0F5132'><b>{val}</b></font>")
            if var:
                txt += f"<br/><font size=6.8 color='{var[1]}'>{var[0]}</font>"
            fila.append(Paragraph(txt, DESC))
            if len(fila) == cols:
                datos.append(fila); fila = []
        if fila:
            fila += [''] * (cols - len(fila)); datos.append(fila)
        t = Table(datos, colWidths=[ancho_pt / cols] * cols)
        t.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DDE5E1')),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FBFDFC')),
            ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 9), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
        return t

    def tabla_datos(dfv, ancho_pt):
        dfv = dfv.copy()
        for c in dfv.columns:
            if pd.api.types.is_float_dtype(dfv[c]):
                dfv[c] = dfv[c].map(lambda v: '—' if pd.isna(v) else f"{v:,.1f}")
        cab = ParagraphStyle('cab', parent=S['Normal'], fontSize=7.4, leading=9,
                             textColor=colors.white, fontName='Helvetica-Bold', alignment=1)
        datos = [[Paragraph(str(c), cab) for c in dfv.columns]] + dfv.astype(str).values.tolist()
        n = len(dfv.columns)
        anchos = [ancho_pt * 0.16] + [(ancho_pt * 0.84) / (n - 1)] * (n - 1) if n > 1 else [ancho_pt]
        t = Table(datos, repeatRows=1, colWidths=anchos)
        estilo = [('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F5132')),
                  ('FONTSIZE', (0, 1), (-1, -1), 8),
                  ('ALIGN', (1, 0), (-1, -1), 'CENTER'), ('ALIGN', (0, 1), (0, -1), 'LEFT'),
                  ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                  ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#DDE5E1')),
                  ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]
        for i in range(1, len(datos)):
            if i % 2 == 0:
                estilo.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor('#F4F9F6')))
        t.setStyle(TableStyle(estilo))
        return t

    # ---- Paginado.
    # Antes del elemento se inserta un CondPageBreak con su alto estimado: reportlab
    # salta de hoja solo si realmente no entra. Llevar la cuenta a mano generaba
    # páginas en blanco cuando la estimación y el alto real no coincidían.
    FRAME = ALTO_MARCO

    hist = [Paragraph(titulo, H1), Paragraph(subtitulo, SUB)]

    def alto_de(item, ancho_pt):
        if item['tipo'] == 'kpis':
            cols_kpi = 6 if len(item['obj']) > 8 else 4
            # Con variación cada celda lleva un renglón más.
            alto_celda = 46 if any(len(p) > 2 for p in item['obj']) else 35
            return (ALTO_TITULO + ALTO_DESC
                    + int(np.ceil(len(item['obj']) / cols_kpi)) * alto_celda + 12)
        if item['tipo'] == 'tabla':
            return ALTO_TITULO + ALTO_DESC + (len(item['obj']) + 1) * 23 + 14
        # Usa la medida final (ya recortada si hacía falta): si estimara el alto sin
        # recortar, pediría un salto de hoja que no corresponde y dejaría una en blanco.
        return ALTO_TITULO + ALTO_DESC + medidas(item, ancho_pt)[1] + 12

    for bi, (nombre, items) in enumerate(bloques):
        if not items:
            continue
        if bi > 0:
            hist.append(PageBreak())
        hist += [banda(nombre), Spacer(1, 10)]

        i = 0
        while i < len(items):
            it = items[i]
            empareja = (it.get('ancho') == 'medio' and i + 1 < len(items)
                        and items[i + 1].get('ancho') == 'medio')
            ancho_pt = medio if empareja else util
            h = alto_de(it, ancho_pt)
            if empareja:
                h = max(h, alto_de(items[i + 1], medio))
            # Un elemento marcado `solo` pide casi toda la hoja, así queda destacado.
            hist.append(CondPageBreak(min(FRAME - 6, h + 30 if it.get('solo') else h)))

            if it['tipo'] == 'kpis':
                hist += [Paragraph(it['titulo'], TIT), Paragraph(it['desc'], DESC),
                         tabla_kpi(it['obj'], util), Spacer(1, 12)]
            elif it['tipo'] == 'tabla':
                hist += [Paragraph(it['titulo'], TIT), Paragraph(it['desc'], DESC),
                         tabla_datos(it['obj'], util), Spacer(1, 12)]
            elif empareja:
                par = Table([[partes(it, medio), partes(items[i + 1], medio)]],
                            colWidths=[medio, medio])
                par.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'),
                                         ('LEFTPADDING', (0, 0), (-1, -1), 0),
                                         ('RIGHTPADDING', (0, 0), (0, 0), 8 * mm),
                                         ('RIGHTPADDING', (1, 0), (1, 0), 0),
                                         ('TOPPADDING', (0, 0), (-1, -1), 0),
                                         ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
                hist += [par, Spacer(1, 10)]
            else:
                hist += partes(it, util) + [Spacer(1, 10)]

            i += 2 if empareja else 1

    while hist and isinstance(hist[-1], PageBreak):
        hist.pop()
    doc.build(hist, onFirstPage=encabezado, onLaterPages=encabezado)
    buf.seek(0)
    return buf.getvalue()

# ---------------------------------------------------------
# PANEL DE CONTROL LATERAL
# ---------------------------------------------------------
st.sidebar.markdown("### ⚙️ Panel de Control")

def marcar_sincronizacion():
    st.session_state["_forzar_sync"] = True
    st.cache_data.clear()

st.sidebar.button("🔄 Sincronizar datos de Google Drive",
                  on_click=marcar_sincronizacion, **ANCHO)

# Forzar NO borra la carpeta local: solo ignora el manifiesto y revalida contra Drive.
# Borrar primero y descargar después dejaba la app sin datos si la descarga fallaba.
forzar = st.session_state.pop("_forzar_sync", False)

archivos_drive, log_listado, listado_en_vivo = listar_archivos_drive()
log_descarga, manifest = sincronizar_archivos(archivos_drive, forzar=forzar,
                                              listado_en_vivo=listado_en_vivo)
df_drive_raw, log_lectura = leer_planillas(firma_local())
eventos_df, log_eventos = leer_eventos(firma_local())

uploaded_files = st.sidebar.file_uploader("📂 O cargar planilla .xlsx manualmente:",
                                          type=["xlsx"], accept_multiple_files=True)

frames = [df_drive_raw] if not df_drive_raw.empty else []
log_upload = []
if uploaded_files:
    for up in uploaded_files:
        try:
            d = pd.read_excel(up)
            d['archivo_origen'] = f"[manual] {up.name}"
            d['mes_archivo'] = extract_month_from_filename(up.name)
            frames.append(d)
            log_upload.append(("ok", f"«{up.name}» (manual): {len(d):,} filas."))
        except Exception as e:
            log_upload.append(("error", f"«{up.name}» → {type(e).__name__}: {e}"))

dedup_on = st.sidebar.checkbox(
    "Eliminar filas duplicadas", value=True,
    help="Descarta filas idénticas cuando dos planillas comparten días. Si sospechás que se están "
         "borrando chats legítimos, destildalo y compará el Total Chats."
)

if frames:
    df_raw, log_proceso = procesar(pd.concat(frames, ignore_index=True), dedup=dedup_on)
else:
    df_raw, log_proceso = pd.DataFrame(), []

# ---------------------------------------------------------
# DIAGNÓSTICO (clave para saber si el mes nuevo entró o no)
# ---------------------------------------------------------
todos_los_logs = log_listado + log_descarga + log_lectura + log_upload + log_proceso
hay_errores = any(nivel == "error" for nivel, _ in todos_los_logs)

if df_raw.empty:
    st.error("**No hay datos para procesar.** Abajo está el detalle de qué falló.")
    st.markdown("#### 🩺 Qué pasó")
    for nivel, msg in todos_los_logs:
        if nivel == "error":
            st.error(msg, icon="🚫")
        elif nivel == "warn":
            st.warning(msg, icon="⚠️")
    st.markdown("""
#### Cómo recuperarlo

1. **Ahora mismo:** cargá los `.xlsx` con **📂 "O cargar planilla .xlsx manualmente"**
   en la barra lateral. Eso no depende de Drive y el tablero funciona igual.
2. **Si los errores dicen que la descarga falló:** la app necesita credenciales para bajar
   archivos privados. Revisá que `gcp_service_account` esté en los *Secrets* y que la carpeta
   de Drive esté compartida con ese mail.
3. **Si dice que no hay credenciales:** sin Service Account cada planilla tiene que estar
   compartida como *«Cualquiera con el enlace»* para que la descarga anónima funcione.
""")
    st.stop()

resumen_archivos = df_raw.groupby('archivo_origen').agg(
    Conversaciones=(COL_ID, 'nunique'),
    Contactos=('contactNumber', 'nunique'),
    Desde=('createdAt_dt', 'min'),
    Hasta=('createdAt_dt', 'max'),
    Periodos=('periodo', lambda s: ', '.join(sorted(s.dropna().unique()))),
    Conexiones=('conexion', lambda s: ', '.join(sorted(s.dropna().unique())))
).reset_index()
resumen_archivos['Desde'] = resumen_archivos['Desde'].dt.strftime('%d/%m/%Y')
resumen_archivos['Hasta'] = resumen_archivos['Hasta'].dt.strftime('%d/%m/%Y')
resumen_archivos.columns = ['Planilla', 'Conversaciones', 'Contactos', 'Desde', 'Hasta', 'Períodos', 'Conexiones']

# Aviso si el nombre del archivo declara un mes distinto al de su contenido.
for _, fila in resumen_archivos.iterrows():
    mes_nombre_archivo = extract_month_from_filename(fila['Planilla'])
    meses_reales = {p.split('· ')[-1] for p in fila['Períodos'].split(', ') if '· ' in p}
    if mes_nombre_archivo != 'Mes No Especificado' and meses_reales:
        declarado = mes_nombre_archivo.split(' - ')[-1]
        if declarado not in meses_reales:
            todos_los_logs.append(("warn",
                f"«{fila['Planilla']}» sugiere {declarado} por su nombre pero contiene {', '.join(sorted(meses_reales))}. "
                "Se usan siempre las fechas reales de `createdAt`, no el nombre del archivo."))

with st.sidebar.expander("🩺 Diagnóstico de carga", expanded=hay_errores):
    for nivel, msg in todos_los_logs:
        if nivel == "ok":
            st.success(msg, icon="✅")
        elif nivel == "warn":
            st.warning(msg, icon="⚠️")
        else:
            st.error(msg, icon="🚫")

st.sidebar.success(f"📁 **{len(resumen_archivos)} planillas activas**")
with st.sidebar.expander("📄 Cobertura por planilla"):
    st.dataframe(resumen_archivos, hide_index=True, **ANCHO)

# Asesores que aparezcan más adelante y no estén en la paleta fija reciben color propio,
# para que un alta nueva no quede con el color por defecto de Plotly.
for _i, _u in enumerate(sorted(df_raw['user'].dropna().unique())):
    if _u not in USER_COLORS:
        USER_COLORS[_u] = PALETA_ASESORES[_i % len(PALETA_ASESORES)]

# ---------------------------------------------------------
# FILTROS DINÁMICOS
# ---------------------------------------------------------
st.sidebar.markdown("### 🔎 Filtros de Búsqueda")

# Los períodos llevan año ("2026-01 · Enero"), así que ordenan solos y soportan varios años.
periodos_disponibles = sorted(p for p in df_raw['periodo'].dropna().unique() if p != 'Sin Período')
if 'Sin Período' in set(df_raw['periodo'].dropna()):
    periodos_disponibles.append('Sin Período')
periodos_sel = st.sidebar.multiselect("Período:", periodos_disponibles, default=periodos_disponibles)

# Conexiones ordenadas por volumen: el color se asigna solo, sin tocar el código
# cuando se sume una línea nueva.
conexiones_disponibles = list(
    df_raw.groupby('conexion')[COL_ID].nunique().sort_values(ascending=False).index
)
CONEXION_COLORS = {c: CONEXION_PALETA[i % len(CONEXION_PALETA)]
                   for i, c in enumerate(conexiones_disponibles)}

_vol_conexion = df_raw.groupby('conexion')[COL_ID].nunique()
conexiones_sel = st.sidebar.multiselect(
    "Conexión (línea de WhatsApp):", conexiones_disponibles, default=conexiones_disponibles,
    format_func=lambda c: f"{c} ({_vol_conexion.get(c, 0):,})",
    help="Cada línea es un número distinto. Los asesores atienden en las dos, "
         "así que el filtro sirve para aislar el rendimiento de cada una. "
         "Entre paréntesis, cuántas conversaciones tiene cada una: «Sin Conexión» "
         "con un puñado de chats son filas del export sin connectionId, no una línea real."
)

asesores_disponibles = sorted(df_raw['user'].dropna().unique())
asesores_sel = st.sidebar.multiselect("Asesor:", asesores_disponibles, default=asesores_disponibles)

brokers_disponibles = sorted({b for lista in df_raw['brokers'] for b in lista})
brokers_sel = st.sidebar.multiselect("Broker:", brokers_disponibles, default=brokers_disponibles,
                                     help="Un chat con varias etiquetas de broker aparece si coincide con alguna.")

df = df_raw.copy()
if periodos_sel: df = df[df['periodo'].isin(periodos_sel)]
if conexiones_sel: df = df[df['conexion'].isin(conexiones_sel)]
if asesores_sel: df = df[df['user'].isin(asesores_sel)]
if brokers_sel and len(brokers_sel) < len(brokers_disponibles):
    df = df[df['brokers'].apply(lambda lista: any(b in brokers_sel for b in lista))]

if df.empty:
    st.warning("Los filtros actuales no devuelven ninguna conversación. Ampliá la selección.")
    st.stop()

# ---------------------------------------------------------
# HEADER PRINCIPAL Y KPIs
# ---------------------------------------------------------
ultimo_dato = df_raw['createdAt_dt'].max()
ultimo_dato_txt = ultimo_dato.strftime('%d/%m/%Y %H:%M') if pd.notna(ultimo_dato) else "s/d"
periodos_txt = f"{len(periodos_sel)} período(s)" if periodos_sel else "todos los períodos"

st.markdown(f"""
<div class="bdi-header">
    <h1>📈 Dashboard de Gestión de Mensajería</h1>
    <p>BDI Consultora — Consolidado analítico de conversaciones, rendimiento operativo por asesor y distribución patrimonial.</p>
    <span class="bdi-badge">Último chat en la base: {ultimo_dato_txt}</span>
    <span class="bdi-badge">Analizando: {periodos_txt}</span>
    <span class="bdi-badge">Conexiones: {' + '.join(conexiones_sel) if conexiones_sel else 'todas'}</span>
    <span class="bdi-badge">Tablero generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}</span>
</div>
""", unsafe_allow_html=True)

total_conv = df[COL_ID].nunique()
contactos_unicos = df['contactNumber'].nunique()
ratio_chats_contacto = total_conv / contactos_unicos if contactos_unicos else np.nan

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
kpi1.metric("Total Chats", f"{total_conv:,}")
kpi2.metric("Contactos Únicos", f"{contactos_unicos:,}")
kpi3.metric("Nuevos Contactos", f"{int(df['isNewContact'].sum()):,}")
kpi4.metric("FRT Mediano", f"{df['FRT_min'].median():.1f} min" if df['FRT_min'].notna().any() else "s/d",
            help=f"Minutos de jornada laboral ({HORARIO_TXT} hs) hasta la primera respuesta. "
                 "Un chat que entra a las 20:00 empieza a contar a las 9:30 del día hábil siguiente.")
kpi5.metric("Cierre Inactividad", f"{int(df['resolvedByInactivity'].sum()):,}")

kpi6, kpi7, kpi8, kpi9, kpi10 = st.columns(5)
kpi6.metric("Chats por Contacto", f"{ratio_chats_contacto:.2f}" if pd.notna(ratio_chats_contacto) else "s/d",
            help="Conversaciones totales dividido contactos únicos.")
kpi7.metric("Resolución Mediana", f"{df['res_time_wh_min'].median():.0f} min" if df['res_time_wh_min'].notna().any() else "s/d",
            help=f"Minutos de jornada ({HORARIO_TXT} hs) hasta el cierre. Se usa mediana porque unos pocos chats de varios días distorsionan el promedio.")
kpi8.metric("Iniciados por Cliente", f"{df['startedByContact'].mean()*100:.0f}%" if len(df) else "s/d",
            help="Porcentaje de conversaciones que abrió el cliente y no el asesor.")
kpi9.metric("Resolución p90", f"{df['res_time_wh_min'].quantile(0.9):.0f} min" if df['res_time_wh_min'].notna().any() else "s/d",
            help="El 10% de conversaciones que más tardan en cerrarse demora al menos esto, en minutos de jornada.")

kpi10.metric("Conexiones Activas", f"{df['conexion'].nunique()}",
             help="Líneas de WhatsApp con al menos una conversación en la selección. El detalle está en la pestaña Conexiones.")

st.write("")

tab_pan, tab_ase, tab_car, tab_com, tab_pdf, tab_api = st.tabs([
    "📊  Panorama",
    "🧑‍💼  Asesores · Capacidad y Eficiencia",
    "💼  Cartera y Clientes",
    "🎯  Comercial · Embudo de Ventas",
    "📄  Reporte PDF",
    "🔌  API en vivo"
])

# ---------------------------------------------------------
# PANORAMA: volumen, horarios y comparativa de conexiones
# ---------------------------------------------------------
with tab_pan:

    section_header("VOLUMEN", "Evolución de Chats en el Tiempo")
    if df['conexion'].nunique() > 1:
        df_mes = df.groupby(['periodo', 'conexion'])[COL_ID].nunique().reset_index(name='Chats')
        fig_mes = px.bar(
            df_mes.sort_values('periodo'), x='periodo', y='Chats', text='Chats', color='conexion',
            color_discrete_map=CONEXION_COLORS, title="Evolución Mensual de Chats por Conexión",
            category_orders={'periodo': periodos_disponibles}
        )
    else:
        df_mes = df.groupby('periodo')[COL_ID].nunique().reset_index(name='Chats')
        df_mes = df_mes.sort_values('periodo')
        fig_mes = px.bar(
            df_mes, x='periodo', y='Chats', text='Chats',
            color_discrete_sequence=['#157347'], title="Evolución Mensual de Chats",
            category_orders={'periodo': periodos_disponibles}
        )
    fig_mes.update_traces(textposition='outside')
    fig_mes = apply_bdi_theme(fig_mes, legend_below=df['conexion'].nunique() > 1)
    fig_mes.update_layout(xaxis_title="Período", yaxis_title="Cantidad de Chats",
                          xaxis=dict(tickangle=-30), legend_title="Conexión", height=440,
                          margin=dict(t=70, b=95, l=70, r=50))
    grafico(fig_mes, 'Evolución mensual de chats', 'asesores')

    section_header("CARGA HORARIA", "Distribución de Consultas dentro de la Jornada")
    df_h30_base = df[(df['hora'] >= HORA_GRAF_INI) & (df['hora'] <= HORA_GRAF_FIN)]
    if df['conexion'].nunique() > 1:
        df_hora_30 = df_h30_base.groupby(['hora_30m', 'conexion'])[COL_ID].nunique().reset_index(name='Chats')
        fig_hora_30 = px.area(
            df_hora_30, x='hora_30m', y='Chats', color='conexion', markers=True,
            color_discrete_map=CONEXION_COLORS,
            title=f"Carga Horaria en Jornada Laboral ({HORARIO_TXT} hs · apilado por conexión)"
        )
        fig_hora_30.update_traces(marker=dict(size=5))
        fig_hora_30 = apply_bdi_theme(fig_hora_30, legend_below=True)
    else:
        df_hora_30 = df_h30_base.groupby('hora_30m')[COL_ID].nunique().reset_index(name='Chats')
        fig_hora_30 = px.area(
            df_hora_30, x='hora_30m', y='Chats', markers=True,
            color_discrete_sequence=['#157347'], title=f"Carga Horaria en Jornada Laboral ({HORARIO_TXT} hs · intervalos de 30 min)"
        )
        fig_hora_30.update_traces(marker=dict(size=8, color='#0F5132'),
                                  fillcolor='rgba(21,115,71,0.15)', line=dict(color='#0F5132'))
        fig_hora_30 = apply_bdi_theme(fig_hora_30)
    fig_hora_30.update_layout(xaxis_title="Franja horaria", yaxis_title="Cantidad de Chats", xaxis=dict(tickangle=-45))
    grafico(fig_hora_30, 'Carga horaria dentro de la jornada', 'asesores')


    divider()

    section_header("SATURACIÓN", "Picos de Actividad por Día y Hora")
    st.caption(f"Excluye fines de semana · Jornada laboral ({HORARIO_TXT} hs) · La intensidad del verde indica "
               "el volumen absoluto; el porcentaje, el peso de esa franja dentro del día.")

    df_heatmap = df[(df['hora'] >= HORA_GRAF_INI) & (df['hora'] <= HORA_GRAF_FIN) &
                    (~df['dia_semana'].isin(['Sábado', 'Domingo']))]

    if not df_heatmap.empty:
        heatmap_counts = df_heatmap.groupby(['dia_semana', 'hora'])[COL_ID].nunique().reset_index(name='Chats')
        totals_per_day = heatmap_counts.groupby('dia_semana')['Chats'].transform('sum')
        heatmap_counts['Porcentaje'] = (heatmap_counts['Chats'] / totals_per_day * 100).round(1)

        horas = list(range(HORA_GRAF_INI, HORA_GRAF_FIN + 1))
        heatmap_data = (heatmap_counts.pivot(index='dia_semana', columns='hora', values='Chats')
                        .reindex(index=DAY_ORDER_LABORAL, columns=horas).fillna(0))
        heatmap_pct = (heatmap_counts.pivot(index='dia_semana', columns='hora', values='Porcentaje')
                       .reindex(index=DAY_ORDER_LABORAL, columns=horas).fillna(0))

        z = heatmap_data.values
        zmax = z.max() if z.max() > 0 else 1
        etiquetas_x = [f"{h:02d}h" for h in horas]

        fig_heatmap = go.Figure(data=go.Heatmap(
            z=z,
            x=etiquetas_x,
            y=list(heatmap_data.index),
            customdata=heatmap_pct.values,
            colorscale=BDI_HEATSCALE,
            xgap=4, ygap=4,
            colorbar=dict(
                title=dict(text="Chats", font=dict(color='#0F5132', size=12)),
                thickness=12, len=0.75, outlinewidth=0, tickfont=dict(color='#4A5D57', size=11),
                ticks="outside", ticklen=4, tickcolor='#DDE5E1'
            ),
            hovertemplate="<b>%{y} · %{x}</b><br>Conversaciones: %{z}<br>Peso del día: %{customdata:.1f}%<extra></extra>",
            zmin=0, zmax=zmax
        ))

        annotations = []
        for i, day in enumerate(heatmap_data.index):
            for j, hour in enumerate(horas):
                val = z[i][j]
                if val == 0:
                    continue
                pct = heatmap_pct.values[i][j]
                intensity = val / zmax
                text_color = '#FFFFFF' if intensity > 0.60 else '#14382A'
                annotations.append(dict(
                    x=etiquetas_x[j], y=day,
                    text=f"<b>{int(val)}</b><br><span style='font-size:9px;opacity:0.85'>{pct:.0f}%</span>",
                    showarrow=False,
                    font=dict(color=text_color, size=12, family='Inter, Segoe UI, sans-serif'),
                    align="center"
                ))

        fig_heatmap.update_layout(annotations=annotations)
        fig_heatmap = apply_bdi_theme(fig_heatmap)
        fig_heatmap.update_xaxes(title="Hora del día", side="top", showgrid=False,
                                 tickfont=dict(color='#0F5132', size=12), ticks="")
        fig_heatmap.update_yaxes(title="", showgrid=False, autorange="reversed",
                                 tickfont=dict(color='#0F5132', size=13), ticks="")
        fig_heatmap.update_layout(
            title=dict(text="Distribución de Carga de Trabajo (Horario Comercial)",
                       font=dict(color='#0F5132', size=17), x=0.01),
            height=430,
            plot_bgcolor='#FBFDFC',
            margin=dict(t=90, b=30, l=110, r=40)
        )
        grafico(fig_heatmap, 'Mapa de calor: día y hora', 'asesores')

        pico = heatmap_counts.loc[heatmap_counts['Chats'].idxmax()]
        st.caption(f"🔥 **Pico de demanda:** {pico['dia_semana']} a las {int(pico['hora']):02d}:00 hs "
                   f"con {int(pico['Chats'])} conversaciones ({pico['Porcentaje']:.0f}% del día).")
    else:
        st.info("No hay chats registrados en jornada laboral para la selección actual.")

# ---------------------------------------------------------
# TAB CONEXIONES: COMPARATIVA ENTRE LÍNEAS DE WHATSAPP
# ---------------------------------------------------------


    res_con = resumen_por_conexion(df)

    if len(res_con) < 2:
        unica = res_con.iloc[0]['Conexión'] if not res_con.empty else "—"
        st.info(f"La selección actual solo incluye la conexión **{unica}**. "
                "Ampliá el filtro de conexiones o de períodos para comparar líneas entre sí.")

    section_header("PANORAMA", "Rendimiento por Línea de WhatsApp",
                   subtitle="Cada línea se mide sobre sus propios días activos: una conexión que arrancó "
                            "a mitad de mes no es comparable en volumen bruto.")

    for _, fila in res_con.iterrows():
        color = CONEXION_COLORS.get(fila['Conexión'], '#157347')
        st.markdown(
            f"<div style='border-left:5px solid {color};background:#FFFFFF;border:1px solid #E5EBE8;"
            f"border-radius:12px;padding:10px 16px;margin-bottom:10px;'>"
            f"<b style='color:{color};font-size:1.05rem'>{fila['Conexión']}</b>"
            f"<span style='color:#5B6E67;font-size:0.85rem'> · activa del "
            f"{fila['Desde'].strftime('%d/%m/%Y')} al {fila['Hasta'].strftime('%d/%m/%Y')} "
            f"({int(fila['Días Hábiles'])} días hábiles)</span></div>",
            unsafe_allow_html=True
        )
        c = st.columns(6)
        c[0].metric("Conversaciones", f"{int(fila['Conversaciones']):,}")
        c[1].metric("Chats / Día", f"{fila['Chats/Día']:.1f}")
        c[2].metric("Contactos", f"{int(fila['Contactos']):,}")
        c[3].metric("% Nuevos", f"{fila['% Nuevos']:.1f}%")
        c[4].metric("FRT Mediano", f"{fila['FRT Mediano']:.0f} min" if pd.notna(fila['FRT Mediano']) else "s/d")
        c[5].metric("Resolución Mediana", f"{fila['Resolución Mediana']:.0f} min"
                    if pd.notna(fila['Resolución Mediana']) else "s/d")
        st.write("")

    # Lectura automática: compara la línea principal contra el resto.
    if len(res_con) >= 2:
        principal = res_con.iloc[0]
        lecturas = []
        for _, otra in res_con.iloc[1:].iterrows():
            if pd.notna(otra['% Nuevos']) and pd.notna(principal['% Nuevos']) and principal['% Nuevos'] > 0:
                veces = otra['% Nuevos'] / principal['% Nuevos']
                if veces >= 1.5:
                    lecturas.append(
                        f"**{otra['Conexión']}** trae **{otra['% Nuevos']:.0f}% de contactos nuevos** contra "
                        f"{principal['% Nuevos']:.0f}% de {principal['Conexión']} ({veces:.0f}× más): "
                        "funciona como puerta de entrada, no como atención de cartera.")
            if pd.notna(otra['FRT Mediano']) and pd.notna(principal['FRT Mediano']):
                if otra['FRT Mediano'] > principal['FRT Mediano'] * 1.3:
                    lecturas.append(
                        f"⚠️ **{otra['Conexión']}** responde en **{otra['FRT Mediano']:.0f} min** contra "
                        f"{principal['FRT Mediano']:.0f} min de {principal['Conexión']}. "
                        "Si es la línea que capta prospectos, ese retraso pega donde más cuesta.")
        if lecturas:
            st.info("🔎 **Lectura automática**\n\n" + "\n\n".join(f"- {l}" for l in lecturas))

    divider()

    section_header("TABLA COMPARATIVA", "Todas las Métricas Lado a Lado")
    tabla = res_con.drop(columns=['Desde', 'Hasta']).copy()
    st.dataframe(
        tabla.style.format({
            'Chats/Contacto': '{:.2f}', 'Chats/Día': '{:.1f}', '% Nuevos': '{:.1f}%',
            'FRT Mediano': '{:.1f}',
            'Resolución Mediana': '{:.0f}', '% Inicia Cliente': '{:.0f}%'
        }),
        column_config={
            "Chats/Día": st.column_config.NumberColumn(help="Conversaciones divididas los días hábiles en que ESA línea estuvo activa."),
            "% Nuevos": st.column_config.NumberColumn(help="Porcentaje de conversaciones con un contacto que escribe por primera vez."),
            "FRT Mediano": st.column_config.NumberColumn(help="Minutos hasta el primer mensaje enviado desde BDI."),
            "% Inicia Cliente": st.column_config.NumberColumn(help="Conversaciones abiertas por el cliente y no por el asesor.")
        },
        hide_index=True, **ANCHO
    )

    divider()

# ---------------------------------------------------------
# TAB CAPTACIÓN: EMBUDO DE LA LÍNEA COMERCIAL
# ---------------------------------------------------------

# ---------------------------------------------------------
# ASESORES: capacidad instalada y eficiencia por persona
# ---------------------------------------------------------
with tab_ase:

    lineas_p = list(df['conexion'].dropna().unique())
    if not lineas_p:
        st.info("No hay conexiones en la selección actual.")
    else:
        sugerida_p = detectar_linea_principal(df)
        idx_p = lineas_p.index(sugerida_p) if sugerida_p in lineas_p else 0
        linea_pri = st.selectbox(
            "Línea a analizar:", lineas_p, index=idx_p, key="sel_linea_principal",
            help="Por defecto la de mayor volumen. Todas las métricas de esta solapa son "
                 "exclusivas de esta línea: no se mezcla con ninguna otra conexión."
        )

        df_pri = df[df['conexion'] == linea_pri]

        if df_pri.empty:
            st.info(f"No hay conversaciones de **{linea_pri}** en la selección actual.")
        else:
            conv_p = df_pri[COL_ID].nunique()
            cont_p = df_pri['contactNumber'].nunique()
            dias_p = dias_habiles_efectivos(df_pri['createdAt_dt'])

            section_header("PANORAMA", f"Atención de Cartera · {linea_pri}",
                           subtitle=f"{dias_p} días hábiles · jornada {HORARIO_TXT} hs. Todo lo de esta solapa "
                                    "corresponde únicamente a esta conexión.")

            p = st.columns(6)
            p[0].metric("Conversaciones", f"{conv_p:,}")
            p[1].metric("Clientes Atendidos", f"{cont_p:,}")
            p[2].metric("Chats / Cliente", f"{conv_p/cont_p:.2f}" if cont_p else "s/d")
            p[3].metric("Chats / Día", f"{conv_p/dias_p:.1f}" if dias_p else "s/d")
            p[4].metric("FRT Mediano", f"{df_pri['FRT_min'].median():.0f} min" if df_pri['FRT_min'].notna().any() else "s/d")
            p[5].metric("FRT p90", f"{df_pri['FRT_min'].quantile(0.9):.0f} min" if df_pri['FRT_min'].notna().any() else "s/d",
                        help="El 10% de conversaciones peor atendidas esperó al menos esto.")

            p2 = st.columns(6)
            p2[0].metric("Resolución Mediana", f"{df_pri['res_time_wh_min'].median():.0f} min" if df_pri['res_time_wh_min'].notna().any() else "s/d")
            p2[1].metric("Resolución p90", f"{df_pri['res_time_wh_min'].quantile(0.9):.0f} min"
                         if df_pri['res_time_wh_min'].notna().any() else "s/d",
                         help="El 10% de conversaciones que más tarda en cerrarse.")
            p2[2].metric("Chats / Hora", f"{conv_p/dias_p/HORAS_JORNADA:.1f}" if dias_p else "s/d",
                         help=f"Promedio diario repartido en las {HORAS_JORNADA:.0f} horas de jornada.")
            p2[3].metric("Contactos Nuevos", f"{int(df_pri['isNewContact'].sum()):,}")
            p2[4].metric("% Nuevos", f"{df_pri['isNewContact'].mean()*100:.1f}%")
            p2[5].metric("Inicia el Cliente", f"{df_pri['startedByContact'].mean()*100:.0f}%")

            divider()

            section_header("ASESORES", f"Rendimiento Individual dentro de {linea_pri}",
                           subtitle="Estas cifras son solo de esta línea. El mismo asesor tiene números "
                                    "distintos en las otras conexiones.")
            mu = metricas_usuario_linea(df_pri)
            st.dataframe(
                mu[['user', 'Chats', '% de la Línea', 'Chats/Día', 'Contactos', 'Chats/Contacto',
                    'FRT_Mediano', 'FRT_p90', 'Resolucion_Mediana', 'Nuevos']].rename(columns={
                        'user': 'Asesor', 'FRT_Mediano': 'FRT Mediano (min)', 'FRT_p90': 'FRT p90 (min)',
                        'Resolucion_Mediana': 'Resolución Mediana (min)',
                        'Nuevos': 'Contactos Nuevos'
                    }).style.format({
                        '% de la Línea': '{:.1f}%', 'Chats/Día': '{:.1f}', 'Chats/Contacto': '{:.2f}',
                        'FRT Mediano (min)': '{:.1f}', 'FRT p90 (min)': '{:.0f}',
                        'Resolución Mediana (min)': '{:.0f}'
                    }),
                column_config={
                    "FRT p90 (min)": st.column_config.NumberColumn(help="La cola: el 10% peor atendido de este asesor."),
                    "Chats/Contacto": st.column_config.NumberColumn(help="Cuántas veces vuelve a escribir el mismo cliente a este asesor."),
                },
                hide_index=True, **ANCHO
            )

            fig_pu = px.bar(
                mu.sort_values('Chats'), x='Chats', y='user', orientation='h', text='Chats',
                color='user', color_discrete_map=USER_COLORS,
                title=f"Volumen por Asesor · {linea_pri}"
            )
            fig_pu.update_traces(textposition='outside', cliponaxis=False)
            fig_pu = apply_bdi_theme(fig_pu)
            fig_pu.update_layout(showlegend=False, xaxis_title="Conversaciones", yaxis_title="", height=400,
                                 margin=dict(t=70, b=55, l=110, r=90))
            grafico(fig_pu, 'Volumen por asesor', 'asesores')
            comp_p = mu.melt(id_vars='user', value_vars=['FRT_Mediano', 'FRT_p90'],
                             var_name='Métrica', value_name='Minutos')
            comp_p['Métrica'] = comp_p['Métrica'].map({'FRT_Mediano': 'Mediana', 'FRT_p90': 'p90 (la cola)'})
            fig_pf = px.bar(
                comp_p, x='Minutos', y='user', color='Métrica', orientation='h', barmode='group',
                color_discrete_map={'Mediana': '#157347', 'p90 (la cola)': '#C9A227'},
                title=f"Respuesta: Mediana vs. Cola · {linea_pri}"
            )
            fig_pf.update_traces(texttemplate='%{x:.0f}', textposition='outside', cliponaxis=False)
            fig_pf = apply_bdi_theme(fig_pf, legend_below=True)
            fig_pf.update_layout(xaxis_title="Minutos", yaxis_title="", legend_title="", height=420,
                                 margin=dict(t=70, b=90, l=110, r=90))
            grafico(fig_pf, 'Tiempo de respuesta: mediana vs cola', 'asesores')

            divider()

            divider()

            section_header("PATRIMONIO", f"Cartera de Cada Asesor · {linea_pri}",
                           subtitle="Cantidad de chats y porcentaje por segmento, dentro de la cartera de "
                                    "cada uno. Sirve para ver quién concentra patrimonio alto y quién "
                                    "atiende volumen de tickets chicos.")
            fig_pat = fig_patrimonio_por_asesor(df_pri)
            if fig_pat is not None:
                grafico(fig_pat, 'Mix patrimonial por asesor', 'asesores')
            else:
                st.info("No hay segmentos patrimoniales etiquetados en esta línea con los filtros actuales.")

            divider()

            section_header("VELOCIDAD", "Semáforo de Primera Respuesta",
                           subtitle=f"Minutos de jornada laboral ({HORARIO_TXT} hs), por conversación: en una "
                                    "línea de cartera el mismo cliente escribe muchas veces y cada consulta "
                                    "merece respuesta.")
            tr_p = df_pri['FRT_min'].apply(clasificar_tramo).value_counts().reindex(ORDEN_TRAMOS).fillna(0).reset_index()
            tr_p.columns = ['Tramo', 'Chats']
            tr_p['Pct'] = tr_p['Chats'] / conv_p * 100
            tr_p['Texto'] = tr_p.apply(lambda r: f"{int(r['Chats'])} ({r['Pct']:.0f}%)", axis=1)
            fig_trp = px.bar(
                tr_p[::-1], x='Chats', y='Tramo', orientation='h', text='Texto',
                color='Tramo', color_discrete_map=TRAMO_COLORS,
                category_orders={'Tramo': ORDEN_TRAMOS[::-1]},
                title=f"Tiempo hasta la Primera Respuesta · {linea_pri}"
            )
            fig_trp.update_traces(textposition='outside', cliponaxis=False)
            fig_trp = apply_bdi_theme(fig_trp)
            fig_trp.update_layout(showlegend=False, xaxis_title="Conversaciones", yaxis_title="",
                                  height=400, margin=dict(t=70, b=55, l=185, r=120))
            grafico(fig_trp, 'Semáforo de primera respuesta', 'asesores')

            divider()

# ---------------------------------------------------------
# TAB 2: BROKERS Y PATRIMONIO
# ---------------------------------------------------------


    section_header("COMPOSICIÓN MENSUAL", "Reparto de Chats por Asesor, Mes a Mes",
                   subtitle="Cada barra es un mes completo. La altura es el volumen; los colores, quién lo atendió.")

    opciones_conx = ['Todas las conexiones'] + list(conexiones_disponibles)
    conx_comp = st.radio("Conexión a mostrar:", opciones_conx, horizontal=True, key="radio_comp_mensual",
                         help="Los asesores atienden en las dos líneas. Separarlas muestra repartos "
                              "muy distintos: la comercial la concentran pocas personas.")

    df_comp = df if conx_comp == 'Todas las conexiones' else df[df['conexion'] == conx_comp]

    if df_comp.empty:
        st.info(f"No hay conversaciones de **{conx_comp}** con los filtros actuales.")
    else:
        top_n = st.slider(
            "Asesores a etiquetar en cada mes:", 3, 8, 5, key="slider_top_mes",
            help="Los primeros de cada mes por volumen. Siempre muestran nombre, cantidad y "
                 "porcentaje: si la porción es muy finita para escribir adentro, la etiqueta "
                 "se ubica arriba de la barra con una flecha. Ningún dato queda solo en el hover."
        )

        fig_comp = fig_composicion_mensual(df_comp, periodos_disponibles, top_n=top_n)
        if fig_comp is None:
            st.info("No hay datos para componer el gráfico con los filtros actuales.")
        else:
            fig_comp = apply_bdi_theme(fig_comp, legend_below=True)
            fig_comp.update_layout(legend_title="Asesor", uniformtext=dict(minsize=11, mode='show'),
                                   margin=dict(t=80, b=120, l=90, r=130))
            grafico(fig_comp, 'Composición mensual por asesor', 'asesores')
            st.caption(f"Se etiquetan los {top_n} asesores de mayor volumen de cada mes. "
                       "El resto de las porciones conserva su color y su altura; el detalle "
                       "aparece al pasar el cursor.")

    # =======================================================
    # CURVA DE APRENDIZAJE DE LOS CLIENTES NUEVOS
    # =======================================================
    # El histórico completo, no el filtrado por período: la curva necesita seguir
    # a cada alta durante semanas después del mes en que entró.
    base_hist = df_raw[df_raw['conexion'] == linea_pri]
    ritmo_mad = ritmo_cliente_maduro(base_hist)
    altas_marcadas, _descartadas = cohorte_clientes_nuevos(base_hist, 0)
    if len(altas_marcadas) >= 8:
        divider()
        section_header(
            "CLIENTES NUEVOS", "Cuánto Tarda un Cliente en Encontrar su Ritmo",
            subtitle="Cuántas consultas genera un cliente recién dado de alta, día a día, "
                     "y cuánto tarda en consultar como cualquier otro. Define cuánta "
                     "capacidad consume cada alta, que es lo que permite planificar "
                     "dotación contra objetivos de venta.")

        piso = st.select_slider(
            "Mínimo de altas para dibujar una semana:", options=[8, 10, 15, 20, 30],
            value=10, key="piso_curva",
            help="La curva avanza mientras haya al menos esta cantidad de altas con esa "
                 "antigüedad cumplida dentro de datos sin huecos. Con un piso más bajo "
                 "llega más lejos, pero las últimas semanas descansan en poca evidencia.")

        curva = curva_relativa_semanal(base_hist, ritmo_mad, min_altas=piso)
        fig_curva = fig_curva_aprendizaje(curva)

        if fig_curva is None:
            st.info(
                "Todavía no hay suficientes altas con seguimiento dentro de un tramo de "
                "datos sin huecos. Bajá el piso, o sumá a Drive los meses que falten: "
                "un alta solo cuenta si la semana que se le mide cae entera dentro de "
                "un tramo continuo.", icon="📅")
        else:
            mad_sem = semana_de_madurez(curva)
            sin_vuelta, n_v = clientes_sin_retorno(base_hist, 21)
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Altas en la semana 0", f"{int(curva['n'].iloc[0]):,}",
                      help="Contactos marcados por el CRM como nuevos. La cohorte se achica "
                           "en las semanas siguientes: n está escrito debajo de cada punto.")
            k2.metric("Pico de la primera semana", f"{curva['ratio'].iloc[0]:.2f}x",
                      help="Veces el ritmo de un cliente ya instalado.")
            k3.metric("Se vuelve indistinguible",
                      f"semana {mad_sem}" if mad_sem is not None else "fuera de rango",
                      help="Primera semana en la que el margen de confianza ya contiene el "
                           "nivel maduro.")
            k4.metric("No vuelven a consultar",
                      f"{sin_vuelta*100:.0f}%" if sin_vuelta is not None else "s/d",
                      help="Altas que tras la conversación inicial no escribieron más en "
                           "sus primeros 21 días.")

            grafico(fig_curva, "Curva de aprendizaje", "asesores")

            if mad_sem is not None:
                extra = curva[curva['semana'] < mad_sem]['ratio'].sub(1).clip(lower=0).sum()
                st.success(
                    f"**Todo el exceso está en las primeras {mad_sem} semana(s).** El pico "
                    f"es de {curva['ratio'].iloc[0]:.1f} veces el ritmo normal y se "
                    f"desinfla rápido: desde la semana {mad_sem} el margen de confianza ya "
                    f"contiene el nivel maduro, o sea que la diferencia deja de ser "
                    f"distinguible. En total, cada alta genera alrededor de "
                    f"**{extra * ritmo_mad * 7:.1f} consultas de más** que un cliente ya "
                    f"instalado durante su arranque.", icon="📈")

            avisos = []
            flojas = curva[curva['n'] < 25]
            if not flojas.empty:
                avisos.append(
                    f"Desde la **semana {int(flojas['semana'].iloc[0])}** la curva se apoya "
                    f"en menos de 25 altas y la banda se ensancha: ahí el promedio es "
                    "orientativo. El `n` de cada punto está escrito abajo.")
            marcados_tot = int((base_hist['isNewContact'] == True).sum())
            contactos_tot = base_hist['contactNumber'].nunique()
            if marcados_tot < contactos_tot * 0.3:
                avisos.append(
                    f"El CRM marca como contacto nuevo a **{marcados_tot} de "
                    f"{contactos_tot:,}** contactos. El campo es confiable cuando está "
                    "—una sola marca por contacto y siempre en su primera conversación— "
                    "pero no se puede verificar que esa muestra represente a todas las altas.")
            tr = tramos_continuos(base_hist)
            if len(tr) > 1:
                avisos.append(
                    f"Los datos tienen **{len(tr)} tramos separados** por huecos de "
                    "calendario. Una semana solo se cuenta si cae entera dentro de un "
                    "tramo, así que llenar los meses faltantes en Drive alarga la curva.")
            for a in avisos:
                st.caption("⚠️ " + a)

    divider()

# ---------------------------------------------------------
# TAB 5: FRICCIÓN Y COMPLEJIDAD
# ---------------------------------------------------------

# ---------------------------------------------------------
# CARTERA Y CLIENTES: brokers, patrimonio, servicios y fricción
# ---------------------------------------------------------
with tab_car:

    df_exp = df.explode('brokers')
    df_exp['brokers'] = df_exp['brokers'].fillna('Sin Broker')

    section_header("ALCANCE REAL", "Análisis Basado en Usuarios Únicos")
    col_b5, col_b6 = st.columns(2)
    with col_b5:
        unique_brokers = df_exp[df_exp['brokers'] != 'Sin Broker'].drop_duplicates(subset=['contactNumber', 'brokers'])
        broker_users = unique_brokers['brokers'].value_counts().reset_index()
        broker_users.columns = ['Broker', 'Usuarios_Unicos']
        fig_broker_usr = px.pie(
            broker_users, values='Usuarios_Unicos', names='Broker', hole=0.45,
            color='Broker', color_discrete_map=BROKER_COLORS,
            title="Personas Únicas Atendidas por Broker"
        )
        fig_broker_usr.update_traces(texttemplate='%{value}<br>%{percent}', textposition='auto',
                                     textfont=dict(size=15), outsidetextfont=dict(size=12, color='#1A252C'))
        fig_broker_usr = apply_bdi_theme(fig_broker_usr, legend_below=True)
        fig_broker_usr.update_layout(margin=dict(t=60, b=80, l=40, r=40))
        grafico(fig_broker_usr, 'Personas únicas por broker', 'asesores')

    with col_b6:
        unique_tiers = df[df['tier'] != 'Sin Etiqueta Monto'].drop_duplicates(subset=['contactNumber', 'tier'])
        tier_users = unique_tiers['tier'].value_counts().reset_index()
        tier_users.columns = ['Segmento', 'Usuarios_Unicos']
        fig_tier_usr = px.pie(
            tier_users, values='Usuarios_Unicos', names='Segmento', hole=0.45,
            color='Segmento', color_discrete_map=TIER_COLORS,
            title="Personas Únicas Atendidas por Patrimonio",
            category_orders={'Segmento': TIERS}
        )
        fig_tier_usr.update_traces(texttemplate='%{value}<br>%{percent}', textposition='auto',
                                   textfont=dict(size=15), outsidetextfont=dict(size=12, color='#1A252C'))
        fig_tier_usr = apply_bdi_theme(fig_tier_usr, legend_below=True)
        fig_tier_usr.update_layout(margin=dict(t=60, b=80, l=40, r=40))
        grafico(fig_tier_usr, 'Personas únicas por segmento patrimonial', 'asesores')

    divider()

    section_header("SERVICIOS", "Etiquetas Comerciales",
                   subtitle="Membresía, Agro, Consultoría y demás etiquetas del CRM que no son broker ni segmento.")
    df_serv = df.explode('servicios').dropna(subset=['servicios'])
    if not df_serv.empty:
        serv_users = df_serv.drop_duplicates(subset=['contactNumber', 'servicios'])
        serv_u = serv_users.groupby('servicios')['contactNumber'].nunique().reset_index(name='Contactos')
        fig_serv_u = px.bar(
            serv_u.sort_values('Contactos'), x='Contactos', y='servicios', orientation='h', text='Contactos',
            color='servicios', color_discrete_map=SERVICIO_COLORS,
            title="Contactos Únicos por Servicio"
        )
        fig_serv_u.update_traces(textposition='outside', cliponaxis=False)
        fig_serv_u = apply_bdi_theme(fig_serv_u)
        fig_serv_u.update_layout(showlegend=False, xaxis_title="Contactos únicos", yaxis_title="")
        grafico(fig_serv_u, 'Contactos únicos por servicio', 'asesores')
    else:
        st.info("No hay etiquetas de servicio en la selección actual.")

    divider()

    section_header("COMPOSICIÓN CRUZADA", "Brokers vs. Segmentos Patrimoniales")
    df_tier_broker = df_exp[df_exp['tier'] != 'Sin Etiqueta Monto'].groupby(['brokers', 'tier']).size().reset_index(name='Chats')
    totals = df_tier_broker.groupby('brokers')['Chats'].transform('sum')
    df_tier_broker['Porcentaje'] = (df_tier_broker['Chats'] / totals * 100).round(1)
    df_tier_broker['Texto'] = df_tier_broker['Chats'].astype(str) + " (" + df_tier_broker['Porcentaje'].astype(str) + "%)"

    fig_tier_broker = px.bar(
        df_tier_broker, x='Chats', y='brokers', color='tier',
        barmode='group', orientation='h', text='Texto',
        category_orders={'tier': TIERS}, color_discrete_map=TIER_COLORS,
        title="Volumen de Consultas Patrimoniales por Broker"
    )
    fig_tier_broker.update_traces(textposition='outside', cliponaxis=False)
    fig_tier_broker = apply_bdi_theme(fig_tier_broker, legend_below=True)
    fig_tier_broker.update_layout(
        xaxis_title="Cantidad de Chats", yaxis_title="Broker", legend_title="Segmento (USD)",
        height=820, margin=dict(t=70, b=95, l=110, r=110)
    )
    grafico(fig_tier_broker, 'Brokers vs segmentos patrimoniales', 'asesores')

# ---------------------------------------------------------
# TAB 3: CLIENTES
# ---------------------------------------------------------


    section_header("RANKING", "Top 10 Clientes con Mayor Interacción")
    df_clients_all = df.groupby(['contactName', 'contactNumber']).agg(
        Total_Chats=(COL_ID, 'nunique'),
        Asesor_Habitual=('user', lambda x: x.mode()[0] if not x.mode().empty else ''),
        Segmento_Monto=('tier', lambda x: x.mode()[0] if not x.mode().empty else '')
    ).reset_index()

    df_top10 = df_clients_all.sort_values('Total_Chats', ascending=False).head(10).sort_values('Total_Chats', ascending=True)

    # Igual que en el PDF: `color=` desarma el orden del eje si no se fija a mano.
    orden_top10 = df_top10.sort_values('Total_Chats')['contactName'].tolist()
    fig_top10 = px.bar(
        df_top10, x='Total_Chats', y='contactName', orientation='h', text='Total_Chats',
        color='Asesor_Habitual', color_discrete_map=USER_COLORS,
        category_orders={'contactName': orden_top10},
        title="Top 10 Clientes (Color = Asesor Principal)"
    )
    fig_top10.update_traces(textposition='outside', cliponaxis=False)
    fig_top10 = apply_bdi_theme(fig_top10, legend_below=True)
    fig_top10.update_layout(height=640, xaxis_title="Conversaciones", yaxis_title="",
                            margin=dict(t=70, b=95, l=230, r=90))
    grafico(fig_top10, 'Top 10 clientes', 'asesores')

    divider()

    section_header("BASE DE CLIENTES", "Listado Completo e Interactivo")

    df_pareto = df_clients_all.sort_values('Total_Chats', ascending=False)
    total_chats_pareto = df_pareto['Total_Chats'].sum()
    if total_chats_pareto > 0:
        df_pareto['CumSum'] = df_pareto['Total_Chats'].cumsum()
        df_pareto['CumPct'] = df_pareto['CumSum'] / total_chats_pareto
        pareto_80_idx = df_pareto[df_pareto['CumPct'] <= 0.8].shape[0]
        if pareto_80_idx == 0: pareto_80_idx = 1
        pareto_client_pct = (pareto_80_idx / len(df_pareto)) * 100
        st.info(f"💡 **Concentración de la Demanda (Ley de Pareto):** El **{pareto_client_pct:.1f}%** de los clientes ({pareto_80_idx} de {len(df_pareto)}) genera el 80% del volumen total de chats.")

    search_query = st.text_input("🔍 Buscador de clientes (nombre o número telefónico):", "")
    df_filtered_clients = df_clients_all.copy().sort_values('Total_Chats', ascending=False)

    if search_query:
        mask = (
            df_filtered_clients['contactName'].astype(str).str.contains(search_query, case=False, na=False, regex=False) |
            df_filtered_clients['contactNumber'].astype(str).str.contains(search_query, case=False, na=False, regex=False)
        )
        df_filtered_clients = df_filtered_clients[mask]

    st.caption(f"Mostrando **{len(df_filtered_clients):,}** clientes registrados.")
    st.dataframe(
        df_filtered_clients.rename(columns={
            'contactName': 'Nombre del Cliente', 'contactNumber': 'Número de Teléfono',
            'Total_Chats': 'Total Chats', 'Asesor_Habitual': 'Asesor Principal', 'Segmento_Monto': 'Segmento Patrimonial'
        }),
        hide_index=True, **ANCHO, height=420
    )

# ---------------------------------------------------------
# TAB 4: ACTIVIDAD POR USUARIO Y EFICIENCIA OPERATIVA
# ---------------------------------------------------------


    df_exp_5 = df.explode('brokers')
    df_exp_5['brokers'] = df_exp_5['brokers'].fillna('Sin Broker')

    section_header("RESUMEN EJECUTIVO", "Fricción y Complejidad de un Vistazo")
    contactos_unicos_5 = df['contactNumber'].nunique()
    ratio_global = (df[COL_ID].nunique() / contactos_unicos_5) if contactos_unicos_5 > 0 else np.nan
    res_time_med = df['res_time_wh_min'].median()

    df_brk_ratio_kpi = df_exp_5[df_exp_5['brokers'] != 'Sin Broker'].groupby('brokers').agg(
        Chats=(COL_ID, 'nunique'), Usuarios=('contactNumber', 'nunique')
    )
    df_brk_ratio_kpi['Ratio'] = df_brk_ratio_kpi['Chats'] / df_brk_ratio_kpi['Usuarios']
    broker_mas_dependiente = df_brk_ratio_kpi['Ratio'].idxmax() if not df_brk_ratio_kpi.empty else "—"

    df_tier_frt_kpi = df[df['tier'] != 'Sin Etiqueta Monto'].groupby('tier')['FRT_min'].median().dropna()
    segmento_mas_lento = df_tier_frt_kpi.idxmax() if not df_tier_frt_kpi.empty else "—"

    kf1, kf2, kf3, kf4 = st.columns(4)
    kf1.metric("Ratio Global de Fricción", f"{ratio_global:.2f} chats/cliente" if pd.notna(ratio_global) else "s/d", help="Promedio de chats por cliente único.")
    kf2.metric("Resolución Mediana", f"{res_time_med:.0f} min" if pd.notna(res_time_med) else "s/d", help="Mediana del tiempo de resolución en horario laboral. La mediana evita que unos pocos chats de varios días distorsionen el número.")
    kf3.metric("Broker Más Dependiente", broker_mas_dependiente, help="Broker con mayor promedio de consultas por cliente.")
    kf4.metric("Segmento Más Lento (FRT)", segmento_mas_lento, help="Segmento patrimonial con la mediana de respuesta inicial más lenta.")

    divider()

    section_header(
        "FRICCIÓN", "Índice de Independencia del Cliente",
        subtitle="Cuántas veces nos vuelve a escribir un mismo cliente único. Un ratio menor indica mayor autonomía."
    )

    df_fric_broker = df_exp_5[df_exp_5['brokers'] != 'Sin Broker'].groupby('brokers').agg(
        Chats=(COL_ID, 'nunique'), Usuarios=('contactNumber', 'nunique')
    ).reset_index()
    df_fric_broker['Ratio'] = df_fric_broker['Chats'] / df_fric_broker['Usuarios']

    fig_fric_b = px.bar(
        df_fric_broker.sort_values('Ratio', ascending=True), x='Ratio', y='brokers', orientation='h', text='Ratio',
        color='brokers', color_discrete_map=BROKER_COLORS,
        title="Ratio de Chats por Usuario (por Broker)"
    )
    fig_fric_b.update_traces(texttemplate='%{text:.2f} chats/usr', textposition='outside', cliponaxis=False)
    fig_fric_b = add_reference_line(fig_fric_b, df_fric_broker['Ratio'].mean(), orientation='v')
    fig_fric_b = apply_bdi_theme(fig_fric_b)
    fig_fric_b.update_layout(xaxis_title="Promedio de Chats por Cliente", yaxis_title="Broker",
                             showlegend=False, height=420, margin=dict(t=70, b=55, l=110, r=120))
    grafico(fig_fric_b, 'Chats por cliente, por broker', 'asesores')

    divider()

    section_header(
        "COMPLEJIDAD OPERATIVA", "Análisis de Tiempos de Atención (SLA)",
        subtitle="Cruza tiempos de resolución y de primera respuesta con plataformas y patrimonio."
    )

    df_comp_tier = df[df['tier'] != 'Sin Etiqueta Monto'].groupby('tier')['FRT_min'].median().reset_index()

    fig_comp_t = px.bar(
        df_comp_tier, x='FRT_min', y='tier', orientation='h', text='FRT_min',
        color='tier', color_discrete_map=TIER_COLORS, category_orders={'tier': TIERS},
        title="SLA de Facto: FRT Mediano por Patrimonio"
    )
    fig_comp_t.update_traces(texttemplate='%{text:.1f} min', textposition='outside', cliponaxis=False)
    fig_comp_t = add_reference_line(fig_comp_t, df_comp_tier['FRT_min'].mean(), orientation='v')
    fig_comp_t = apply_bdi_theme(fig_comp_t)
    fig_comp_t.update_layout(xaxis_title="Minutos (Mediana)", yaxis_title="Segmento Patrimonial",
                             showlegend=False, height=460, margin=dict(t=70, b=55, l=170, r=120))
    grafico(fig_comp_t, 'SLA de facto por segmento patrimonial', 'asesores')

    divider()

    section_header(
        "INTENSIDAD", "Conversaciones por Cliente según Segmento Patrimonial",
        subtitle="Chats divididos clientes únicos dentro de cada tramo de monto. Dice cuánta "
                 "atención consume en promedio un cliente de cada segmento, que no es lo mismo "
                 "que cuántos clientes hay en él."
    )
    df_int = df[df['tier'] != 'Sin Etiqueta Monto'].groupby('tier').agg(
        Chats=(COL_ID, 'nunique'), Clientes=('contactNumber', 'nunique')).reset_index()
    if not df_int.empty:
        df_int['Ratio'] = df_int['Chats'] / df_int['Clientes']
        df_int['Texto'] = df_int.apply(
            lambda r: f"{r['Ratio']:.2f} chats · {int(r['Clientes'])} clientes", axis=1)
        fig_int = px.bar(
            df_int, x='Ratio', y='tier', orientation='h', text='Texto',
            color='tier', color_discrete_map=TIER_COLORS, category_orders={'tier': TIERS},
            title="Conversaciones por Cliente Único, según Patrimonio"
        )
        fig_int.update_traces(textposition='outside', cliponaxis=False)
        fig_int = add_reference_line(fig_int, df_int['Chats'].sum() / df_int['Clientes'].sum(),
                                     orientation='v', label='Promedio general')
        fig_int = apply_bdi_theme(fig_int)
        fig_int.update_layout(showlegend=False, xaxis_title="Chats por cliente único",
                              yaxis_title="Segmento Patrimonial", height=460,
                              margin=dict(t=70, b=55, l=170, r=190))
        grafico(fig_int, 'Conversaciones por cliente según patrimonio', 'asesores')
        st.caption("🟡 La línea dorada marca el promedio de toda la cartera etiquetada. "
                   "Un segmento por encima consume más atención por cliente que el promedio.")
    else:
        st.info("No hay segmentos patrimoniales etiquetados con los filtros actuales.")

    st.caption("🟡 La línea punteada dorada marca el promedio del grupo. Los tiempos usan **mediana**: "
               "unas pocas conversaciones que quedan abiertas varios días vuelven engañoso el promedio simple.")

# ---------------------------------------------------------
# COMERCIAL: embudo de ventas
# ---------------------------------------------------------
with tab_com:

    lineas = list(df['conexion'].dropna().unique())
    if not lineas:
        st.info("No hay conexiones en la selección actual.")
    else:
        sugerida = detectar_linea_captacion(df)
        idx = lineas.index(sugerida) if sugerida in lineas else 0
        linea_cap = st.selectbox(
            "Línea de captación a analizar:", lineas, index=idx,
            help="Por defecto se propone la línea con mayor proporción de contactos nuevos. "
                 "Si mañana sumás otra línea comercial, aparece acá sola."
        )

        df_cap = df[df['conexion'] == linea_cap]
        leads = analizar_captacion(df_cap, df_raw, linea_cap)

        if leads.empty:
            st.info(f"No hay conversaciones de **{linea_cap}** en la selección actual.")
        else:
            # ---- Base del embudo: TODOS los contactos únicos que escribieron al comercial.
            # Un solo filtro antes de medir conversión: quién es lead y quién no.
            # «No califica», «En proceso» y los sin etiquetar NO son escalones del embudo:
            # son las tres formas distintas de no haber cerrado todavía, y se abren abajo
            # en la barra de conciliación. Meterlas como escalón mezcla un descarte
            # definitivo con una conversación que sigue abierta.
            total_leads = len(leads)
            es_cliente = ((leads['Desenlace'] == DES_CLIENTE) | (leads['Estado'] == 'Ya era cliente'))

            n_cliente = int(es_cliente.sum())
            nuevos = leads[~es_cliente]
            n_leads = len(nuevos)

            n_membresia = int((nuevos['Desenlace'] == DES_MEMBRESIA).sum())
            n_consultoria = int((nuevos['Desenlace'] == DES_CONSULTORIA).sum())
            n_derivado = int((nuevos['Desenlace'] == DES_DERIVADO).sum())
            no_califica = int((nuevos['Desenlace'] == DES_NO_CALIFICA).sum())
            en_proceso = int((nuevos['Desenlace'] == DES_EN_PROCESO).sum())
            sin_definir = int((nuevos['Desenlace'] == DES_SIN_DEFINIR).sum())
            n_ganados = n_membresia + n_consultoria + n_derivado
            conversion = n_ganados / n_leads * 100 if n_leads else np.nan
            horas_der = nuevos.loc[nuevos['Desenlace'] == DES_DERIVADO, 'Horas a Derivación'].median()

            section_header("EMBUDO", f"Del Primer Mensaje a la Venta · {linea_cap}",
                           subtitle="La unidad es el contacto único, no la conversación. Un solo filtro: "
                                    "quién es lead y quién ya era cliente. El último escalón se abre en "
                                    "las tres formas de ganarlo.")

            # ---- Embudo centrado de tres niveles.
            # Cada fila es una barra apilada con un espaciador transparente a la izquierda,
            # de ancho (máximo − total de la fila) / 2. Eso la centra y produce la silueta
            # de embudo sin salir de go.Bar, que permite segmentar el último nivel.
            etiquetas_y = ['3 · Leads ganados', '2 · Leads reales', '1 · Escribieron al comercial']
            anchos = [n_ganados, n_leads, total_leads]
            ancho_max = max(total_leads, 1)

            def _pct(v, base):
                return f"{v / base * 100:.0f}%" if base else "s/d"

            espaciador = [(ancho_max - a) / 2 for a in anchos]
            fig_emb = go.Figure()
            fig_emb.add_bar(y=etiquetas_y, x=espaciador, orientation='h',
                            marker=dict(color='rgba(0,0,0,0)'), showlegend=False,
                            hoverinfo='skip', name='')
            fig_emb.add_bar(
                y=etiquetas_y, x=[0, n_leads, total_leads], orientation='h',
                marker=dict(color=['rgba(0,0,0,0)', COLOR_ETAPA_2, COLOR_ETAPA_1],
                            line=dict(color='#FFFFFF', width=2)),
                text=['',
                      f"{n_leads} leads reales · {_pct(n_leads, total_leads)} de los que escribieron",
                      f"{total_leads} contactos únicos"],
                textposition='inside', insidetextanchor='middle',
                textfont=dict(color='#FFFFFF', size=17, family='Inter, Segoe UI, sans-serif'),
                showlegend=False, name='Etapa',
                hovertemplate="%{y}<br>%{x} contactos<extra></extra>"
            )
            # Los segmentos finos del último escalón se anotan afuera: en el PDF no
            # existe el hover, así que la cifra tiene que estar escrita en la hoja.
            acumulado_g = 0.0
            anotar_fuera = []
            for etiqueta, valor in [(DES_MEMBRESIA, n_membresia),
                                    (DES_CONSULTORIA, n_consultoria),
                                    (DES_DERIVADO, n_derivado)]:
                if valor and valor / ancho_max < 0.06:
                    anotar_fuera.append((etiqueta, valor,
                                         espaciador[0] + acumulado_g + valor / 2))
                acumulado_g += valor

            anotados = {e for e, _, _ in anotar_fuera}
            for etiqueta, valor in [(DES_MEMBRESIA, n_membresia),
                                    (DES_CONSULTORIA, n_consultoria),
                                    (DES_DERIVADO, n_derivado)]:
                corto = etiqueta.split(' - ')[0].split(' a ')[0]
                fig_emb.add_bar(
                    y=etiquetas_y, x=[valor, 0, 0], orientation='h', name=etiqueta,
                    marker=dict(color=DESENLACE_COLORS[etiqueta], line=dict(color='#FFFFFF', width=2)),
                    text=[f"{corto}<br>{valor} · {_pct(valor, n_leads)}"
                          if (valor and etiqueta not in anotados) else '', '', ''],
                    textposition='inside', insidetextanchor='middle', cliponaxis=False,
                    textfont=dict(color='#FFFFFF', size=15, family='Inter, Segoe UI, sans-serif'),
                    hovertemplate=f"<b>{etiqueta}</b><br>%{{x}} leads<extra></extra>"
                )

            for k, (etiqueta, valor, xpos) in enumerate(anotar_fuera):
                fig_emb.add_annotation(
                    x=xpos, y='3 · Leads ganados', xref='x', yref='y',
                    text=f"<b>{etiqueta.split(' - ')[0].split(' a ')[0]}</b> {valor} · "
                         f"{_pct(valor, n_leads)}",
                    showarrow=True, arrowhead=2, arrowwidth=1.4,
                    arrowcolor=DESENLACE_COLORS[etiqueta],
                    ax=0, ay=42 + k * 26, font=dict(size=12, color='#1A252C'),
                    bgcolor='rgba(255,255,255,0.93)', bordercolor=DESENLACE_COLORS[etiqueta],
                    borderwidth=1, borderpad=3)

            fig_emb = apply_bdi_theme(fig_emb, legend_below=True)
            fig_emb.update_layout(
                title=dict(text=f"Embudo Comercial · {linea_cap}",
                           font=dict(color='#0F5132', size=20), x=0.01, xanchor='left'),
                barmode='stack', bargap=0.30,
                xaxis=dict(visible=False, range=[0, ancho_max * 1.02]),
                yaxis=dict(tickfont=dict(color='#0F5132', size=16), showgrid=False,
                           categoryorder='array', categoryarray=etiquetas_y),
                legend_title="Cómo se ganó",
                uniformtext=dict(minsize=11, mode='show'),
                height=470, margin=dict(t=80, b=150, l=250, r=200)
            )
            pendientes = n_leads - n_ganados
            # Las anotaciones van FUERA del área del gráfico (xref paper), con margen
            # derecho reservado: antes se escribían en coordenadas de dato y el texto
            # quedaba cortado contra el borde.
            if n_cliente:
                fig_emb.add_annotation(
                    xref='paper', x=1.015, y='2 · Leads reales', xanchor='left',
                    yanchor='bottom', yshift=2, text=f"<b>−{n_cliente}</b> ya eran clientes",
                    showarrow=False, align='left', font=dict(color='#8A6D00', size=14))
            # El total de los tres grupos sobre los leads reales. Los segmentos ya
            # muestran su porcentaje por separado, pero el número que define si el
            # embudo funciona es la suma, y hasta ahora había que calcularla a mano.
            # Va junto con lo que se cae, en un solo bloque: son dos textos sobre la
            # misma fila y por separado se superponían.
            if n_leads:
                txt_pend = (f"<br><span style='font-size:12px;color:#7A867F'>−{pendientes} "
                            f"sin cerrar todavía</span>" if pendientes else "")
                fig_emb.add_annotation(
                    xref='paper', x=1.015, y='3 · Leads ganados', xanchor='left',
                    yanchor='top', yshift=-2, showarrow=False, align='left',
                    text=f"<b>{n_ganados} ganados · {conversion:.1f}%</b><br>"
                         f"<span style='font-size:12px;color:#5B6E67'>de los "
                         f"{n_leads} leads reales</span>{txt_pend}",
                    font=dict(color='#0F5132', size=15))
            grafico(fig_emb, 'Embudo comercial', 'comercial')

            k = st.columns(5)
            k[0].metric("Escribieron", f"{total_leads:,}",
                        help="Contactos únicos que escribieron al número comercial.")
            k[1].metric("Leads Reales", f"{n_leads:,}",
                        delta=f"−{n_cliente} ya eran clientes", delta_color="off",
                        help="Lo que queda tras descontar a quienes ya tenían membresía o consultoría, "
                             "o ya conversaban con la mesa de asesores.")
            k[2].metric("Leads Ganados", f"{n_ganados:,}",
                        help="Membresía + consultoría + derivados a un asesor.")
            k[3].metric("Tasa de Conversión", f"{conversion:.1f}%" if pd.notna(conversion) else "s/d",
                        help="Ganados sobre leads reales. Es un piso mientras queden leads sin definir.")
            k[4].metric("Sin Cerrar", f"{pendientes:,}",
                        delta=f"{pendientes/n_leads*100:.0f}% de los leads" if n_leads else None,
                        delta_color="off",
                        help="El hueco entre leads reales y ganados. Abajo se abre en sus tres causas.")

            k2 = st.columns(5)
            k2[0].metric("Membresías", f"{n_membresia:,}", help="Etiqueta «Membresia - Comercial».")
            k2[1].metric("Consultorías", f"{n_consultoria:,}", help="Etiqueta «Consultoria - Comercial».")
            k2[2].metric("Derivados", f"{n_derivado:,}",
                         delta=f"{horas_der:.0f} hs hasta derivar" if pd.notna(horas_der) else None,
                         delta_color="off",
                         help="Etiqueta de derivación, o el contacto aparece después conversando con un asesor.")
            k2[3].metric("No Califica", f"{no_califica:,}",
                         delta=f"{no_califica/n_leads*100:.1f}% de los leads" if n_leads else None,
                         delta_color="off",
                         help="Decidido que no: mostraron interés pero no llegan a los mínimos.")
            k2[4].metric("FRT p90", f"{nuevos['FRT_min'].quantile(0.9):.0f} min" if nuevos['FRT_min'].notna().any() else "s/d",
                         help="El 10% peor atendido de los leads espera al menos esto, en minutos de jornada laboral.")

            # Las ventas cerradas, nombre por nombre y en Excel. Los dos números de
            # arriba dicen cuántas fueron; esto dice quiénes son, que es lo que se
            # necesita para ir a buscarlas.
            det_gan, res_gan = tablas_ganados(nuevos)
            if not det_gan.empty:
                st.download_button(
                    f"⬇ Descargar las {len(det_gan)} membresías y consultorías ganadas en Excel",
                    data=a_excel({'Ganadas': det_gan, 'Resumen': res_gan}),
                    file_name=f"ganadas_{len(det_gan)}_"
                              f"{datetime.now():%Y-%m-%d}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument."
                         "spreadsheetml.sheet",
                    key="dl_ganados",
                    help="Cada venta con quién la cerró, cuánto tardó desde el primer "
                         "mensaje y el perfil cargado. Los derivados a la mesa van en el "
                         "descargable de reasignaciones, más abajo.")

            # ---- Conciliación: los leads reales desglosados al 100%.
            # Es la auditoría del embudo. Si todo está etiquetado, "Sin definir" debe
            # quedar en cero y las otras cinco tienen que sumar exactamente los leads reales.
            section_header("CONCILIACIÓN", f"Los {n_leads} Leads Reales, Categoría por Categoría",
                           subtitle="El hueco entre leads y ganados no es una sola cosa: «No aplica» es un "
                                    "descarte decidido, «En proceso» es una charla abierta y «Sin definir» "
                                    "es un desenlace que nadie registró. Solo el tercero es un problema.")

            categorias = [(DES_MEMBRESIA, n_membresia), (DES_CONSULTORIA, n_consultoria),
                          (DES_DERIVADO, n_derivado), (DES_NO_CALIFICA, no_califica),
                          (DES_EN_PROCESO, en_proceso), (DES_SIN_DEFINIR, sin_definir)]
            fig_con = go.Figure()
            finos = {e for e, v in categorias if v and n_leads and v / n_leads < 0.05}
            for etiqueta, valor in categorias:
                if not valor:
                    continue
                pct = valor / n_leads * 100 if n_leads else 0
                fig_con.add_bar(
                    y=['Leads reales'], x=[valor], orientation='h', name=etiqueta,
                    marker=dict(color=DESENLACE_COLORS[etiqueta], line=dict(color='#FFFFFF', width=2)),
                    text=[f"{valor}<br>{pct:.0f}%" if etiqueta not in finos else ''], textposition='inside', insidetextanchor='middle',
                    textfont=dict(color='#FFFFFF' if etiqueta != DES_SIN_DEFINIR else '#14382A', size=15),
                    hovertemplate=f"<b>{etiqueta}</b><br>%{{x}} leads ({pct:.1f}%)<extra></extra>"
                )
            acum_c = 0.0
            for etiqueta, valor in categorias:
                if valor and n_leads and valor / n_leads < 0.05:
                    fig_con.add_annotation(
                        x=acum_c + valor / 2, y='Leads reales', xref='x', yref='y',
                        text=f"<b>{etiqueta}</b> {valor} · {valor/n_leads*100:.0f}%",
                        showarrow=True, arrowhead=2, arrowwidth=1.4,
                        arrowcolor=DESENLACE_COLORS[etiqueta], ax=0, ay=-42,
                        font=dict(size=12, color='#1A252C'), bgcolor='rgba(255,255,255,0.93)',
                        bordercolor=DESENLACE_COLORS[etiqueta], borderwidth=1, borderpad=3)
                acum_c += valor

            fig_con = apply_bdi_theme(fig_con, legend_below=True)
            fig_con.update_layout(
                title=dict(text="Desglose Completo de los Leads Reales",
                           font=dict(color='#0F5132', size=20), x=0.01, xanchor='left'),
                barmode='stack', bargap=0.6,
                xaxis=dict(visible=False, range=[0, max(n_leads, 1) * 1.01]),
                yaxis=dict(showticklabels=False, showgrid=False),
                legend_title="Desenlace", uniformtext=dict(minsize=11, mode='show'),
                height=340, margin=dict(t=100, b=120, l=40, r=40)
            )
            grafico(fig_con, 'Conciliación de leads reales', 'comercial')

            if sin_definir == 0 and n_leads:
                st.success(f"Los {n_leads} leads del período están todos etiquetados: "
                           f"{n_ganados} ganados, {no_califica} no aplican y {en_proceso} en proceso. "
                           "La conversión que muestra el embudo es el número real, no un piso.", icon="✅")

            # Los clientes existentes ya aparecen como escalón del embudo; acá solo se
            # desglosa por qué quedaron fuera y si alguno igual terminó comprando.
            con_tag = int((leads['Desenlace'] == DES_CLIENTE).sum())
            solo_historial = n_cliente - con_tag
            if n_cliente:
                detalle_cli = []
                if con_tag:
                    detalle_cli.append(f"{con_tag} con etiqueta de membresía o consultoría vigente")
                if solo_historial:
                    detalle_cli.append(f"{solo_historial} que ya conversaban con la mesa de asesores")
                st.caption(f"ℹ️ Los **{n_cliente} contactos que ya eran clientes** se descuentan en el "
                           f"escalón 2: {' y '.join(detalle_cli)}. No son captación, pero miden cuánta "
                           "carga de consulta absorbe el número comercial "
                           f"({n_cliente/total_leads*100:.0f}% de todo lo que entra).")

            ganados_clientes = int(leads.loc[es_cliente, 'Desenlace'].isin(DESENLACES_GANADOS).sum())
            if ganados_clientes:
                st.caption(f"💰 De esos clientes existentes, **{ganados_clientes} terminaron comprando** "
                           "por este número. Es upsell, no captación de leads nuevos, así que no entra "
                           "en la tasa de conversión — pero la venta se hizo acá.")

            if n_ganados == 0 and n_leads:
                st.info("Todavía no hay ningún lead con las etiquetas **«Membresia - Comercial»** o "
                        "**«Consultoria - Comercial»**. El tablero ya las reconoce: en cuanto se carguen "
                        "en Whaticket, el embudo se llena solo, sin tocar el código.", icon="🏷️")

            divider()

            section_header("VELOCIDAD", "Cuánto Tarda en Contestarse un Lead",
                           subtitle=f"Minutos de jornada laboral ({HORARIO_TXT} hs). En captación lo que "
                                    "define el resultado es la cola, no el promedio.")
            col_v1, col_v2 = st.columns([3, 2])
            with col_v1:
                tramos = (nuevos['Tramo'].value_counts()
                          .reindex(ORDEN_TRAMOS).fillna(0).reset_index())
                tramos.columns = ['Tramo', 'Leads']
                tramos['Pct'] = tramos['Leads'] / n_leads * 100
                tramos['Texto'] = tramos.apply(lambda r: f"{int(r['Leads'])} ({r['Pct']:.0f}%)", axis=1)
                fig_tr = px.bar(
                    tramos[::-1], x='Leads', y='Tramo', orientation='h', text='Texto',
                    color='Tramo', color_discrete_map=TRAMO_COLORS,
                    category_orders={'Tramo': ORDEN_TRAMOS[::-1]},
                    title="Semáforo de Primera Respuesta"
                )
                fig_tr.update_traces(textposition='outside', cliponaxis=False)
                fig_tr = apply_bdi_theme(fig_tr)
                fig_tr.update_layout(showlegend=False, xaxis_title="Leads", yaxis_title="",
                                     height=400, margin=dict(t=70, b=55, l=185, r=110))
                grafico(fig_tr, 'Semáforo de primera respuesta a leads', 'comercial')
            with col_v2:
                dentro = nuevos[~nuevos['fuera_horario']]['FRT_min'].median()
                fuera = nuevos[nuevos['fuera_horario']]['FRT_min'].median()
                n_fuera = int(nuevos['fuera_horario'].sum())
                st.markdown("##### Dentro vs. fuera de horario")
                real_med = nuevos['FRT_real'].median()
                st.metric("Espera real del lead (reloj de pared)",
                          f"{real_med/60:.1f} hs" if pd.notna(real_med) else "s/d",
                          help="Tiempo calendario que el lead percibe, sin descontar noches ni fines de "
                               "semana. Las demás métricas usan minutos de jornada laboral.")
                st.metric("Leads fuera de horario", f"{n_fuera:,}",
                          help=f"Entraron fuera de la jornada de {HORARIO_TXT} hs, o un fin de semana o feriado.")
                st.metric("FRT mediano dentro de horario", f"{dentro:.0f} min" if pd.notna(dentro) else "s/d")
                st.metric("FRT mediano fuera de horario", f"{fuera:.0f} min" if pd.notna(fuera) else "s/d")
                if pd.notna(dentro) and pd.notna(fuera) and fuera > dentro * 3:
                    st.warning(f"Aun midiendo solo minutos de jornada, un lead que entra fuera de horario "
                               f"espera **{fuera/dentro:.0f} veces más**. "
                               "Un autorespondedor que fije expectativa y pida datos cuesta poco y tapa ese agujero.",
                               icon="⚠️")

            divider()

            divider()

            section_header("POR ASESOR", "Volumen, Velocidad y Cierre en una Sola Tabla",
                           subtitle="Antes esto estaba partido en dos tablas con columnas repetidas. "
                                    "Acá se ve de corrido: cuántos leads tomó cada uno, cuán rápido "
                                    "contestó y en qué terminaron.")

            por_asesor = nuevos.groupby('Asesor').agg(
                Leads=('contactNumber', 'nunique'),
                FRT_Mediano=('FRT_min', 'median'),
                FRT_p90=('FRT_min', lambda s: s.quantile(0.9)),
                Membresias=('Desenlace', lambda s: int((s == DES_MEMBRESIA).sum())),
                Consultorias=('Desenlace', lambda s: int((s == DES_CONSULTORIA).sum())),
                Derivados=('Desenlace', lambda s: int((s == DES_DERIVADO).sum())),
                No_Califica=('Desenlace', lambda s: int((s == DES_NO_CALIFICA).sum())),
                En_Proceso=('Desenlace', lambda s: int((s == DES_EN_PROCESO).sum())),
                Sin_Definir=('Desenlace', lambda s: int((s == DES_SIN_DEFINIR).sum())),
            ).reset_index()
            por_asesor['Ganados'] = (por_asesor['Membresias'] + por_asesor['Consultorias']
                                     + por_asesor['Derivados'])
            por_asesor['% Conversión'] = np.where(por_asesor['Leads'] > 0,
                                                  por_asesor['Ganados'] / por_asesor['Leads'] * 100, np.nan)
            por_asesor['% Sin Definir'] = por_asesor['Sin_Definir'] / por_asesor['Leads'] * 100
            por_asesor = por_asesor.sort_values('Leads', ascending=False)

            st.dataframe(
                por_asesor[['Asesor', 'Leads', 'FRT_Mediano', 'FRT_p90',
                            'Membresias', 'Consultorias', 'Derivados', 'Ganados', '% Conversión',
                            'No_Califica', 'En_Proceso', 'Sin_Definir', '% Sin Definir']].rename(columns={
                    'FRT_Mediano': 'FRT Mediano', 'FRT_p90': 'FRT p90', 'No_Califica': 'No Califica',
                    'Membresias': 'Membresías', 'Consultorias': 'Consultorías',
                    'En_Proceso': 'En Proceso', 'Sin_Definir': 'Sin Definir'}).style.format({
                        'FRT Mediano': '{:.0f}', 'FRT p90': '{:.0f}',
                        '% Conversión': '{:.1f}%', '% Sin Definir': '{:.0f}%'}),
                column_config={
                    "FRT Mediano": st.column_config.NumberColumn(help="Minutos de jornada hasta la primera respuesta."),
                    "FRT p90": st.column_config.NumberColumn(help="El 10% de leads peor atendidos esperó al menos esto."),
                    "Ganados": st.column_config.NumberColumn(help="Membresías + consultorías + derivados."),
                    "% Conversión": st.column_config.NumberColumn(help="Ganados sobre los leads reales de ese asesor."),
                    "En Proceso": st.column_config.NumberColumn(help="Charla abierta: todavía no se decidió."),
                    "Sin Definir": st.column_config.NumberColumn(help="Sin ninguna etiqueta de desenlace."),
                },
                hide_index=True, **ANCHO
            )

            if len(por_asesor):
                top = por_asesor.iloc[0]
                peso = top['Leads'] / n_leads * 100 if n_leads else 0
                if peso > 70:
                    st.warning(f"**{top['Asesor']}** concentra el **{peso:.0f}%** de los leads de esta línea. "
                               "Si está en una reunión o de licencia, la captación se frena entera.", icon="⚠️")

            section_header("FLUJO", "Entrada de Leads y Ventanas sin Cobertura")
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                por_dia = nuevos.groupby(['fecha', 'Desenlace']).size().reset_index(name='Leads')
                fig_fd = px.bar(
                    por_dia, x='fecha', y='Leads', color='Desenlace',
                    color_discrete_map=DESENLACE_COLORS,
                    category_orders={'Desenlace': DESENLACES},
                    title="Leads por Día y Desenlace"
                )
                fig_fd = apply_bdi_theme(fig_fd, legend_below=True)
                fig_fd.update_layout(barmode='stack', xaxis_title="Fecha", yaxis_title="Leads",
                                     legend_title="", height=340)
                grafico(fig_fd, 'Leads por día y desenlace', 'comercial')
            with col_f2:
                por_hora = nuevos.groupby('hora_ingreso').agg(
                    Leads=('contactNumber', 'count'), FRT=('FRT_min', 'median')).reset_index()
                fig_fh = go.Figure()
                fig_fh.add_bar(x=por_hora['hora_ingreso'], y=por_hora['Leads'], name='Leads que entran',
                               marker_color='#8FBF74')
                fig_fh.add_scatter(x=por_hora['hora_ingreso'], y=por_hora['FRT'], name='FRT mediano (min)',
                                   yaxis='y2', mode='lines+markers',
                                   line=dict(color='#C9A227', width=3), marker=dict(size=8))
                fig_fh = apply_bdi_theme(fig_fh, legend_below=True)
                fig_fh.update_layout(
                    title=dict(text="Hora de Entrada vs. Demora en Responder", font=dict(color='#0F5132', size=17), x=0.01),
                    xaxis=dict(title="Hora del día", dtick=1),
                    yaxis=dict(title="Leads"),
                    yaxis2=dict(title="Minutos", overlaying='y', side='right', showgrid=False,
                                title_font=dict(color='#8A6D00'), tickfont=dict(color='#8A6D00')),
                    height=340
                )
                grafico(fig_fh, 'Hora de entrada vs demora', 'comercial')
            st.caption("💡 Las horas donde la barra es alta y la línea dorada también lo es son las ventanas "
                       "a cubrir primero: ahí entra volumen y se responde tarde.")

            divider()

            # =======================================================
            # ATRIBUCIÓN: QUÉ TRAJO CADA PUBLICACIÓN
            # =======================================================
            section_header(
                "ATRIBUCIÓN", "Qué Publicación Precede a Cada Pico de Leads",
                subtitle="Cada lead se fecha por el momento exacto en que escribió por primera vez, "
                         "no por el día en que cerró. Lo que mueve una publicación es gente que "
                         "escribe; el cierre llega después y fecharlo ahí correría el efecto.")

            # El calendario se relee solo: Drive se revisa cada 2 minutos y, si la
            # planilla cambió de fecha de modificación, se vuelve a bajar y el
            # caché se invalida. El botón es para no esperar esos 2 minutos.
            c_cal, c_btn = st.columns([5, 1])
            with c_cal:
                if eventos_df.empty:
                    st.caption("Calendario de publicaciones: **no encontrado** en la carpeta de Drive.")
                else:
                    st.caption(
                        f"Calendario de publicaciones: **{len(eventos_df)} cargadas**, de "
                        f"{eventos_df['dia'].min():%d/%m/%Y} a {eventos_df['dia'].max():%d/%m/%Y}. "
                        "Se relee solo cuando editás la planilla en Drive.")
            with c_btn:
                st.button("🔄 Releer", key="btn_releer_eventos",
                          on_click=marcar_sincronizacion, **ANCHO,
                          help="Fuerza la relectura ahora, sin esperar la revisión automática.")

            serie_cruda = serie_diaria_leads(leads, hasta=df_cap['createdAt_dt'].max())
            eventos_rango, eventos_fuera = eventos_en_rango(eventos_df, serie_cruda)
            vent_ev = _ventanas(eventos_rango, serie_cruda)
            serie_leads = linea_base(serie_cruda.copy(), vent_ev)

            if not eventos_fuera.empty:
                st.caption(
                    "Fuera del período con datos, no se pueden atribuir: " +
                    ", ".join(f"**{t}** ({d:%d/%m/%Y})"
                              for t, d in zip(eventos_fuera['titulo'], eventos_fuera['dia'])) +
                    ". Mostrarlas con cero leads se leería como que no funcionaron.")

            if eventos_df.empty:
                st.info(
                    "**Todavía no hay calendario de publicaciones.** Subí a la misma carpeta de "
                    "Drive un archivo llamado **eventos.xlsx** con tres columnas — `fecha`, "
                    "`titulo` y `canal` — y cada fila va a dibujarse como una línea vertical en "
                    "el gráfico, con su atribución calculada abajo. El gráfico ya funciona sin "
                    "él: marca los picos por su cuenta.", icon="📅")

            f_ev = fig_leads_con_eventos(serie_leads, eventos_rango)
            if f_ev is not None:
                grafico(f_ev, "Leads por día con publicaciones", "atribucion")

            picos = serie_leads[serie_leads['pico']]
            if not picos.empty:
                # Un pico que cae DENTRO de la ventana de una publicación ya está
                # explicado: es su arrastre. Avisar por él sería ruido — el video
                # del 31/10 también levanta el 1 y el 2 de noviembre.
                explicado = pd.Series(False, index=picos.index)
                for a, b in vent_ev:
                    explicado |= picos['dia'].between(a, b)
                sin_marcar = picos[~explicado]
                if not sin_marcar.empty:
                    lista = ", ".join(
                        f"**{d:%d/%m}** ({int(n)} leads, esperaba {e:.0f})"
                        for d, n, e in zip(sin_marcar['dia'], sin_marcar['leads'], sin_marcar['esperado']))
                    st.warning(
                        f"Estos días tuvieron un pico que no tiene ninguna publicación cargada: "
                        f"{lista}. Si sabés qué salió esos días, cargalo en el calendario.", icon="🔎")

            if not eventos_rango.empty:
                tabla_atr = atribuir(leads, eventos_rango, serie_cruda.copy())
                if not tabla_atr.empty:
                    st.markdown("###### Cuántos leads le corresponden a cada publicación")
                    st.caption(
                        "**Esperados** es la mediana de ese mismo día de la semana en las semanas "
                        "previas, dejando afuera los días que ya pertenecen a otra publicación. "
                        "**Incrementales** es la diferencia: los leads que no se explican por el "
                        "ritmo normal de ese día. El lunes corre al 166% del promedio y el domingo "
                        "al 59%, así que comparar contra un promedio plano marcaría como pico "
                        "cualquier lunes.")
                    vis = tabla_atr.copy()
                    vis['Fecha'] = vis['Fecha'].dt.strftime('%d/%m/%Y')
                    vis['Conversión'] = [
                        f"{g/o*100:.0f}% ({g}/{o})" if o else "—"
                        for g, o in zip(vis['Ganados'], vis['Leads observados'])]
                    if vis['Parcial'].any():
                        st.caption("⚠️ Las filas marcadas incluyen el último día del export, que está "
                                   "cortado a la hora de la descarga: su ventana todavía no cerró.")
                    vis['Publicación'] = np.where(vis['Parcial'], vis['Publicación'] + ' ⚠️',
                                                  vis['Publicación'])
                    st.dataframe(
                        vis[['Fecha', 'Publicación', 'Canal', 'Días', 'Leads observados',
                             'Esperados sin publicar', 'Incrementales', 'Conversión']],
                        hide_index=True, **ANCHO)
                    st.caption(
                        "Un lead que entra hoy tarda en resolverse: 50% el mismo día, 81% a los 7 "
                        "días, 91% a los 14. La conversión de las publicaciones más recientes va a "
                        "subir sola con el tiempo; no es que hayan rendido peor.")
                    libres = serie_leads.attrs.get('dias_limpios', 0)
                    if libres < 0.3 * len(serie_leads):
                        st.caption(
                            f"⚠️ Solo **{libres} de {len(serie_leads)} días** quedan libres de "
                            "alguna publicación, así que la línea de base se calcula con poca "
                            "evidencia. Con publicaciones muy seguidas el esperado queda "
                            "contaminado por el efecto de las propias piezas y los incrementales "
                            "salen **subestimados**: son un piso, no una medición fina.")

                # ---- Qué tipo de cliente trae cada publicación.
                comp = composicion_por_evento(leads, eventos_rango, serie_cruda.copy(),
                                              hoy=df_cap['createdAt_dt'].max())
                if not comp.empty:
                    divider()
                    section_header(
                        "PERFIL", "Asesoramiento o Producto: Qué Cliente Trae Cada Publicación",
                        subtitle="Por la misma puerta entran dos negocios distintos. El que se "
                                 "reasigna a la mesa busca que le manejen la cartera en su broker; "
                                 "el que compra membresía o consultoría cierra con el comercial y "
                                 "no pasa a la mesa. Saber cuál trae cada contenido es lo que "
                                 "permite decidir qué repetir.")

                    modo = st.radio("Cómo mirarlo:", ['Cantidad', 'Mix %'], horizontal=True,
                                    key="modo_mix_evento",
                                    help="«Cantidad» muestra el tamaño de cada publicación. "
                                         "«Mix %» las lleva a la misma escala para comparar "
                                         "composición entre piezas de distinto alcance.")
                    f_mix = fig_mix_por_evento(comp, modo=modo)
                    if f_mix is not None:
                        grafico(f_mix, "Mix por publicación", "atribucion")

                    inmaduras = comp[~comp['maduro']]
                    if not inmaduras.empty:
                        st.info(
                            "⏳ " + ", ".join(f"**{t}**" for t in inmaduras['titulo']) +
                            (" tiene " if len(inmaduras) == 1 else " tienen ") +
                            "menos de 14 días: sus leads todavía se están resolviendo y la franja "
                            "gris va a bajar sola. Su mix todavía no es comparable contra el de "
                            "una publicación vieja.")

                    # ---- Embudo de una publicación puntual.
                    elegida = st.selectbox(
                        "Ver el embudo de una publicación:", comp['titulo'].tolist(),
                        index=len(comp) - 1, key="sel_embudo_evento")
                    fila = comp[comp['titulo'] == elegida].iloc[0]
                    f_emb = fig_embudo_evento(fila)
                    if f_emb is not None:
                        grafico(f_emb, "Embudo del evento", "atribucion")
                        cli = int(fila['Ya eran clientes'])
                        a_, p_ = int(fila[NEG_ASESORAMIENTO]), int(fila[NEG_PRODUCTO])
                        if a_ + p_:
                            sesgo = ("hacia asesoramiento" if a_ > p_ * 1.5 else
                                     "hacia producto" if p_ > a_ * 1.5 else "repartido entre los dos")
                            st.caption(
                                f"De los {int(fila['Leads reales'])} leads reales que trajo, "
                                f"cerraron {a_ + p_}: **{a_}** se reasignaron a la mesa y "
                                f"**{p_}** compraron membresía o consultoría. El perfil está "
                                f"**{sesgo}**. Además escribieron {cli} personas que ya eran "
                                "clientes, que no cuentan como captación.")

            with st.expander("Cómo se carga el calendario de publicaciones"):
                st.markdown(
                    "Un Excel en la **misma carpeta de Drive** que los exports del CRM, con el "
                    "nombre `eventos.xlsx` (sirve cualquier nombre que contenga *evento*, "
                    "*publicacion* o *calendario*). No hace falta tocar nada de la vinculación "
                    "con Drive: es una lectura más.\n\n"
                    "| fecha | titulo | canal |\n|---|---|---|\n"
                    "| 2026-10-31 | Video energía nuclear | YouTube |\n"
                    "| 2026-11-02 | Reel terapia / Hernán | Instagram |\n\n"
                    "`titulo` y `canal` son opcionales. Las fechas se leen en cualquier formato "
                    "razonable, con día primero. Una fila con fecha ilegible se saltea y se avisa "
                    "cuál, en vez de romper el tablero.")
                for nivel, msg in log_eventos:
                    (st.success if nivel == 'ok' else st.warning if nivel == 'warn' else st.error)(msg)

            # =======================================================
            # REASIGNACIONES: PATRIMONIO Y BROKER DE LO QUE PASA A LA MESA
            # =======================================================
            reas = leads[leads['Desenlace'] == DES_DERIVADO].copy()
            if not reas.empty:
                divider()
                con_monto = (reas['Monto'] != 'Sin dato').mean() * 100
                con_broker = (reas['Broker'] != 'Sin dato').mean() * 100
                section_header(
                    "REASIGNACIONES", "Cuánto Patrimonio y Qué Broker se le Pasa a la Mesa",
                    subtitle="Una reasignación no vale lo mismo que otra. Este es el único "
                             "desenlace con el perfil cargado: para pasarle un lead a un asesor "
                             f"hay que saber cuánto maneja y dónde opera, y de hecho "
                             f"{con_monto:.0f}% tiene monto y {con_broker:.0f}% tiene broker. "
                             "En las ventas de membresía y consultoría esa etiqueta no se carga.")

                k1, k2, k3, k4 = st.columns(4)
                k1.metric("Reasignados", f"{len(reas):,}")
                tramo_top = (reas[reas['Monto'] != 'Sin dato']['Monto'].value_counts()
                             .reindex([t for t in TIERS]).dropna())
                k2.metric("Tramo más frecuente",
                          tramo_top.idxmax() if len(tramo_top) else "s/d",
                          f"{int(tramo_top.max())} de {len(reas)}" if len(tramo_top) else None)
                brk_top = reas[reas['Broker'] != 'Sin dato']['Broker'].value_counts()
                k3.metric("Broker más frecuente", brk_top.idxmax() if len(brk_top) else "s/d",
                          f"{int(brk_top.max())} de {len(reas)}" if len(brk_top) else None)
                hs = reas['Horas a Derivación'].median()
                k4.metric("Demora mediana a la mesa",
                          f"{hs/24:.1f} días" if pd.notna(hs) else "s/d",
                          help="Desde el primer mensaje al comercial hasta que aparece "
                               "conversando en la línea de asesores.")

                # Los tramos altos son pocos casos: conviene decirlo antes de que
                # alguien lea una tendencia donde hay tres personas.
                altos = int(reas['Monto'].isin(TIERS[2:]).sum())
                if 0 < altos < 10:
                    st.caption(f"De patrimonio alto (100K USD en adelante) hay **{altos} casos**. "
                               "Alcanza para describirlos uno por uno, no para sacar porcentajes.")

                f_perfil = fig_reasignaciones_perfil(reas)
                if f_perfil is not None:
                    grafico(f_perfil, "Perfil de las reasignaciones", "reasignaciones")

                st.markdown("###### Filtrar las reasignaciones")
                fc1, fc2 = st.columns(2)
                tramos_disp = [t for t in TIERS if t in set(reas['Monto'])]
                if 'Sin dato' in set(reas['Monto']):
                    tramos_disp.append('Sin dato')
                brokers_disp = sorted(set(reas['Broker']))
                with fc1:
                    f_monto = st.multiselect("Tramo de patrimonio:", tramos_disp,
                                             default=tramos_disp, key="f_monto_reas")
                with fc2:
                    f_brk = st.multiselect("Broker:", brokers_disp, default=brokers_disp,
                                           key="f_broker_reas")

                sel = reas[reas['Monto'].isin(f_monto) & reas['Broker'].isin(f_brk)].copy()
                if sel.empty:
                    st.info("Ningún lead reasignado cumple los dos filtros a la vez.")
                else:
                    pct = len(sel) / len(reas) * 100
                    st.caption(f"**{len(sel)}** de {len(reas)} reasignaciones ({pct:.0f}%) "
                               "en la selección.")
                    vis = sel.sort_values('Primer Chat', ascending=False).copy()
                    vis['Primer Chat'] = vis['Primer Chat'].dt.strftime('%d/%m %H:%M')
                    vis['A la mesa'] = vis['Horas a Derivación'].map(
                        lambda h: '—' if pd.isna(h) else (f"{h:.0f} h" if h < 48
                                                          else f"{h/24:.0f} días"))
                    st.dataframe(
                        vis[['contactName', 'Monto', 'Broker', 'Asesor', 'Primer Chat',
                             'A la mesa', 'Conversaciones']].rename(columns={
                                'contactName': 'Lead', 'Asesor': 'Atendió en comercial',
                                'Conversaciones': 'Chats'}),
                        hide_index=True, **ANCHO)

                    # El Excel baja la selección que está a la vista, con los dos
                    # filtros aplicados: si alguien filtró por tramo alto y Balanz,
                    # el archivo trae eso y no la tabla entera.
                    det_x, res_x = tablas_reasignaciones(sel)
                    st.download_button(
                        "⬇ Descargar estas reasignaciones en Excel",
                        data=a_excel({'Reasignaciones': det_x, 'Resumen': res_x}),
                        file_name=f"reasignaciones_{len(sel)}_leads_"
                                  f"{datetime.now():%Y-%m-%d}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument."
                             "spreadsheetml.sheet",
                        key="dl_reas",
                        help="Dos hojas: el detalle lead por lead y un resumen por "
                             "tramo de patrimonio y broker. Baja lo que esté filtrado.")

            divider()

            section_header("DETALLE", "Lead por Lead")
            opciones_det = DESENLACES + [DES_CLIENTE]
            filtro_des = st.multiselect("Filtrar por desenlace:", opciones_det, default=DESENLACES,
                                        key="filtro_desenlace",
                                        help=f"«{DES_CLIENTE}» está fuera del embudo; se puede sumar acá "
                                             "para revisar qué consultas llegan al número comercial.")
            det = leads[leads['Desenlace'].isin(filtro_des)].copy()
            det = det.sort_values('Primer Chat', ascending=False)
            det['Primer Chat'] = det['Primer Chat'].dt.strftime('%d/%m %H:%M')
            st.caption(f"{len(det):,} leads en la selección.")
            st.dataframe(
                det[['contactName', 'Asesor', 'Primer Chat', 'Desenlace', 'FRT_min',
                     'Conversaciones', 'Etiquetas']].rename(columns={
                        'contactName': 'Lead', 'FRT_min': 'FRT (min laborales)',
                        'Conversaciones': 'Chats'}).style.format({'FRT (min laborales)': '{:.0f}'}),
                hide_index=True, **ANCHO
            )


# ---------------------------------------------------------
# TAB LÍNEA PRINCIPAL: CARTERA / ATENCIÓN DE CLIENTES
# ---------------------------------------------------------


# ---------------------------------------------------------
# REPORTE PDF
# ---------------------------------------------------------
with tab_pdf:
    section_header("EXPORTAR", "Reporte en PDF",
                   subtitle="Cada bloque se calcula sobre su propia línea: un reporte de asesores no "
                            "incluye ni un chat del comercial. Respeta el filtro de período del panel "
                            "lateral; la conexión la define la opción que elijas acá.")

    linea_ase = detectar_linea_principal(df_raw)
    linea_com = detectar_linea_captacion(df_raw)

    OPCIONES_PDF = {
        f"Solo Asesores ({linea_ase})": ['asesores'],
        f"Solo Comercial ({linea_com})": ['comercial'],
        "Completo (las dos líneas)": ['asesores', 'comercial'],
    }
    eleccion = st.radio("¿Qué querés exportar?", list(OPCIONES_PDF), key="radio_pdf")
    claves = OPCIONES_PDF[eleccion]

    df_pdf = df_raw.copy()
    if periodos_sel:
        df_pdf = df_pdf[df_pdf['periodo'].isin(periodos_sel)]
    base_ase = df_pdf[df_pdf['conexion'] == linea_ase]
    base_com = df_pdf[df_pdf['conexion'] == linea_com]

    # ---- Modo mensual, solo para el bloque de asesores.
    # El comercial se mide por campaña y por publicación, no por mes calendario,
    # así que esta opción no lo toca.
    mes_elegido = None
    if 'asesores' in claves:
        hist_ase = df_raw[df_raw['conexion'] == linea_ase]
        meses_ase = [p for p in periodos_disponibles if p in set(hist_ase['periodo'])]
        modo = st.radio(
            "¿Cómo querés ver el bloque de asesores?",
            ["Período completo, de punta a punta",
             "Un mes puntual, comparado contra su historia"],
            key="modo_ase",
            help="El modo mensual calcula todo sobre el mes elegido y le agrega adelante la "
                 "comparación contra el mes anterior, contra el promedio del resto y contra "
                 "cada uno de los demás meses.")
        if modo.startswith("Un mes"):
            if len(meses_ase) < 2:
                st.warning("Hace falta al menos dos meses cargados para poder comparar. "
                           f"Hoy hay {len(meses_ase)}.", icon="📅")
            else:
                mes_elegido = st.selectbox("Mes a analizar:", meses_ase,
                                           index=len(meses_ase) - 1, key="mes_ase")
                i_m = meses_ase.index(mes_elegido)
                prev_txt = f"contra **{meses_ase[i_m-1]}**" if i_m > 0 else \
                    "sin mes anterior con qué comparar (es el primero del histórico)"
                st.caption(f"Se compara {prev_txt}, contra el promedio de los otros "
                           f"{len(meses_ase)-1} meses, y contra cada mes en una tabla. "
                           "El filtro de período del panel lateral no afecta a este modo: "
                           "la comparación necesita todo el histórico.")

    resumen = []
    if 'asesores' in claves:
        if mes_elegido:
            n = df_raw[(df_raw['conexion'] == linea_ase) &
                       (df_raw['periodo'] == mes_elegido)][COL_ID].nunique()
            resumen.append(f"**{linea_ase}**: {n:,} conversaciones de {mes_elegido}")
        else:
            resumen.append(f"**{linea_ase}**: {base_ase[COL_ID].nunique():,} conversaciones")
    if 'comercial' in claves:
        resumen.append(f"**{linea_com}**: {base_com['contactNumber'].nunique():,} contactos")
    st.caption("Va a incluir " + " y ".join(resumen) +
               (f", del período {', '.join(periodos_sel) if periodos_sel else 'completo'}."
                if not mes_elegido else "."))

    # ---- Vista previa: ver la comparación antes de renderizar el PDF entero.
    if mes_elegido:
        with st.expander(f"Ver la comparación de {mes_elegido} antes de exportar",
                         expanded=True):
            hist_ase = df_raw[df_raw['conexion'] == linea_ase]
            matriz_prev = metricas_por_mes(hist_ase, periodos_disponibles)
            i_m = matriz_prev.index[matriz_prev['periodo'] == mes_elegido][0]
            prev_mes = matriz_prev.loc[i_m - 1, 'periodo'] if i_m > 0 else None

            d_mes_prev = hist_ase[hist_ase['periodo'] == mes_elegido]
            parcial_prev, hc, hm = cobertura_del_mes(d_mes_prev, mes_elegido)
            if parcial_prev:
                st.warning(
                    f"**{mes_elegido} está incompleto**: hay datos de {hc} de los {hm} días "
                    "hábiles del mes. Los totales no se comparan contra un mes entero "
                    "—una caída del 80% sería solo el calendario— así que quedan marcados "
                    "como no comparables y fuera del gráfico de variación. Los indicadores "
                    "por día y los tiempos de respuesta sí son válidos.", icon="📅")
            kpis = kpis_mes_comparado(matriz_prev, mes_elegido, parcial_prev)
            for fila_i in range(0, len(kpis), 5):
                cols = st.columns(5)
                for c, (et, val, var) in zip(cols, kpis[fila_i:fila_i + 5]):
                    c.metric(et, val)
                    c.markdown(f"<span style='color:{var[1]};font-size:.78rem'>{var[0]}</span>",
                               unsafe_allow_html=True)

            parciales_prev = meses_parciales(hist_ase, matriz_prev)
            g1 = fig_evolucion_destacada(matriz_prev, mes_elegido, parciales=parciales_prev)
            if g1 is not None:
                grafico(g1, "Evolución con el mes destacado", "reporte_mes")
            c1, c2 = st.columns(2)
            with c1:
                g2 = fig_variacion_metricas(matriz_prev, mes_elegido, 'anterior',
                                            parcial=parcial_prev)
                if g2 is not None:
                    grafico(g2, "Variación contra el mes anterior", "reporte_mes")
            with c2:
                g3 = fig_variacion_metricas(matriz_prev, mes_elegido, 'promedio',
                                            parcial=parcial_prev)
                if g3 is not None:
                    grafico(g3, "Variación contra el promedio", "reporte_mes")
            g4 = fig_tablero_asesores(hist_ase, mes_elegido, prev_mes)
            if g4 is not None:
                grafico(g4, "Cada asesor, indicador por indicador", "reporte_mes")
            g5 = fig_evolucion_por_asesor(hist_ase, mes_elegido, periodos_disponibles)
            if g5 is not None:
                grafico(g5, "Evolución de la participación por asesor", "reporte_mes")
            tm = tabla_metricas_meses(matriz_prev, mes_elegido, parciales_prev)
            if not tm.empty:
                st.markdown("###### Todos los indicadores, mes por mes")
                st.caption(f"La columna marcada con ▸ es {mes_elegido}.")
                st.dataframe(tm, hide_index=True, **ANCHO)

    if st.button("🖨️  Generar PDF", type="primary", key="btn_pdf"):
        with st.spinner("Renderizando los gráficos y armando el documento…"):
            try:
                bloques = []
                if 'asesores' in claves:
                    if mes_elegido:
                        # El histórico completo, no el filtrado: la comparación lo necesita.
                        bloques.append((f"Asesores · {mes_elegido} · {linea_ase}",
                                        figuras_asesores_mensual(
                                            df_raw[df_raw['conexion'] == linea_ase],
                                            linea_ase, mes_elegido, periodos_disponibles)))
                    else:
                        bloques.append((f"Asesores · Capacidad y Eficiencia · {linea_ase}",
                                        figuras_asesores(base_ase, linea_ase, periodos_disponibles)))
                if 'comercial' in claves:
                    bloques.append((f"Comercial · Embudo de Ventas · {linea_com}",
                                    figuras_comercial(base_com, linea_com, df_raw)))

                etiqueta_corta = ("asesores" if claves == ['asesores']
                                  else "comercial" if claves == ['comercial'] else "completo")
                if mes_elegido:
                    etiqueta_corta += "_" + mes_elegido.split(' ')[0].replace('-', '')
                periodo_txt = (f"Mes analizado: {mes_elegido}, comparado contra el mes anterior, "
                               "contra el promedio del resto y contra cada mes del histórico"
                               if mes_elegido else
                               f"Período analizado: {', '.join(periodos_sel) if periodos_sel else 'todo el histórico'}")
                pdf = construir_pdf(
                    bloques,
                    titulo=(f"Reporte de Mensajería · {mes_elegido}" if mes_elegido and
                            claves == ['asesores'] else
                            f"Reporte de Mensajería · {eleccion.split(' (')[0]}"),
                    subtitulo=f"{periodo_txt}. "
                              f"Jornada laboral de {HORARIO_TXT} hs: todos los tiempos de respuesta y "
                              "resolución están medidos en minutos de jornada, descontando noches, fines "
                              "de semana y feriados de Argentina. La unidad de conteo es la conversación "
                              "única, y en el bloque comercial, el contacto único.",
                    meta=f"BDI Consultora · generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}")
                st.session_state['pdf_bytes'] = pdf
                st.session_state['pdf_nombre'] = (
                    f"BDI_mensajeria_{etiqueta_corta}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf")
            except Exception as e:
                st.session_state.pop('pdf_bytes', None)
                st.error(f"No se pudo generar el PDF → {type(e).__name__}: {e}")
                st.caption("Si el error menciona `kaleido`, falta esa dependencia en requirements.txt "
                           "(`kaleido==0.2.1`), que es la que convierte los gráficos en imágenes.")

    if st.session_state.get('pdf_bytes'):
        st.success(f"Listo · {len(st.session_state['pdf_bytes'])/1024/1024:.1f} MB", icon="✅")
        st.download_button("⬇️  Descargar PDF", data=st.session_state['pdf_bytes'],
                           file_name=st.session_state.get('pdf_nombre', 'reporte.pdf'),
                           mime="application/pdf", type="primary", key="dl_pdf")
        st.caption("Queda disponible hasta que cambies los filtros y lo vuelvas a generar.")

    st.markdown("""
---
**Cómo está armado**

Cada gráfico lleva un título que dice qué pregunta responde y un párrafo corto que explica qué mide
y cómo leerlo, para que el reporte se entienda sin tener a alguien al lado explicándolo.

- **Solo Asesores** — capacidad instalada, volumen mensual, carga horaria, mapa de calor día/hora,
  reparto entre asesores, velocidad de respuesta, mix patrimonial de cada cartera, brokers,
  fricción por plataforma y clientes que más demandan.
- **Solo Comercial** — embudo de tres escalones, desglose de desenlaces, velocidad de respuesta a
  prospectos, ritmo diario de entrada, ventanas horarias sin cobertura y rendimiento por asesor.
- **Completo** — las dos, cada una arrancando en página nueva con su banda de título.
""")


# ---------------------------------------------------------
# API EN VIVO · prueba de conexión y verificación contra el Excel
# ---------------------------------------------------------
with tab_api:
    section_header(
        "API", "Lectura en Vivo desde Whaticket",
        subtitle="Esta solapa es independiente del resto: trae los datos por la API y los "
                 "compara contra las planillas. Nada de lo que pase acá afecta a las otras "
                 "solapas, que siguen leyendo Drive.")

    if not wk_token():
        st.warning(
            "**Falta el token.** Agregalo en Streamlit Cloud → Manage app → Settings → "
            "Secrets, en una línea aparte:\n\n```\nWHATICKET_TOKEN = \"tu-token-acá\"\n```\n\n"
            "El token se crea en Whaticket → Integraciones → Tokens. Nunca va al repo "
            "de GitHub.", icon="🔑")
    else:
        me, err_me = wk_me()
        if err_me:
            st.error(f"No se pudo validar el token → {err_me}")
        else:
            c1, c2 = st.columns([2, 3])
            with c1:
                st.success(f"Conectado como **{me.get('name', '—')}**"
                           + (f" · {me.get('company', {}).get('name')}"
                              if isinstance(me.get('company'), dict) else ""), icon="✅")
            permisos = me.get('permissions') or []
            with c2:
                falta = [p for p in ('tickets:viewAll', 'contacts:view', 'reports:view')
                         if permisos and p not in permisos]
                if falta:
                    st.error("Al token le faltan permisos: **" + "**, **".join(falta) +
                             "**. Sin `tickets:viewAll` la lista de chats vuelve siempre "
                             "vacía. Se ajustan en el perfil asociado al token, sin "
                             "necesidad de emitir otro.")
                elif permisos:
                    st.caption(f"Permisos del token: {len(permisos)} · los tres necesarios están.")

            with st.expander("Qué trae la API y qué no (leído de la especificación)"):
                st.markdown("""
| Dato | ¿Está en la API? | De dónde sale |
|---|---|---|
| Etiquetas por contacto (monto, broker, desenlace) | **Sí** | `GET /contacts` |
| Línea de WhatsApp y asesor de cada chat | **Sí** | `GET /tickets` |
| Cuándo escribió cada contacto | **Sí** | `GET /tickets` |
| Ausencias del equipo | **Sí** | `GET /reports/away-periods` |
| Totales oficiales del período | **Sí** | `GET /reports/conversations` |
| Tiempo de primera respuesta y de resolución | **No** | — |
| `conversationId` real | **No** | — |

Por eso esto alimenta el **análisis comercial**, que se calcula por contacto, etiqueta,
línea y fecha. La velocidad de respuesta y todo el bloque de asesores siguen saliendo
de las planillas de Drive.
""")

            st.markdown("###### Período a traer")
            hoy = datetime.now().date()
            cc1, cc2, cc3 = st.columns([1, 1, 1])
            with cc1:
                api_desde = st.date_input("Desde:", hoy - timedelta(days=30),
                                          key="api_desde", max_value=hoy)
            with cc2:
                api_hasta = st.date_input("Hasta:", hoy, key="api_hasta", max_value=hoy)
            with cc3:
                st.caption("")
                traer = st.button("🔌  Traer datos de la API", type="primary", **ANCHO)

            if api_desde > api_hasta:
                st.error("La fecha de inicio es posterior a la de fin.")
            elif (api_hasta - api_desde).days > 90:
                st.error("La API limita los reportes a 90 días. Acortá el período.")
            elif traer or st.session_state.get("api_ok"):
                st.session_state["api_ok"] = True
                conex, usrs, errs_cat = wk_catalogos()
                cont_df, errs_c = wk_contactos()
                tick_df, errs_t = wk_tickets(f"{api_desde}T00:00:00Z")
                for e in errs_cat + errs_c + errs_t:
                    st.error(e)

                if tick_df.empty:
                    st.warning("La API no devolvió ningún chat. La causa más común es que "
                               "al token le falte el permiso `tickets:viewAll`: sin él la "
                               "respuesta viene vacía siempre, sin dar error.")
                else:
                    api_df = wk_armar_df(tick_df, cont_df, conex, usrs)
                    api_df['createdAt_tmp'] = pd.to_datetime(api_df['createdAt'],
                                                             errors='coerce', utc=True)
                    en_rango = api_df[api_df['createdAt_tmp'].dt.date.between(
                        api_desde, api_hasta)]

                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Chats traídos", f"{len(tick_df):,}",
                              help="Todo lo que bajó la paginación, antes de recortar al período.")
                    m2.metric("Dentro del período", f"{len(en_rango):,}")
                    m3.metric("Contactos con etiquetas", f"{int((cont_df['tags'].fillna('') != '').sum()):,}"
                              if not cont_df.empty else "0")
                    m4.metric("Líneas detectadas", f"{en_rango['connection'].nunique()}")

                    st.markdown("###### Comparación contra las planillas de Drive")
                    st.caption("El mismo período, calculado por los dos caminos. Si los "
                               "números coinciden, la lectura por API es confiable.")
                    base_x = df_raw[pd.to_datetime(df_raw['createdAt_dt'], errors='coerce')
                                    .dt.date.between(api_desde, api_hasta)]
                    comp = pd.DataFrame([
                        {"Métrica": "Contactos únicos",
                         "Excel (Drive)": base_x['contactNumber'].nunique(),
                         "API (en vivo)": en_rango['contactNumber'].nunique()},
                        {"Métrica": "Conversaciones",
                         "Excel (Drive)": base_x[COL_ID].nunique(),
                         "API (en vivo)": en_rango['conversationId'].nunique()},
                        {"Métrica": "Líneas con actividad",
                         "Excel (Drive)": base_x['conexion'].nunique(),
                         "API (en vivo)": en_rango['connection'].nunique()},
                        {"Métrica": "Contactos con alguna etiqueta",
                         "Excel (Drive)": base_x[base_x['tags'].fillna('') != '']['contactNumber'].nunique(),
                         "API (en vivo)": en_rango[en_rango['tags'].fillna('') != '']['contactNumber'].nunique()},
                    ])
                    comp["Diferencia"] = comp["API (en vivo)"] - comp["Excel (Drive)"]
                    st.dataframe(comp, hide_index=True, **ANCHO)
                    st.caption(
                        "Las conversaciones **no tienen por qué coincidir**: el Excel cuenta "
                        "episodios de atención y la API cuenta chats, y un chat que se reabre "
                        "son varios episodios. Los contactos únicos sí deberían dar parecido, "
                        "y es el número que conviene mirar.")

                    st.markdown("###### Lo que llegó, tal cual")
                    vista = en_rango[['contactName', 'contactNumber', 'connection', 'user',
                                      'createdAt', 'status', 'tags']].copy()
                    vista['createdAt'] = pd.to_datetime(
                        vista['createdAt'], errors='coerce', utc=True).dt.strftime('%d/%m %H:%M')
                    st.dataframe(vista.rename(columns={
                        'contactName': 'Contacto', 'contactNumber': 'Número',
                        'connection': 'Línea', 'user': 'Asesor', 'createdAt': 'Abierto',
                        'status': 'Estado', 'tags': 'Etiquetas'}),
                        hide_index=True, **ANCHO)

                    st.markdown("###### Reporte oficial de Whaticket, para contrastar")
                    hrs = st.checkbox("Medir las duraciones solo en horario laboral",
                                      value=True, key="api_wh",
                                      help="Whaticket calcula sus propias duraciones en "
                                           "horario comercial. Sirve de control independiente "
                                           f"del motor de {HORARIO_TXT} del tablero.")
                    rep, err_r = wk_get("/reports/conversations", {
                        "dateFrom": str(api_desde), "dateTo": str(api_hasta),
                        "workingHours": "true" if hrs else "false"})
                    if err_r:
                        st.error(err_r)
                    elif rep:
                        r1, r2, r3 = st.columns(3)
                        cre = rep.get('created') or {}
                        res = rep.get('resolved') or {}
                        r1.metric("Conversaciones creadas", f"{cre.get('count', '—'):,}"
                                  if isinstance(cre.get('count'), int) else "—")
                        r2.metric("Resueltas en el período", f"{res.get('count', '—'):,}"
                                  if isinstance(res.get('count'), int) else "—")
                        r3.metric("Zona horaria", rep.get('timezone', '—'))
                        with st.expander("Respuesta completa del reporte"):
                            st.json(rep, expanded=False)

"""
╔══════════════════════════════════════════════════════════════════════╗
║          STARTCHECK IA — Sistema Inteligente de Alerta Temprana   ║
║             "Evalúa, diagnostica, crece."               ║
╚══════════════════════════════════════════════════════════════════════╝

Desarrollado como herramienta académica para el curso de
Administración Estratégica — UNSAAC / Universidad Peruana

Equipo Multidisciplinario:
  - Consultor Senior de Administración Estratégica
  - Especialista en Emprendimiento e Innovación
  - Analista de Riesgo Empresarial
  - Diseñador UX/UI
  - Desarrollador Full Stack Senior
  - Especialista en IA y Python/Streamlit

Tecnologías: Python · Streamlit · Pandas · Plotly · NumPy
IA: Anthropic Claude API (claude-sonnet-4-6)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
import requests
from datetime import datetime, date
import time

# ─────────────────────────────────────────────────────────────
# CONFIGURACIÓN GLOBAL DE PÁGINA
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="STARTCHECK IA",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# ESTILOS CSS PERSONALIZADOS
# ─────────────────────────────────────────────────────────────
CUSTOM_CSS = """
<style>
/* ── Fuentes ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ── Reset & Base ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a0f1e 0%, #111827 60%, #0d1b2a 100%) !important;
    border-right: 1px solid rgba(255,90,0,0.2);
}
[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}
[data-testid="stSidebar"] .stRadio label {
    font-size: 0.88rem;
    padding: 6px 0;
}

/* ── Header principal ── */
.main-header {
    background: linear-gradient(135deg, #0a0f1e 0%, #1a0a2e 50%, #0f1922 100%);
    border: 1px solid rgba(255,90,0,0.3);
    border-radius: 12px;
    padding: 28px 32px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.main-header::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -20%;
    width: 60%;
    height: 200%;
    background: radial-gradient(ellipse, rgba(255,90,0,0.08) 0%, transparent 70%);
    pointer-events: none;
}
.main-header h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    color: #ff5a00;
    margin: 0;
    letter-spacing: -0.5px;
}
.main-header .tagline {
    color: #94a3b8;
    font-size: 0.95rem;
    margin-top: 4px;
    font-style: italic;
}
.main-header .badge {
    display: inline-block;
    background: rgba(255,90,0,0.15);
    border: 1px solid rgba(255,90,0,0.4);
    color: #ff7a30;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 20px;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

/* ── KPI Cards ── */
.kpi-card {
    background: linear-gradient(145deg, #111827, #1a2234);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 20px 22px;
    text-align: center;
    transition: border-color 0.2s;
}
.kpi-card:hover { border-color: rgba(255,90,0,0.35); }
.kpi-card .kpi-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #f1f5f9;
    line-height: 1;
}
.kpi-card .kpi-label {
    font-size: 0.75rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 6px;
}
.kpi-card .kpi-delta {
    font-size: 0.82rem;
    margin-top: 8px;
    font-weight: 500;
}
.kpi-card .kpi-delta.up { color: #22c55e; }
.kpi-card .kpi-delta.down { color: #ef4444; }
.kpi-card .kpi-delta.neutral { color: #f59e0b; }

/* ── Section titles ── */
.section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: #f1f5f9;
    border-left: 3px solid #ff5a00;
    padding-left: 12px;
    margin: 24px 0 16px 0;
}

/* ── Alert boxes ── */
.alert-high {
    background: rgba(239,68,68,0.1);
    border: 1px solid rgba(239,68,68,0.4);
    border-radius: 8px;
    padding: 14px 18px;
    color: #fca5a5;
    font-size: 0.88rem;
}
.alert-medium {
    background: rgba(245,158,11,0.1);
    border: 1px solid rgba(245,158,11,0.4);
    border-radius: 8px;
    padding: 14px 18px;
    color: #fcd34d;
    font-size: 0.88rem;
}
.alert-low {
    background: rgba(34,197,94,0.1);
    border: 1px solid rgba(34,197,94,0.4);
    border-radius: 8px;
    padding: 14px 18px;
    color: #86efac;
    font-size: 0.88rem;
}

/* ── ISE Semaphore ── */
.semaphore-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    background: linear-gradient(145deg, #111827, #1a2234);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 28px;
}
.semaphore-score {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 4rem;
    font-weight: 800;
    line-height: 1;
}
.semaphore-label {
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 8px;
}

/* ── AI Output ── */
.ai-output {
    background: linear-gradient(145deg, #0d1b2a, #111827);
    border: 1px solid rgba(99,102,241,0.3);
    border-radius: 12px;
    padding: 24px 28px;
    color: #e2e8f0;
    font-size: 0.9rem;
    line-height: 1.75;
}
.ai-output h4 {
    color: #818cf8;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    margin: 18px 0 8px 0;
    text-transform: uppercase;
}
.ai-output h4:first-child { margin-top: 0; }

/* ── Tables ── */
.styled-table {
    font-size: 0.85rem;
}

/* ── Sidebar nav ── */
.nav-item-active {
    background: rgba(255,90,0,0.15) !important;
    border-radius: 6px;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0a0f1e; }
::-webkit-scrollbar-thumb { background: rgba(255,90,0,0.4); border-radius: 10px; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# DATOS DE EJEMPLO — YUNKA CHIFLES
# ─────────────────────────────────────────────────────────────
CASO_YUNKA = {
    "nombre": "Yunka Chifles",
    "sector": "Producción de Alimentos / Snacks Artesanales",
    "distrito": "Wanchaq",
    "provincia": "Cusco",
    "tiempo_operacion": 4,
    "num_trabajadores": 5,
    "num_socios": 2,
    "ventas_mensuales": [1800, 1950, 2100, 1700, 2400, 3200, 3800, 4200, 3500, 2800, 2200, 2600],
    "canales": {"Ferias": 65, "Redes Sociales": 18, "Tienda Física": 10, "Distribuidores": 7},
    "productos": {"Chifles Clásicos": 60, "Chifles Picantes": 20, "Chifles Dulces": 12, "Mix Snacks": 8},
    "meses_liquidez": 2,
    "marca_registrada": False,
    "registro_sanitario": True,
    "presencia_digital": True,
    "pagina_web": False,
    "ventas_fuera_region": False,
    "clientes_institucionales": False,
    "supermercados": False,
}

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]

SECTORES = [
    "Producción de Alimentos / Snacks Artesanales",
    "Artesanía y Textiles",
    "Agricultura y Agroindustria",
    "Gastronomía / Restauración",
    "Comercio Minorista",
    "Turismo y Servicios",
    "Confecciones y Moda",
    "Tecnología y Servicios Digitales",
    "Salud y Bienestar",
    "Otro",
]

DISTRITOS_CUSCO = [
    "Cusco", "Wanchaq", "San Jerónimo", "San Sebastián",
    "Santiago", "Poroy", "Saylla", "Ccorca",
    "Otro distrito", "Otra provincia",
]


# ─────────────────────────────────────────────────────────────
# ALGORITMO ISE — ÍNDICE DE SALUD EMPRENDEDORA
# ─────────────────────────────────────────────────────────────
def calcular_tendencia_ventas(ventas: list) -> dict:
    """
    Calcula la tendencia de ventas mediante regresión lineal simple.
    Retorna: pendiente, R², variación porcentual, clasificación.
    """
    if not ventas or len(ventas) < 2:
        return {"tendencia": "Sin datos", "variacion_pct": 0, "score": 50}

    x = np.arange(len(ventas))
    y = np.array(ventas, dtype=float)

    # Regresión lineal: y = mx + b
    m, b = np.polyfit(x, y, 1)
    y_pred = m * x + b
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0

    variacion = ((ventas[-1] - ventas[0]) / ventas[0]) * 100 if ventas[0] > 0 else 0
    promedio = np.mean(y)

    # Score de ventas (0-100): tendencia + estabilidad
    if m > 0 and variacion > 20:
        tendencia, score_base = "Crecimiento Sostenido ▲", 90
    elif m > 0 and variacion > 0:
        tendencia, score_base = "Crecimiento Leve ↗", 72
    elif abs(m) < promedio * 0.02:
        tendencia, score_base = "Estable →", 55
    elif m < 0 and variacion > -20:
        tendencia, score_base = "Caída Moderada ↘", 35
    else:
        tendencia, score_base = "Caída Crítica ▼", 15

    # Penalización por alta volatilidad
    cv = (np.std(y) / np.mean(y)) * 100 if np.mean(y) > 0 else 0
    volatility_penalty = min(cv * 0.3, 20)
    score = max(0, min(100, score_base - volatility_penalty))

    return {
        "tendencia": tendencia,
        "variacion_pct": round(variacion, 1),
        "pendiente": round(m, 2),
        "r2": round(r2, 3),
        "promedio_mensual": round(promedio, 2),
        "coef_variacion": round(cv, 1),
        "score": round(score, 1),
        "y_pred": y_pred.tolist(),
    }


def calcular_indice_dependencia(canales: dict) -> dict:
    """
    Índice de Dependencia Comercial (IDC).
    IDC = max(participación_canal) / 100
    Alerta si IDC > 0.70 (concentración >70% en un canal)
    """
    if not canales:
        return {"idc": 0, "canal_dominante": "N/A", "alerta": False, "score": 50}

    total = sum(canales.values())
    if total == 0:
        return {"idc": 0, "canal_dominante": "N/A", "alerta": False, "score": 50}

    normalized = {k: (v / total) * 100 for k, v in canales.items()}
    canal_max = max(normalized, key=normalized.get)
    idc = normalized[canal_max] / 100

    alerta = idc > 0.70

    # Score de canales (0-100): penaliza concentración
    if idc <= 0.40:
        score = 95
    elif idc <= 0.55:
        score = 78
    elif idc <= 0.70:
        score = 58
    elif idc <= 0.85:
        score = 35
    else:
        score = 15

    return {
        "idc": round(idc, 3),
        "canal_dominante": canal_max,
        "participacion_max": round(normalized[canal_max], 1),
        "alerta": alerta,
        "score": score,
        "distribucion_normalizada": normalized,
    }


def calcular_indice_diversificacion(productos: dict) -> dict:
    """
    Índice de Diversificación (ID) basado en el Índice de Herfindahl-Hirschman (HHI).
    HHI = Σ(participación_i / 100)²
    ID = 1 - HHI  →  valores altos = mayor diversificación
    """
    if not productos or len(productos) == 0:
        return {"hhi": 1, "id": 0, "producto_dominante": "N/A", "alerta": True, "score": 20}

    total = sum(productos.values())
    if total == 0:
        return {"hhi": 1, "id": 0, "producto_dominante": "N/A", "alerta": True, "score": 20}

    shares = [(v / total) for v in productos.values()]
    hhi = sum(s ** 2 for s in shares)
    id_score = 1 - hhi  # 0 = monopolio de producto, ~1 = muy diversificado

    producto_max = max(productos, key=productos.get)
    participacion_max = (productos[producto_max] / total) * 100
    alerta = participacion_max > 70

    # Score de diversificación (0-100)
    if id_score >= 0.70:
        score = 92
    elif id_score >= 0.50:
        score = 75
    elif id_score >= 0.35:
        score = 55
    elif id_score >= 0.20:
        score = 35
    else:
        score = 18

    return {
        "hhi": round(hhi, 4),
        "id": round(id_score, 4),
        "id_pct": round(id_score * 100, 1),
        "producto_dominante": producto_max,
        "participacion_max": round(participacion_max, 1),
        "alerta": alerta,
        "score": score,
        "num_productos": len(productos),
    }


def calcular_score_liquidez(meses: int) -> dict:
    """
    Evalúa la liquidez operativa en función de los meses de reserva.
    """
    if meses >= 6:
        nivel, score, color = "Bajo Riesgo", 95, "#22c55e"
    elif meses >= 3:
        nivel, score, color = "Riesgo Moderado", 65, "#f59e0b"
    elif meses >= 1:
        nivel, score, color = "Riesgo Medio", 40, "#f97316"
    else:
        nivel, score, color = "Riesgo Alto", 15, "#ef4444"

    return {"meses": meses, "nivel": nivel, "score": score, "color": color}


def calcular_score_crecimiento(datos_crecimiento: dict) -> dict:
    """
    Evalúa la capacidad de crecimiento según activos estratégicos.
    Cada indicador tiene un peso diferenciado.
    """
    pesos = {
        "marca_registrada": 20,
        "registro_sanitario": 18,
        "presencia_digital": 16,
        "pagina_web": 12,
        "ventas_fuera_region": 15,
        "clientes_institucionales": 12,
        "supermercados": 7,
    }
    score = 0
    for k, peso in pesos.items():
        if datos_crecimiento.get(k, False):
            score += peso

    if score >= 75:
        nivel = "Alto Potencial"
    elif score >= 50:
        nivel = "Potencial Moderado"
    elif score >= 25:
        nivel = "Potencial Bajo"
    else:
        nivel = "Sin Activos Estratégicos"

    return {"score": score, "nivel": nivel, "max": 100}


def calcular_ise(
    score_ventas: float,
    score_canales: float,
    score_diversificacion: float,
    score_liquidez: float,
    score_clientes: float,
) -> dict:
    """
    ╔══════════════════════════════════════════════════════════════╗
    ║  ÍNDICE DE SALUD EMPRENDEDORA (ISE)                         ║
    ║                                                              ║
    ║  ISE = 0.30·V + 0.20·D + 0.20·L + 0.15·C + 0.15·Ca        ║
    ║                                                              ║
    ║  V  = Score Ventas (tendencia y estabilidad)       30%      ║
    ║  D  = Score Diversificación (HHI)                  20%      ║
    ║  L  = Score Liquidez (reserva operativa)           20%      ║
    ║  C  = Score Clientes/Crecimiento (activos)        15%       ║
    ║  Ca = Score Canales de Venta (IDC)                15%       ║
    ║                                                              ║
    ║  0–40   = Riesgo Alto    🔴                                  ║
    ║  41–70  = Riesgo Medio   🟡                                  ║
    ║  71–100 = Saludable      🟢                                  ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    pesos = {
        "ventas": 0.30,
        "diversificacion": 0.20,
        "liquidez": 0.20,
        "clientes": 0.15,
        "canales": 0.15,
    }

    ise = (
        score_ventas * pesos["ventas"]
        + score_diversificacion * pesos["diversificacion"]
        + score_liquidez * pesos["liquidez"]
        + score_clientes * pesos["clientes"]
        + score_canales * pesos["canales"]
    )
    ise = round(min(100, max(0, ise)), 1)

    if ise <= 40:
        nivel = "RIESGO ALTO"
        color = "#ef4444"
        emoji = "🔴"
        descripcion = "El emprendimiento presenta vulnerabilidades críticas que requieren acción inmediata."
    elif ise <= 70:
        nivel = "RIESGO MEDIO"
        color = "#f59e0b"
        emoji = "🟡"
        descripcion = "El emprendimiento es viable pero presenta factores de riesgo que deben gestionarse."
    else:
        nivel = "SALUDABLE"
        color = "#22c55e"
        emoji = "🟢"
        descripcion = "El emprendimiento muestra indicadores saludables con potencial de crecimiento."

    return {
        "ise": ise,
        "nivel": nivel,
        "color": color,
        "emoji": emoji,
        "descripcion": descripcion,
        "desglose": {
            "Ventas (30%)": round(score_ventas * pesos["ventas"], 1),
            "Diversificación (20%)": round(score_diversificacion * pesos["diversificacion"], 1),
            "Liquidez (20%)": round(score_liquidez * pesos["liquidez"], 1),
            "Clientes/Crecimiento (15%)": round(score_clientes * pesos["clientes"], 1),
            "Canales (15%)": round(score_canales * pesos["canales"], 1),
        },
    }


# ─────────────────────────────────────────────────────────────
# MÓDULO IA — DIAGNÓSTICO CON ANTHROPIC API
# ─────────────────────────────────────────────────────────────
def generar_diagnostico_ia(datos_emprendimiento: dict, resultados: dict) -> str:
    """
    Genera un diagnóstico estratégico adaptado a cualquier tipo de empresa/emprendimiento.
    Usa la API de Anthropic Claude si hay API key configurada, o un diagnóstico
    inteligente automático adaptado al sector del negocio.
    """
    ise_info = resultados["ise"]
    ventas_info = resultados["ventas"]
    canales_info = resultados["canales"]
    div_info = resultados["diversificacion"]
    liq_info = resultados["liquidez"]
    crec_info = resultados["crecimiento"]

    nombre = datos_emprendimiento.get("nombre", "el negocio")
    sector = datos_emprendimiento.get("sector", "N/A")
    distrito = datos_emprendimiento.get("distrito", "N/A")
    provincia = datos_emprendimiento.get("provincia", "Cusco")
    tiempo = datos_emprendimiento.get("tiempo_operacion", 0)
    trabajadores = datos_emprendimiento.get("num_trabajadores", 0)
    socios = datos_emprendimiento.get("num_socios", 0)
    marca = datos_emprendimiento.get("marca_registrada", False)
    sanitario = datos_emprendimiento.get("registro_sanitario", False)
    digital = datos_emprendimiento.get("presencia_digital", False)
    web = datos_emprendimiento.get("pagina_web", False)
    fuera_region = datos_emprendimiento.get("ventas_fuera_region", False)
    institucional = datos_emprendimiento.get("clientes_institucionales", False)
    supermercados = datos_emprendimiento.get("supermercados", False)

    ise_val = ise_info["ise"]
    nivel_ise = ise_info["nivel"]
    tendencia = ventas_info["tendencia"]
    variacion = ventas_info["variacion_pct"]
    promedio = ventas_info["promedio_mensual"]
    canal_dom = canales_info.get("canal_dominante", "N/A")
    canal_pct = canales_info.get("participacion_max", 0)
    alerta_canal = canales_info.get("alerta", False)
    id_pct = div_info.get("id_pct", 0)
    producto_dom = div_info.get("producto_dominante", "N/A")
    meses_liq = liq_info.get("meses", 0)
    nivel_liq = liq_info.get("nivel", "N/A")
    score_crec = crec_info.get("score", 0)
    nivel_crec = crec_info.get("nivel", "N/A")

    prompt = f"""Eres un consultor estratégico experto en empresas y emprendimientos peruanos de todo tipo: 
cafeterías, restaurantes, tiendas de ropa, servicios profesionales, tecnología, salud, turismo, 
manufactura, comercio minorista, agricultura, artesanía, entre otros.

Analiza el siguiente negocio y genera un diagnóstico estratégico COMPLETAMENTE PERSONALIZADO según su sector real:

DATOS DEL NEGOCIO:
- Nombre: {nombre}
- Sector/Rubro: {sector}
- Ubicación: {distrito}, {provincia}
- Años de operación: {tiempo}
- Número de trabajadores: {trabajadores}
- Número de socios: {socios}

INDICADORES CALCULADOS:
- ISE (Índice de Salud Empresarial): {ise_val}/100 — {nivel_ise}
- Tendencia de ingresos: {tendencia} (variación: {variacion}%)
- Promedio mensual de ingresos: S/ {promedio:,.0f}
- Canal dominante de ventas: {canal_dom} ({canal_pct}%)
- Alerta de dependencia comercial: {"SÍ — CRÍTICO" if alerta_canal else "NO"}
- Índice de Diversificación de productos/servicios: {id_pct}%
- Producto/servicio dominante: {producto_dom} ({div_info.get("participacion_max", 0)}%)
- Reserva de liquidez: {meses_liq} meses — {nivel_liq}
- Capacidad de crecimiento: {score_crec}/100 — {nivel_crec}
- Marca registrada: {"Sí" if marca else "No"}
- Registro sanitario: {"Sí" if sanitario else "No"}
- Presencia digital (redes sociales): {"Sí" if digital else "No"}
- Página web propia: {"Sí" if web else "No"}
- Ventas fuera de la región: {"Sí" if fuera_region else "No"}
- Clientes institucionales (empresas/municipios): {"Sí" if institucional else "No"}
- Vende en supermercados/cadenas: {"Sí" if supermercados else "No"}

INSTRUCCIONES CRÍTICAS:
1. El diagnóstico debe ser 100% específico para el SECTOR "{sector}" — NO uses ejemplos genéricos de ferias, artesanías o snacks si el negocio es una cafetería, empresa de servicios, tienda de ropa u otro rubro diferente.
2. Las oportunidades y recomendaciones deben ser REALISTAS para ese tipo de negocio en el contexto peruano.
3. Adapta el lenguaje: una empresa de tecnología tiene estrategias distintas a un restaurante o una tienda de ropa.
4. Usa datos concretos del análisis, no generalidades.

Genera el diagnóstico en ESPAÑOL con exactamente estas secciones en HTML:

<h4>📊 DIAGNÓSTICO ESTRATÉGICO</h4>
[2-3 párrafos específicos para {sector}, mencionando el ISE y la situación real del negocio]

<h4>⚠️ PRINCIPALES RIESGOS IDENTIFICADOS</h4>
[3-5 riesgos concretos y específicos para este tipo de negocio, ordenados por criticidad]

<h4>🚀 OPORTUNIDADES DE CRECIMIENTO</h4>
[3-4 oportunidades reales y alcanzables para {sector} en el contexto de {provincia}, Perú]

<h4>💡 RECOMENDACIONES ESTRATÉGICAS</h4>
[4-6 recomendaciones accionables y priorizadas, específicas para {sector}]

<h4>📋 PLAN DE ACCIÓN — PRÓXIMOS 90 DÍAS</h4>
[3 fases: Semanas 1-4 (Estabilización), Semanas 5-8 (Expansión), Semanas 9-12 (Consolidación). Cada fase con 2-3 acciones concretas para {sector}]

Usa lenguaje profesional pero accesible. No uses asteriscos ni markdown, solo las etiquetas HTML <h4> y <p> indicadas."""

    # ── Intentar con Anthropic Claude API ──
    api_key = st.session_state.get("api_key", "")
    if api_key and api_key.startswith("sk-ant-"):
        try:
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                },
                json={
                    "model": "claude-sonnet-4-6",
                    "max_tokens": 1500,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=30,
            )
            data = response.json()
            if "content" in data and data["content"]:
                return data["content"][0]["text"]
        except Exception:
            pass

    # ── Intentar con OpenAI si hay clave sk- ──
    if api_key and api_key.startswith("sk-") and not api_key.startswith("sk-ant-"):
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
                json={"model": "gpt-3.5-turbo", "max_tokens": 1500, "messages": [{"role": "user", "content": prompt}]},
                timeout=30,
            )
            data = response.json()
            if "choices" in data:
                return data["choices"][0]["message"]["content"]
        except Exception:
            pass

    # ── Diagnóstico automático inteligente adaptado al sector ──

    # Clasificación del tipo de negocio
    sector_lower = sector.lower()
    if any(x in sector_lower for x in ["cafet", "restaur", "gastro", "pastel", "panad", "comida", "food"]):
        tipo = "gastronomia"
    elif any(x in sector_lower for x in ["turism", "hotel", "hosped", "agencia", "tour"]):
        tipo = "turismo"
    elif any(x in sector_lower for x in ["ropa", "confec", "moda", "textil", "boutique"]):
        tipo = "moda"
    elif any(x in sector_lower for x in ["tecnolog", "digital", "software", "sistema", "web", "app"]):
        tipo = "tecnologia"
    elif any(x in sector_lower for x in ["salud", "medic", "farmac", "bienestar", "fisio", "dental"]):
        tipo = "salud"
    elif any(x in sector_lower for x in ["artesan", "manualid", "tejido", "cerámic"]):
        tipo = "artesania"
    elif any(x in sector_lower for x in ["agro", "agricultur", "cultiv", "granja", "pecuar"]):
        tipo = "agro"
    elif any(x in sector_lower for x in ["comercio", "tienda", "bodega", "minimarket", "retail", "abarrote"]):
        tipo = "comercio"
    elif any(x in sector_lower for x in ["servicio", "consultor", "asesor", "contab", "legal", "educac"]):
        tipo = "servicios"
    elif any(x in sector_lower for x in ["aliment", "snack", "bebida", "producción"]):
        tipo = "alimentos"
    else:
        tipo = "general"

    # Textos específicos por tipo de negocio
    contexto = {
        "gastronomia": {
            "descripcion": "negocio gastronómico",
            "oportunidades": [
                ("🌟 <strong>Delivery y aplicaciones de pedidos:</strong>", f"Plataformas como Rappi, PedidosYa o WhatsApp Business permiten ampliar el alcance sin inversión en infraestructura. Un negocio gastronómico en {provincia} puede incrementar sus ventas hasta un 35% incorporando pedidos a domicilio con radio de entrega de 3-5 km."),
                ("🌟 <strong>Menús ejecutivos y catering corporativo:</strong>", f"Empresas, instituciones públicas y colegios en {provincia} contratan servicios de alimentación de manera regular. Un contrato de catering mensual puede representar ingresos fijos de S/ 3,000 a S/ 15,000 según escala."),
                ("🌟 <strong>Diferenciación con identidad local:</strong>", f"Los negocios gastronómicos que incorporan insumos y recetas de la región generan mayor valor percibido. En {provincia}, la gastronomía con identidad cusqueña tiene alta demanda tanto de residentes como de visitantes."),
                ("🌟 <strong>Fidelización con programa de puntos:</strong>", "Implementar un sistema simple de tarjetas de fidelización o acumulación de puntos por WhatsApp aumenta la frecuencia de visita de clientes habituales en promedio un 25%."),
            ],
            "recomendaciones": [
                ("Ampliar canales de venta con delivery (prioridad alta)", f"Registrarse en al menos una plataforma de delivery o activar pedidos por WhatsApp Business en los próximos 15 días. Definir radio de entrega y horarios claros."),
                ("Controlar costos de materia prima (prioridad alta)", "Implementar un registro diario de mermas, porciones y compras. El control de food cost debe mantenerse entre 28-35% del precio de venta para garantizar rentabilidad."),
                ("Crear menú estratégico con productos estrella (prioridad media)", f"Identificar los 3-5 productos de mayor margen y rotación, potenciarlos visualmente en la carta y en redes sociales. Eliminar o reformular los de baja rentabilidad."),
                ("Establecer horarios y días de mayor demanda (prioridad media)", "Analizar los registros de ventas por hora y día para concentrar esfuerzos de marketing y personal en los momentos pico, reduciendo costos en horarios de baja afluencia."),
                ("Desarrollar presencia en redes sociales (prioridad media)", "Publicar contenido de valor 3 veces por semana: proceso de preparación, ingredientes locales, reseñas de clientes. Instagram y TikTok tienen alto alcance orgánico para negocios gastronómicos."),
                ("Gestión financiera con separación de cuentas (prioridad alta)", "Separar las cuentas del negocio de las personales. Registrar cada ingreso y gasto diariamente para calcular el punto de equilibrio real y tomar decisiones basadas en datos."),
            ],
            "plan": {
                "fase1": ["Activar pedidos por WhatsApp Business y definir carta de delivery con precios y fotos", "Implementar libro de registro diario de ventas, gastos e ingredientes usados", "Fotografiar los 5 platos estrella profesionalmente para redes sociales"],
                "fase2": ["Contactar a 5 empresas o instituciones cercanas para ofrecer servicio de catering o menú ejecutivo", "Lanzar promoción de fidelización (tarjeta de puntos o descuento en 10ma visita)", "Publicar contenido en Instagram/TikTok 3 veces por semana con proceso de preparación"],
                "fase3": ["Evaluar rentabilidad por producto y eliminar los de bajo margen", "Revisar contratos de proveedores y negociar mejores precios por volumen", f"Volver a calcular el ISE en STARTCHECK IA para medir el progreso de {nombre}"],
            },
        },
        "turismo": {
            "descripcion": "empresa turística",
            "oportunidades": [
                ("🌟 <strong>Alianzas con plataformas internacionales:</strong>", "Booking.com, Airbnb Experiences, GetYourGuide y Viator permiten llegar a turistas internacionales sin intermediarios. Registrar los servicios en al menos 2 plataformas puede incrementar reservas en un 40-60%."),
                ("🌟 <strong>Turismo vivencial y experiencial:</strong>", f"El mercado global valora experiencias auténticas sobre productos masivos. En {provincia}, los tours con comunidades locales, gastronomía y cultura tienen tarifas premium de hasta 3 veces el tour estándar."),
                ("🌟 <strong>Paquetes corporativos y grupos:</strong>", "Empresas de Lima y del extranjero contratan viajes de incentivo y team building. Un paquete grupal de 15-20 personas puede representar ingresos equivalentes a 30 ventas individuales."),
                ("🌟 <strong>Temporada baja con turismo nacional:</strong>", "Desarrollar paquetes especiales para el mercado nacional (Lima, Arequipa, Puno) durante temporada baja, con precios accesibles y enfoque en fines de semana largos y feriados."),
            ],
            "recomendaciones": [
                ("Registrarse en plataformas de reservas internacionales (prioridad alta)", "Crear perfil verificado en TripAdvisor, GetYourGuide o Viator con fotos profesionales, descripción en inglés y español, y política clara de cancelación."),
                ("Desarrollar estrategia de reviews y reputación online (prioridad alta)", "Solicitar activamente reseñas a clientes satisfechos. Un incremento de 0.5 puntos en TripAdvisor puede aumentar reservas hasta en un 25%."),
                ("Crear paquetes diferenciados por segmento (prioridad media)", "Diseñar al menos 3 tipos de paquete: económico (mochileros), estándar (turista independiente) y premium (viajero de lujo). Cada uno con propuesta de valor clara."),
                ("Establecer alianzas con hoteles y restaurantes locales (prioridad media)", "Desarrollar red de socios locales para ofrecer paquetes completos. Las comisiones cruzadas benefician a todos y aumentan el ticket promedio del cliente."),
                ("Capacitación en idiomas y atención al turista extranjero (prioridad media)", "Invertir en capacitación básica en inglés para el equipo de guías. El turista angloparlante tiene mayor gasto promedio y frecuencia de recomendación."),
                ("Gestión financiera con planificación de temporadas (prioridad alta)", "Crear un presupuesto anual considerando los meses de alta y baja temporada. Destinar un 20-25% de los ingresos de temporada alta al fondo de reserva para temporada baja."),
            ],
            "plan": {
                "fase1": ["Crear o actualizar perfil en TripAdvisor y una plataforma de reservas internacional", "Fotografiar profesionalmente los tours y servicios principales", "Implementar sistema de seguimiento post-servicio para solicitar reseñas"],
                "fase2": ["Lanzar 2-3 paquetes diferenciados (básico, estándar, premium) con precios y descripción clara", "Contactar a 5 hoteles de la zona para establecer alianzas de referidos", "Desarrollar material de ventas en inglés y español (díptico digital o PDF)"],
                "fase3": ["Evaluar resultados de plataformas digitales y ajustar precios según demanda", "Iniciar contacto con operadores de Lima para distribución de paquetes", f"Volver a calcular el ISE en STARTCHECK IA para medir el avance de {nombre}"],
            },
        },
        "moda": {
            "descripcion": "negocio de moda y confecciones",
            "oportunidades": [
                ("🌟 <strong>Venta en marketplaces digitales:</strong>", "Mercado Libre, Shopee y Facebook Marketplace tienen millones de compradores activos en Perú. Un negocio de moda bien posicionado puede duplicar sus ventas con costo de publicidad mínimo."),
                ("🌟 <strong>Moda con identidad cultural:</strong>", f"Los textiles y diseños con identidad cusqueña tienen alta demanda en Lima y en el mercado internacional. Desarrollar una línea de fusión contemporánea-andina puede abrir mercados premium."),
                ("🌟 <strong>Servicio de personalización y tallas especiales:</strong>", "El mercado de tallas especiales y prendas personalizadas tiene baja oferta y alta demanda. Ofrecer este servicio diferencia al negocio y permite mayor margen de ganancia."),
                ("🌟 <strong>Alianzas con influencers locales:</strong>", f"Microinfluencers de {provincia} con 5,000-50,000 seguidores tienen mayor credibilidad y costo accesible. Una colaboración mensual puede generar visibilidad equivalente a S/ 2,000-5,000 en publicidad pagada."),
            ],
            "recomendaciones": [
                ("Activar tienda en redes sociales (prioridad alta)", "Configurar Instagram Shopping y Facebook Shop para vender directamente desde las redes. Publicar mínimo 5 veces por semana con fotos de calidad y precios visibles."),
                ("Implementar sistema de tallas y guía de medidas (prioridad alta)", "Crear una guía de tallas clara y accesible reduce las devoluciones hasta en un 60% y aumenta la confianza del cliente para comprar sin probarse la prenda."),
                ("Desarrollar colecciones por temporada y fecha especial (prioridad media)", "Planificar colecciones para Navidad, San Valentín, Día de la Madre y festividades locales. La anticipación de 30-45 días permite preparar stock y marketing."),
                ("Controlar inventario con método FIFO (prioridad media)", "Implementar rotación de inventario para evitar mercadería obsoleta. Las prendas sin rotación por más de 60 días deben ofrecerse con descuento para liberar capital."),
                ("Crear programa de clientas VIP (prioridad media)", "Identificar a las 20 mejores clientas y ofrecerles acceso anticipado a colecciones, descuentos exclusivos y atención personalizada. El 20% de clientes genera el 80% de ingresos."),
                ("Reducir dependencia de un solo canal (prioridad alta)", f"Si el {canal_pct}% de ventas proviene de {canal_dom}, diversificar urgentemente hacia ventas online y atención a pedidos por WhatsApp."),
            ],
            "plan": {
                "fase1": ["Activar Instagram Shopping y fotografiar todo el inventario actual con fondo neutro y precio visible", "Crear lista de clientes frecuentes y notificarles por WhatsApp sobre novedades y promociones", "Implementar cuadro de control de inventario por modelo, talla y color"],
                "fase2": ["Publicar en Mercado Libre o Facebook Marketplace los 10 modelos de mayor rotación", "Contactar a 3 microinfluencers locales para colaboración por canje o comisión por venta", "Desarrollar colección temática para la próxima fecha especial del calendario"],
                "fase3": ["Evaluar ventas por canal y concentrar esfuerzos en los 2 más rentables", "Liquidar con descuento las prendas de baja rotación y reinvertir en los modelos estrella", f"Volver a calcular el ISE en STARTCHECK IA para medir el progreso de {nombre}"],
            },
        },
        "tecnologia": {
            "descripcion": "empresa tecnológica",
            "oportunidades": [
                ("🌟 <strong>Contratos de mantenimiento y soporte mensual:</strong>", "Los ingresos recurrentes (MRR) son la base de la estabilidad financiera en tecnología. Convertir proyectos puntuales en contratos de soporte mensual garantiza ingresos predecibles."),
                ("🌟 <strong>Servicios para el sector público y municipios:</strong>", f"Los gobiernos locales y regionales de {provincia} tienen presupuesto para digitalización. Participar en procesos de contratación pública (SEACE) puede abrir contratos de S/ 30,000 a S/ 200,000."),
                ("🌟 <strong>Capacitación y consultoría digital a MYPES:</strong>", "Miles de pequeños negocios en Perú necesitan asesoría en transformación digital. Ofrecer talleres presenciales o virtuales es un canal de ingresos complementario con alto margen."),
                ("🌟 <strong>Desarrollo de productos SaaS para nichos locales:</strong>", "Identificar un problema específico de un sector (restaurantes, hoteles, clínicas) y desarrollar una solución software con modelo de suscripción mensual, escalable a todo el Perú."),
            ],
            "recomendaciones": [
                ("Convertir proyectos en contratos de soporte recurrente (prioridad alta)", "Proponer a cada cliente activo un contrato de mantenimiento mensual. Incluso S/ 300-500/mes por cliente genera ingresos base que cubren costos fijos."),
                ("Documentar procesos y crear portafolio de casos de éxito (prioridad alta)", "Documentar los 3-5 proyectos más exitosos con resultados medibles. Un portafolio sólido reduce el ciclo de ventas en un 40%."),
                ("Especialización en un nicho de mercado (prioridad media)", "Ser el referente tecnológico de un sector específico (turismo, salud, educación) es más rentable que ser generalista. La especialización permite cobrar tarifas premium."),
                ("Registro en plataformas de freelance internacionales (prioridad media)", "Plataformas como Upwork o Toptal permiten acceder a clientes internacionales que pagan en dólares, multiplicando el ingreso real por el tipo de cambio favorable."),
                ("Implementar CRM para seguimiento de prospectos (prioridad media)", "Usar una herramienta gratuita como HubSpot CRM para registrar todos los contactos comerciales, propuestas enviadas y seguimiento. La tasa de cierre promedio mejora un 30% con seguimiento sistemático."),
                ("Proteger la propiedad intelectual del código desarrollado (prioridad media)", "Registrar los desarrollos propios en INDECOPI como obras de software. Esto protege el negocio y aumenta el valor de la empresa ante potenciales inversores."),
            ],
            "plan": {
                "fase1": ["Listar todos los clientes activos y proponer un contrato de soporte/mantenimiento mensual a cada uno", "Crear portafolio digital con 3-5 casos de éxito documentados con resultados medibles", "Registrar el negocio en LinkedIn Business y optimizar perfil para atraer clientes corporativos"],
                "fase2": ["Participar en al menos 1 convocatoria pública del SEACE relacionada al sector tecnológico", "Lanzar servicio de capacitación digital para MYPES: taller presencial de 4 horas a S/ 150-200 por participante", "Desarrollar propuesta de mantenimiento estándar con 3 niveles de servicio y precios claros"],
                "fase3": ["Evaluar los ingresos recurrentes generados y proyectar crecimiento a 6 meses", "Explorar alianzas con otras empresas tecnológicas para complementar servicios", f"Volver a calcular el ISE en STARTCHECK IA para medir el avance de {nombre}"],
            },
        },
        "salud": {
            "descripcion": "negocio de salud y bienestar",
            "oportunidades": [
                ("🌟 <strong>Convenios con empresas y seguros médicos:</strong>", "Las empresas están obligadas a garantizar salud ocupacional para sus trabajadores. Un convenio con 3-5 empresas medianas puede generar ingresos fijos mensuales significativos."),
                ("🌟 <strong>Telemedicina y consultas virtuales:</strong>", "Las consultas por videollamada tienen menor costo operativo y mayor cobertura geográfica. Un servicio de teleconsulta permite atender pacientes de toda la región sin limitaciones físicas."),
                ("🌟 <strong>Programas de salud preventiva:</strong>", "Talleres de nutrición, manejo del estrés, salud mental o chequeos preventivos tienen alta demanda post-pandemia. Un programa mensual puede generar ingresos recurrentes y fidelizar pacientes."),
                ("🌟 <strong>Marketing de contenidos en salud:</strong>", "Publicar contenido educativo en redes sociales (tips de salud, mitos y verdades) posiciona al profesional como autoridad y genera consultas orgánicas sin publicidad pagada."),
            ],
            "recomendaciones": [
                ("Implementar sistema de citas y recordatorios automáticos (prioridad alta)", "Usar WhatsApp Business o una app de citas para reducir las ausencias (no-shows). Los recordatorios automáticos 24h antes reducen las cancelaciones hasta un 50%."),
                ("Desarrollar paquetes de atención preventiva (prioridad alta)", "Ofrecer paquetes de chequeo completo o seguimiento mensual con precio fijo. Los ingresos recurrentes estabilizan el flujo de caja."),
                ("Gestionar reputación online activamente (prioridad media)", "Solicitar reseñas en Google Maps a cada paciente satisfecho. Los negocios de salud con más de 50 reseñas positivas reciben 3 veces más consultas."),
                ("Establecer protocolos de referidos entre profesionales (prioridad media)", "Crear red de derivación con médicos, nutricionistas y otros especialistas. Los referidos entre profesionales de salud generan clientes de alta confianza y fidelidad."),
                ("Implementar historia clínica digital (prioridad media)", "Pasar de registros en papel a sistema digital gratuito (como OpenEMR o Doctoralia). Mejora la atención, reduce errores y permite análisis de patrones de pacientes."),
                ("Cumplimiento regulatorio como ventaja competitiva (prioridad alta)", "Asegurarse de tener todos los registros y habilitaciones al día (SUSALUD, DIGEMID según corresponda). El cumplimiento regulatorio es un diferenciador en salud."),
            ],
            "plan": {
                "fase1": ["Activar WhatsApp Business con respuestas automáticas, horario de atención y sistema de citas", "Solicitar reseñas en Google Maps a los 20 pacientes más frecuentes", "Revisar y actualizar todos los registros y habilitaciones regulatorias"],
                "fase2": ["Diseñar 2-3 paquetes de atención preventiva con precio fijo y comunicarlos a pacientes actuales", "Publicar 3 contenidos educativos por semana en redes sociales relacionados al área de especialidad", "Contactar a 5 empresas de la zona para proponer convenios de salud ocupacional"],
                "fase3": ["Evaluar ingresos por tipo de servicio e identificar cuáles tienen mayor margen y demanda", "Implementar sistema básico de historia clínica digital", f"Volver a calcular el ISE en STARTCHECK IA para medir el avance de {nombre}"],
            },
        },
        "comercio": {
            "descripcion": "negocio de comercio minorista",
            "oportunidades": [
                ("🌟 <strong>Venta por catálogo digital en WhatsApp:</strong>", "Crear un catálogo de productos con fotos y precios en PDF o usando el catálogo de WhatsApp Business permite atender pedidos 24/7 sin costo de plataforma."),
                ("🌟 <strong>Alianzas con distribuidores exclusivos:</strong>", "Negociar la distribución exclusiva de una marca o producto en la zona genera barrera de entrada y márgenes superiores al promedio."),
                ("🌟 <strong>Programa de ventas por mayor a negocios locales:</strong>", "Identificar bodegas, minimarkets y negocios que compran los mismos productos y ofrecerles precio mayorista. Una red de 10-15 compradores mayoristas puede triplicar el volumen de ventas."),
                ("🌟 <strong>Línea de productos propios o marca blanca:</strong>", "Desarrollar una línea de productos con marca propia (selección y empaque propio) genera mayor margen y fideliza al cliente con la tienda, no con el proveedor."),
            ],
            "recomendaciones": [
                ("Implementar control de inventario digital (prioridad alta)", "Usar una app gratuita como Poster POS o una hoja Excel para controlar stock. Los negocios sin control de inventario pierden entre 10-20% de utilidades por robo hormiga y ruptura de stock."),
                ("Activar catálogo digital y ventas por WhatsApp (prioridad alta)", "Fotografiar los 30 productos de mayor rotación y crear catálogo en WhatsApp Business. Publicar en estados de WhatsApp las ofertas del día."),
                ("Negociar mejores condiciones con proveedores (prioridad media)", "Consolidar compras con menos proveedores para obtener mejores precios, crédito y exclusividad. Un 5% de descuento en compras puede representar S/ 500-2,000 mensuales adicionales."),
                ("Desarrollar productos o combos propios (prioridad media)", "Crear combos o canastas con productos complementarios aumenta el ticket promedio de compra. Ejemplo: kit de limpieza, canasta navideña, combo desayuno."),
                ("Fidelización con clientes frecuentes (prioridad media)", "Implementar tarjeta de puntos o descuento por acumulación de compras. Los clientes fidelizados compran 3 veces más que los ocasionales."),
                ("Gestión de flujo de caja semanal (prioridad alta)", "Llevar registro semanal de ingresos, gastos y cuentas por pagar. Anticipar necesidades de caja con 2-3 semanas de anticipación evita crisis de liquidez."),
            ],
            "plan": {
                "fase1": ["Fotografiar los 30 productos estrella y crear catálogo en WhatsApp Business", "Implementar hoja de control de inventario con stock mínimo y punto de reorden", "Negociar con los 3 proveedores principales mejores precios o plazos de pago"],
                "fase2": ["Lanzar programa de fidelización simple (sello o puntos por compra)", "Contactar a 10 negocios de la zona para ofrecerles precio mayorista", "Desarrollar 2-3 combos o kits de productos con precio especial"],
                "fase3": ["Evaluar qué productos tienen mayor margen y potenciar su venta", "Analizar qué proveedores conviene mantener y cuáles reemplazar", f"Volver a calcular el ISE en STARTCHECK IA para medir el progreso de {nombre}"],
            },
        },
        "servicios": {
            "descripcion": "empresa de servicios profesionales",
            "oportunidades": [
                ("🌟 <strong>Contratos de retención mensual (retainer):</strong>", "Ofrecer a clientes actuales un contrato de servicio mensual fijo en lugar de pagos por proyecto. Los ingresos recurrentes son la base de la estabilidad financiera en servicios."),
                ("🌟 <strong>Capacitaciones y talleres como servicio adicional:</strong>", "El conocimiento especializado tiene alto valor de mercado. Dictar talleres o webinars mensuales genera ingresos adicionales y posiciona a la empresa como referente del sector."),
                ("🌟 <strong>Expansión a clientes del sector público:</strong>", f"Las entidades del Estado en {provincia} contratan servicios profesionales regularmente. Inscribirse en el RNP (Registro Nacional de Proveedores) abre acceso a licitaciones públicas."),
                ("🌟 <strong>Alianzas estratégicas con empresas complementarias:</strong>", "Formar alianzas con empresas que ofrecen servicios complementarios permite presentar propuestas integrales y acceder a clientes de mayor tamaño y presupuesto."),
            ],
            "recomendaciones": [
                ("Estandarizar servicios con paquetes y precios claros (prioridad alta)", "Definir 3 niveles de servicio (básico, estándar, premium) con entregables, plazos y precios fijos. Los clientes deciden más rápido cuando las opciones son claras."),
                ("Construir presencia profesional en LinkedIn (prioridad alta)", "LinkedIn es la red principal para captar clientes empresariales. Publicar contenido de valor 3 veces por semana posiciona a la empresa como referente del sector."),
                ("Implementar sistema de gestión de proyectos (prioridad media)", "Usar Trello, Asana o Notion para gestionar proyectos y comunicación con clientes. La organización visible genera confianza y reduce malentendidos."),
                ("Solicitar testimonios y casos de éxito documentados (prioridad media)", "Pedir a cada cliente satisfecho una reseña escrita o videotestimonio. Los testimonios reducen la resistencia a la compra en un 60%."),
                ("Registrarse como proveedor del Estado (prioridad media)", "Inscribirse en el Registro Nacional de Proveedores (RNP) del OSCE es gratuito y abre acceso a contratos públicos. Muchos servicios profesionales son requeridos por entidades del Estado."),
                ("Cobrar anticipos en todos los proyectos (prioridad alta)", "Establecer política de cobro del 50% al inicio y 50% al cierre de cada proyecto. Eliminar los proyectos sin anticipo reduce el riesgo de impago significativamente."),
            ],
            "plan": {
                "fase1": ["Documentar los 3-5 servicios principales con descripción, entregables, plazos y precios", "Crear o actualizar perfil en LinkedIn con portafolio de proyectos y testimonios de clientes", "Establecer política de cobro: 50% anticipo en todos los proyectos nuevos"],
                "fase2": ["Contactar a los 10 mejores clientes anteriores para ofrecer contrato de servicio mensual", "Inscribirse en el RNP y revisar convocatorias del SEACE relacionadas al servicio ofrecido", "Lanzar primer taller o webinar sobre un tema de especialidad"],
                "fase3": ["Evaluar qué servicios generan mayor margen y enfocarse en ellos", "Desarrollar alianza con al menos 1 empresa complementaria para propuestas conjuntas", f"Volver a calcular el ISE en STARTCHECK IA para medir el avance de {nombre}"],
            },
        },
        "artesania": {
            "descripcion": "negocio de artesanía",
            "oportunidades": [
                ("🌟 <strong>Venta en plataformas internacionales:</strong>", "Etsy, Amazon Handmade y eBay conectan artesanos con compradores de todo el mundo que valoran productos únicos y artesanales. Un producto bien fotografiado puede venderse a precios 3-5 veces superiores al mercado local."),
                ("🌟 <strong>Canal B2B con hoteles y tiendas de souvenirs:</strong>", f"Los hoteles boutique y tiendas de souvenirs en {provincia} buscan productos artesanales auténticos. Un contrato de suministro regular con 5-8 establecimientos puede estabilizar los ingresos mensuales."),
                ("🌟 <strong>Marca registrada y certificación de origen:</strong>", "Registrar la marca en INDECOPI y obtener sellos de artesanía peruana (como los del Ministerio de Comercio Exterior) abre mercados formales y permite precios premium."),
                ("🌟 <strong>Talleres y experiencias para turistas:</strong>", "Los talleres vivenciales donde el turista aprende a hacer artesanía tienen alta demanda y tickets de S/ 50-200 por persona. Una experiencia de 2 horas puede generar más ingreso que vender el producto terminado."),
            ],
            "recomendaciones": [
                ("Diversificar canales más allá de ferias (prioridad alta)", f"Si el {canal_pct}% de ventas depende de {canal_dom}, es urgente abrir canales alternativos: tiendas físicas asociadas, venta online y contratos con hoteles o tiendas."),
                ("Fotografía profesional de productos (prioridad alta)", "Invertir S/ 150-300 en una sesión de fotografía profesional de los productos estrella multiplica las ventas online. La primera impresión visual determina el 70% de la decisión de compra."),
                ("Registro de marca en INDECOPI (prioridad media)", "Iniciar el proceso de registro de marca (S/ 534 aproximadamente) para proteger el nombre comercial y acceder a ferias internacionales y cadenas de tiendas."),
                ("Desarrollar presentaciones adaptadas para turistas (prioridad media)", "Crear versiones del producto en tamaño souvenir con packaging bilingüe (español-inglés) y precio en soles y dólares. El turista internacional es el comprador de mayor valor."),
                ("Crear comunidad de clientes en redes sociales (prioridad media)", "Mostrar el proceso de creación artesanal en Instagram y TikTok genera engagement orgánico alto. Los productos con historia y proceso visible tienen mayor valor percibido."),
                ("Construir reserva de liquidez para temporada baja (prioridad alta)", f"Con {meses_liq} meses de reserva, el negocio es vulnerable en temporada baja. Destinar el 20% de ingresos de temporada alta a un fondo de emergencia."),
            ],
            "plan": {
                "fase1": ["Contactar a 10 hoteles, tiendas de souvenirs y galerías para ofrecer productos en consignación", "Realizar sesión de fotografía profesional de los 10 productos más vendidos", "Abrir perfil en Etsy con al menos 5 productos publicados"],
                "fase2": ["Iniciar trámite de registro de marca en INDECOPI", "Desarrollar 2-3 productos en versión souvenir con packaging bilingüe", "Lanzar primer taller vivencial para turistas (2 horas, S/ 80-120 por persona)"],
                "fase3": ["Evaluar ventas por canal y concentrar esfuerzos en los 2 más rentables", "Gestionar participación en feria internacional o showroom en Lima", f"Volver a calcular el ISE en STARTCHECK IA para medir el progreso de {nombre}"],
            },
        },
        "agro": {
            "descripcion": "negocio agropecuario o agroindustrial",
            "oportunidades": [
                ("🌟 <strong>Valor agregado y procesamiento:</strong>", "Transformar el producto primario (fruta, grano, leche) en producto procesado (mermelada, harina, queso) multiplica el valor hasta 5 veces. La agroindustria es el paso natural para mejorar rentabilidad."),
                ("🌟 <strong>Certificaciones orgánicas y comercio justo:</strong>", "Los productos con certificación orgánica (BioLatina, USDA Organic) o comercio justo tienen acceso a mercados premium en Lima y exportación a precios significativamente superiores."),
                ("🌟 <strong>Asociatividad con otros productores:</strong>", "Unirse a una asociación de productores o cooperativa permite acceder a créditos, tecnología, mercados y programas del Estado (AGROIDEAS, FIDEAGRO) que no están disponibles individualmente."),
                ("🌟 <strong>Venta directa a restaurantes y hoteles:</strong>", f"Los restaurantes y hoteles de {provincia} valoran los productos frescos y locales. Un acuerdo de suministro directo elimina intermediarios y puede mejorar el precio obtenido en 30-50%."),
            ],
            "recomendaciones": [
                ("Explorar opciones de valor agregado al producto (prioridad alta)", "Identificar qué proceso simple puede transformar el producto primario en uno de mayor valor: secado, empaque, transformación básica. El valor agregado es la clave de la rentabilidad agrícola."),
                ("Registrarse en programas de apoyo del Estado (prioridad alta)", "AGROIDEAS, FIDEAGRO, Sierra Exportadora y CITE Productivo ofrecen financiamiento, asistencia técnica y acceso a mercados. El registro es gratuito y puede significar apoyo de S/ 10,000 a S/ 100,000."),
                ("Diversificar cultivos o líneas de producción (prioridad media)", f"Con un índice de diversificación de {id_pct}%, el negocio es vulnerable a problemas de un solo producto. Incorporar 1-2 productos complementarios estabiliza los ingresos anuales."),
                ("Implementar registros de costos de producción (prioridad media)", "Calcular el costo real por kilo/unidad producida es fundamental para fijar precios que generen ganancia real. Muchos agricultores trabajan sin rentabilidad por no calcular costos correctamente."),
                ("Explorar exportación a través de PROMPERÚ (prioridad media)", "PROMPERÚ tiene programas gratuitos de apoyo a exportadores agrícolas. Productos como quinua, cacao, café y frutas andinas tienen alta demanda internacional."),
                ("Gestión del riesgo climático y sanitario (prioridad alta)", "Implementar prácticas de manejo integrado de plagas y diversificación de siembra en fechas escalonadas para reducir el impacto de factores climáticos adversos en los ingresos."),
            ],
            "plan": {
                "fase1": ["Calcular el costo real de producción por unidad/kilo para determinar precio mínimo rentable", "Contactar a la oficina del MINAGRI o CITE local para acceder a programas de apoyo disponibles", "Identificar el proceso de valor agregado más viable según la producción actual"],
                "fase2": ["Presentar solicitud a AGROIDEAS o programa de apoyo identificado", "Contactar a 5 restaurantes u hoteles de la zona para ofrecer suministro directo de productos frescos", "Explorar opciones de certificación orgánica con BioLatina u organismo certificador local"],
                "fase3": ["Evaluar rentabilidad por producto y línea de valor agregado", "Participar en al menos 1 feria agropecuaria regional o nacional", f"Volver a calcular el ISE en STARTCHECK IA para medir el progreso de {nombre}"],
            },
        },
        "alimentos": {
            "descripcion": "empresa de producción de alimentos",
            "oportunidades": [
                ("🌟 <strong>Canal moderno: supermercados y tiendas especializadas:</strong>", "Plaza Vea, Wong, Mass y tiendas naturistas buscan permanentemente proveedores locales con producto de calidad. El ingreso a un supermercado puede multiplicar el volumen de ventas por 10."),
                ("🌟 <strong>Exportación con apoyo de PROMPERÚ:</strong>", "Productos alimenticios peruanos con identidad regional tienen alta demanda en Chile, Colombia, Estados Unidos y Europa. PROMPERÚ ofrece misiones comerciales y apoyo en ferias internacionales gratuitas."),
                ("🌟 <strong>Canal B2B con hoteles, restaurantes y colegios:</strong>", f"Los hoteles y restaurantes de {provincia} consumen alimentos de manera constante. Un contrato de suministro con 5-8 establecimientos genera ingresos fijos mensuales."),
                ("🌟 <strong>Línea premium con historia de origen:</strong>", "Los consumidores modernos pagan más por productos con historia, origen verificable y proceso artesanal documentado. Desarrollar una línea premium con storytelling puede duplicar el precio de venta."),
            ],
            "recomendaciones": [
                ("Obtener o renovar registro sanitario DIGESA/SENASA (prioridad alta)", "El registro sanitario es requisito indispensable para vender en supermercados, instituciones y exportar. Sin él, el negocio está limitado a canales informales de menor precio."),
                ("Estandarizar procesos de producción (prioridad alta)", "Documentar la receta, proceso y estándares de calidad garantiza consistencia del producto. Los compradores institucionales y supermercados exigen consistencia en sabor, peso y presentación."),
                ("Desarrollar packaging profesional (prioridad media)", "El empaque es la primera comunicación con el comprador. Invertir en diseño profesional de etiqueta y packaging aumenta el precio percibido y facilita el ingreso a canales modernos."),
                ("Diversificar presentaciones y tamaños (prioridad media)", "Ofrecer el mismo producto en presentaciones de diferentes tamaños (individual, familiar, institucional) permite acceder a distintos segmentos y canales de venta."),
                ("Construir canal de ventas directas online (prioridad media)", "Una tienda en Instagram Shopping o MercadoLibre permite vender sin intermediarios y con mayor margen. El canal online es especialmente efectivo para productos con identidad regional."),
                ("Construir reserva de liquidez para capital de trabajo (prioridad alta)", f"Con {meses_liq} meses de reserva, cualquier demora en pagos de clientes B2B puede generar crisis de producción. La meta es 4-6 meses de reserva operativa."),
            ],
            "plan": {
                "fase1": ["Verificar vigencia del registro sanitario y renovarlo si es necesario", "Estandarizar receta y proceso con ficha técnica escrita y pesos exactos", "Desarrollar nueva etiqueta y empaque profesional con código de barras"],
                "fase2": ["Contactar a comprador de 2 supermercados o tiendas especializadas con muestra y propuesta comercial", "Inscribirse en PROMPERÚ y solicitar información sobre misiones comerciales del sector alimentos", "Lanzar canal de ventas en MercadoLibre con los 3 productos principales"],
                "fase3": ["Evaluar canales por margen y volumen, y concentrar esfuerzos en los más rentables", "Desarrollar línea premium con historia de origen y packaging diferenciado", f"Volver a calcular el ISE en STARTCHECK IA para medir el progreso de {nombre}"],
            },
        },
        "general": {
            "descripcion": "empresa o emprendimiento",
            "oportunidades": [
                ("🌟 <strong>Diversificación de canales de venta digitales:</strong>", "Las plataformas digitales (WhatsApp Business, redes sociales, marketplaces) permiten ampliar el alcance sin inversión en infraestructura. Cualquier tipo de negocio puede incrementar sus ventas en 20-40% activando canales digitales."),
                ("🌟 <strong>Contratos con clientes institucionales:</strong>", f"Las empresas, instituciones públicas y colegios de {provincia} contratan bienes y servicios regularmente. Un contrato institucional genera ingresos fijos y predecibles."),
                ("🌟 <strong>Registro como proveedor del Estado:</strong>", "El Registro Nacional de Proveedores (RNP) del OSCE es gratuito y abre acceso a contratos con entidades del gobierno, que representan el mayor comprador del país."),
                ("🌟 <strong>Programa de fidelización de clientes:</strong>", "Implementar un sistema simple de fidelización aumenta la frecuencia de compra de clientes existentes. Retener un cliente cuesta 5 veces menos que adquirir uno nuevo."),
            ],
            "recomendaciones": [
                ("Diversificar canales de venta (prioridad alta)", f"Con el {canal_pct}% de ventas concentradas en {canal_dom}, es prioritario abrir al menos 2 canales adicionales en los próximos 30 días para reducir el riesgo de dependencia."),
                ("Construir reserva de liquidez (prioridad alta)", f"Con {meses_liq} meses de reserva operativa ({nivel_liq}), el negocio es vulnerable ante imprevistos. Destinar el 20% de los ingresos a un fondo de emergencia hasta alcanzar 4-6 meses de reserva."),
                ("Implementar registro financiero diario (prioridad alta)", "Llevar un registro diario de ingresos y gastos es el primer paso para tomar decisiones basadas en datos. Usar una hoja Excel o app gratuita como Wave o Contabilium."),
                ("Desarrollar presencia digital activa (prioridad media)", "Crear o mejorar perfiles en redes sociales con publicaciones regulares (mínimo 3 veces por semana) sobre los productos/servicios, proceso y testimonios de clientes."),
                ("Registrar marca en INDECOPI (prioridad media)", "El registro de marca protege el negocio y abre acceso a canales formales. El costo aproximado es S/ 534 y el proceso toma 3-6 meses."),
                ("Fidelizar a los mejores clientes (prioridad media)", "Identificar el 20% de clientes que generan el 80% de ingresos y darles atención preferencial: contacto directo, descuentos especiales y servicio prioritario."),
            ],
            "plan": {
                "fase1": ["Abrir cuenta de ahorros separada para el fondo de emergencia y depositar el 20% de cada venta", "Activar WhatsApp Business con catálogo de productos/servicios y respuestas automáticas", "Implementar registro diario de ingresos y gastos en hoja Excel o app gratuita"],
                "fase2": ["Contactar a 10 clientes potenciales nuevos de un segmento diferente al actual", "Publicar contenido en redes sociales 3 veces por semana durante 4 semanas consecutivas", "Inscribirse en el RNP del OSCE para acceder a contratos con el Estado"],
                "fase3": ["Evaluar qué canales y productos generan mayor rentabilidad", "Iniciar trámite de registro de marca en INDECOPI si aún no se tiene", f"Volver a calcular el ISE en STARTCHECK IA para medir el progreso de {nombre}"],
            },
        },
    }

    ctx = contexto.get(tipo, contexto["general"])
    desc = ctx["descripcion"]
    opor = ctx["oportunidades"]
    recom = ctx["recomendaciones"]
    plan = ctx["plan"]

    # Texto de diagnóstico de ventas
    if variacion > 20:
        txt_ventas = f"Las ventas muestran <strong>crecimiento sostenido</strong> con una variación positiva de {variacion}% y un promedio mensual de S/ {promedio:,.0f}, lo que representa una base comercial sólida."
    elif variacion > 0:
        txt_ventas = f"Las ventas presentan <strong>crecimiento leve</strong> con una variación de {variacion}% y un promedio mensual de S/ {promedio:,.0f}. Hay potencial de aceleración que debe aprovecharse."
    elif variacion > -15:
        txt_ventas = f"Las ventas muestran una <strong>caída moderada</strong> de {variacion}% con un promedio mensual de S/ {promedio:,.0f}. Es necesario identificar y revertir las causas de esta tendencia a la brevedad."
    else:
        txt_ventas = f"Las ventas presentan una <strong>caída crítica</strong> de {variacion}% con un promedio mensual de S/ {promedio:,.0f}. Se requiere acción inmediata para estabilizar los ingresos."

    # Texto de madurez
    if tiempo <= 1:
        txt_tiempo = "Se trata de un negocio en etapa inicial, donde la construcción de base de clientes y el posicionamiento son prioridades fundamentales."
    elif tiempo <= 3:
        txt_tiempo = "Con su trayectoria, el negocio ha superado la etapa crítica inicial y está en fase de consolidación, donde la eficiencia y la diversificación son claves."
    else:
        txt_tiempo = f"Con {tiempo} años de operación, el negocio cuenta con experiencia y base de clientes establecida, lo que representa una ventaja competitiva real para escalar."

    diagnostico = f"""<h4>📊 DIAGNÓSTICO ESTRATÉGICO</h4>
<p><strong>{nombre}</strong> es un {desc} ubicado en {distrito}, {provincia}, con {tiempo} {"año" if tiempo == 1 else "años"} de operación y {trabajadores} {"trabajador" if trabajadores == 1 else "trabajadores"}. Tras el análisis multidimensional con STARTCHECK IA, obtiene un <strong>ISE de {ise_val}/100</strong>, clasificado como <strong>{nivel_ise}</strong>. {txt_tiempo}</p>

<p>{txt_ventas} La concentración en el canal <strong>{canal_dom}</strong> ({canal_pct}% de las ventas) {"representa una alerta crítica de dependencia comercial que requiere acción inmediata" if alerta_canal else "es un factor a monitorear para evitar dependencia excesiva"}. La reserva de liquidez de <strong>{meses_liq} {"mes" if meses_liq == 1 else "meses"}</strong> ({nivel_liq}) {"es insuficiente para enfrentar imprevistos y debe reforzarse con urgencia" if meses_liq < 3 else "ofrece un margen operativo aceptable, aunque siempre es recomendable fortalecerlo"}.</p>

<p>El índice de diversificación de {id_pct}% indica que el servicio/producto <strong>{producto_dom}</strong> concentra la mayor parte de los ingresos. {"Esta concentración es un riesgo significativo ante cambios en la demanda o competencia." if id_pct < 40 else "Existe una diversificación moderada que debe seguir desarrollándose."} La capacidad de crecimiento ({score_crec}/100 — {nivel_crec}) {"señala que el negocio aún no ha desarrollado activos estratégicos clave como marca registrada, presencia web o canales institucionales" if score_crec < 50 else "refleja activos estratégicos que deben capitalizarse para escalar"}.</p>

<h4>⚠️ PRINCIPALES RIESGOS IDENTIFICADOS</h4>
<p>{"🚨" if alerta_canal else "⚠️"} <strong>{"Dependencia crítica" if alerta_canal else "Concentración"} del canal {canal_dom}:</strong> El {canal_pct}% de los ingresos proviene de un solo canal. {"Cualquier interrupción en este canal puede paralizar el negocio de forma inmediata." if alerta_canal else "Se recomienda diversificar antes de que se convierta en dependencia crítica."}</p>
<p>{"🚨" if meses_liq < 2 else "⚠️"} <strong>Liquidez {"crítica" if meses_liq < 2 else "limitada"}:</strong> Con {meses_liq} {"mes" if meses_liq == 1 else "meses"} de reserva operativa ({nivel_liq}), el negocio es vulnerable ante caídas de ingresos, gastos imprevistos o demoras en cobros. La meta recomendada es 4-6 meses de reserva.</p>
<p>⚠️ <strong>Concentración en {producto_dom}:</strong> Con un índice de diversificación de {id_pct}%, el negocio depende excesivamente de un producto o servicio. Cambios en la demanda, competencia o problemas de suministro pueden impactar severamente los ingresos.</p>
<p>⚠️ <strong>Limitados activos estratégicos ({score_crec}/100):</strong> {"Sin marca registrada, presencia web ni canales institucionales, " if score_crec < 30 else "Con activos estratégicos aún en desarrollo, "}el negocio tiene menor capacidad de escalar y acceder a mercados de mayor valor.</p>
{"<p>🚨 <strong>Tendencia negativa de ingresos:</strong> La caída de " + str(abs(variacion)) + "% en el período analizado indica que el modelo comercial actual requiere ajustes para revertir la tendencia antes de que afecte la viabilidad del negocio.</p>" if variacion < -10 else ""}

<h4>🚀 OPORTUNIDADES DE CRECIMIENTO</h4>
{"".join(f"<p>{titulo} {texto}</p>" for titulo, texto in opor)}

<h4>💡 RECOMENDACIONES ESTRATÉGICAS</h4>
{"".join(f"<p>{i+1}. <strong>{titulo}:</strong> {detalle}</p>" for i, (titulo, detalle) in enumerate(recom))}

<h4>📋 PLAN DE ACCIÓN — PRÓXIMOS 90 DÍAS</h4>
<p><strong>📅 Semanas 1-4 (Estabilización):</strong><br>
{"<br>".join("• " + accion for accion in plan["fase1"])}</p>

<p><strong>📅 Semanas 5-8 (Expansión):</strong><br>
{"<br>".join("• " + accion for accion in plan["fase2"])}</p>

<p><strong>📅 Semanas 9-12 (Consolidación):</strong><br>
{"<br>".join("• " + accion for accion in plan["fase3"])}</p>"""

    return diagnostico


# ─────────────────────────────────────────────────────────────
# GRÁFICOS
# ─────────────────────────────────────────────────────────────
CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(17,24,39,0.8)",
    font=dict(family="Inter", color="#94a3b8", size=11),
    margin=dict(l=10, r=10, t=30, b=10),
    showlegend=True,
    legend=dict(
        bgcolor="rgba(17,24,39,0.7)",
        bordercolor="rgba(255,255,255,0.1)",
        borderwidth=1,
        font=dict(size=10),
    ),
)


def fig_ventas(ventas: list, y_pred: list, tendencia: str) -> go.Figure:
    """Gráfico de barras + línea de tendencia de ventas."""
    fig = go.Figure()
    colors = [
        "#22c55e" if v >= np.mean(ventas) else "#f97316"
        for v in ventas
    ]
    fig.add_trace(go.Bar(
        x=MESES[:len(ventas)], y=ventas,
        name="Ventas reales",
        marker_color=colors,
        marker_line_width=0,
        opacity=0.85,
    ))
    fig.add_trace(go.Scatter(
        x=MESES[:len(ventas)], y=y_pred,
        mode="lines",
        name=f"Tendencia ({tendencia})",
        line=dict(color="#ff5a00", width=2.5, dash="dot"),
    ))
    fig.add_hline(
        y=np.mean(ventas), line_dash="dash",
        line_color="rgba(148,163,184,0.4)", line_width=1.5,
        annotation_text=f"Prom: S/{np.mean(ventas):,.0f}",
        annotation_font_color="#94a3b8",
    )
    fig.update_layout(
        **CHART_LAYOUT,
        title=dict(text="Evolución de Ventas Mensuales (S/)", font=dict(color="#f1f5f9", size=13)),
        yaxis=dict(gridcolor="rgba(255,255,255,0.06)", tickprefix="S/"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.04)"),
        height=320,
    )
    return fig


def fig_canales(canales: dict, canal_dominante: str) -> go.Figure:
    """Donut chart de dependencia comercial."""
    labels = list(canales.keys())
    values = list(canales.values())
    colors = ["#ff5a00" if l == canal_dominante else c
              for l, c in zip(labels, ["#6366f1", "#22c55e", "#f59e0b", "#3b82f6", "#ec4899", "#14b8a6"])]

    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.58,
        marker=dict(colors=colors, line=dict(color="#111827", width=2)),
        textfont=dict(size=11, color="white"),
        hovertemplate="<b>%{label}</b><br>%{value}%<extra></extra>",
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        title=dict(text="Distribución por Canal de Venta", font=dict(color="#f1f5f9", size=13)),
        height=300,
    )
    return fig


def fig_productos(productos: dict) -> go.Figure:
    """Bar chart horizontal de diversificación de productos."""
    items = sorted(productos.items(), key=lambda x: x[1], reverse=True)
    labels = [i[0] for i in items]
    values = [i[1] for i in items]
    colors = ["#ef4444" if v > 60 else "#f59e0b" if v > 40 else "#22c55e" for v in values]

    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker_color=colors, marker_line_width=0,
        text=[f"{v}%" for v in values],
        textposition="outside",
        textfont=dict(color="#94a3b8", size=10),
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        title=dict(text="Participación de Productos en Ventas (%)", font=dict(color="#f1f5f9", size=13)),
        xaxis=dict(range=[0, max(values) * 1.2], ticksuffix="%"),
        height=220,
    )
    return fig


def fig_radar(scores: dict) -> go.Figure:
    """Radar chart de salud empresarial."""
    cats = list(scores.keys())
    vals = list(scores.values())
    vals_closed = vals + [vals[0]]
    cats_closed = cats + [cats[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=vals_closed, theta=cats_closed,
        fill="toself",
        fillcolor="rgba(255,90,0,0.15)",
        line=dict(color="#ff5a00", width=2),
        name="Perfil Empresarial",
    ))
    fig.add_trace(go.Scatterpolar(
        r=[70] * len(cats_closed), theta=cats_closed,
        line=dict(color="rgba(34,197,94,0.4)", width=1.5, dash="dot"),
        name="Umbral Saludable (70)",
        fill="toself", fillcolor="rgba(34,197,94,0.04)",
    ))
    radar_layout = {k: v for k, v in CHART_LAYOUT.items() if k != "showlegend"}
    fig.update_layout(
        **radar_layout,
        polar=dict(
            bgcolor="rgba(17,24,39,0.6)",
            radialaxis=dict(range=[0, 100], tickfont=dict(size=9), gridcolor="rgba(255,255,255,0.07)"),
            angularaxis=dict(gridcolor="rgba(255,255,255,0.07)", tickfont=dict(size=10, color="#94a3b8")),
        ),
        title=dict(text="Radar Empresarial — Perfil de Salud", font=dict(color="#f1f5f9", size=13)),
        height=340,
        showlegend=True,
    )
    return fig


def fig_ise_gauge(ise: float, color: str) -> go.Figure:
    """Gauge/velocímetro del ISE."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=ise,
        domain={"x": [0, 1], "y": [0, 1]},
        number={"font": {"size": 42, "color": color, "family": "Space Grotesk"}, "suffix": ""},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#64748b",
                     "tickfont": {"color": "#64748b", "size": 10}},
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": "rgba(17,24,39,0.8)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40], "color": "rgba(239,68,68,0.2)"},
                {"range": [40, 70], "color": "rgba(245,158,11,0.2)"},
                {"range": [70, 100], "color": "rgba(34,197,94,0.2)"},
            ],
            "threshold": {
                "line": {"color": color, "width": 3},
                "thickness": 0.75,
                "value": ise,
            },
        },
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#94a3b8"),
        margin=dict(l=20, r=20, t=20, b=0),
        height=210,
    )
    return fig


def fig_desglose_ise(desglose: dict, color: str) -> go.Figure:
    """Waterfall del desglose ISE."""
    cats = list(desglose.keys())
    vals = list(desglose.values())

    fig = go.Figure(go.Bar(
        x=vals, y=cats, orientation="h",
        marker_color=[color] * len(cats),
        marker_line_width=0,
        opacity=0.85,
        text=[f"{v:.1f} pts" for v in vals],
        textposition="outside",
        textfont=dict(color="#94a3b8", size=10),
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        title=dict(text="Contribución al ISE por Dimensión", font=dict(color="#f1f5f9", size=13)),
        xaxis=dict(range=[0, max(vals) * 1.4], title="Puntos aportados"),
        height=220,
    )
    return fig


# ─────────────────────────────────────────────────────────────
# SIDEBAR — NAVEGACIÓN
# ─────────────────────────────────────────────────────────────
def render_sidebar() -> str:
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding: 10px 0 20px;">
            <div style="font-size:2rem;">🚨</div>
            <div style="font-family:'Space Grotesk',sans-serif; font-weight:800; color:#ff5a00; font-size:1.1rem;">STARTCHECK IA</div>
            <div style="color:#475569; font-size:0.72rem; margin-top:2px;">Diagnóstico Empresarial IA</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown('<div style="color:#64748b; font-size:0.7rem; letter-spacing:1px; text-transform:uppercase; padding:0 0 8px;">Navegación</div>', unsafe_allow_html=True)

        modulo = st.radio(
            "Módulo",
            [
                "🏠  Inicio",
                "📋  Perfil del Emprendimiento",
                "📈  Análisis de Ventas",
                "🔗  Dependencia Comercial",
                "🎯  Diversificación",
                "💧  Liquidez",
                "🚀  Capacidad de Crecimiento",
                "📊  Dashboard & ISE",
                "🤖  Diagnóstico IA",
            ],
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("""
        <div style="font-size:0.72rem; color:#475569; text-align:center;">
            <div style="margin-bottom:4px;">📌 Caso de Referencia</div>
            <div style="color:#ff7a30; font-weight:600;">YUNKA CHIFLES</div>
            <div style="color:#334155;">Cusco, Perú</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("")
        if st.button("⚡ Cargar caso Yunka Chifles", use_container_width=True):
            for k, v in CASO_YUNKA.items():
                st.session_state[k] = v
            st.session_state["caso_cargado"] = True
            st.success("Caso Yunka Chifles cargado ✓")

        st.markdown("---")
        st.markdown('<div style="font-size:0.68rem; color:#334155; text-align:center;">STARTCHECK IA v1.0<br>Administración Estratégica · UNSAAC</div>', unsafe_allow_html=True)

    return modulo


# ─────────────────────────────────────────────────────────────
# MÓDULO 0 — INICIO / LANDING
# ─────────────────────────────────────────────────────────────
def render_inicio():
    st.markdown("""
    <div class="main-header">
        <div class="badge">Sistema Inteligente · Perú 2025</div>
        <h1>STARTCHECK IA</h1>
        <div class="tagline">"Evalúa, diagnostica, crece."</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    for col, icon, label, val in [
        (c1, "🏢", "Módulos de análisis", "6"),
        (c2, "📐", "Indicadores calculados", "12+"),
        (c3, "🤖", "IA estratégica integrada", "Claude"),
        (c4, "🎯", "ISE — Índice de Salud", "0–100"),
    ]:
        with col:
            st.markdown(f"""
            <div class="kpi-card">
                <div style="font-size:1.8rem;">{icon}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">¿Qué es STARTCHECK IA?</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="color:#94a3b8; font-size:0.92rem; line-height:1.8; background:rgba(17,24,39,0.5); border-radius:10px; padding:20px 24px; border:1px solid rgba(255,255,255,0.07);">
    STARTCHECK IA es un <strong style="color:#f1f5f9;">sistema inteligente de alerta temprana</strong> diseñado para 
    emprendimientos peruanos. Combina análisis estratégico multidimensional con inteligencia artificial para detectar 
    riesgos antes de que afecten la supervivencia del negocio.<br><br>
    La herramienta calcula el <strong style="color:#ff7a30;">Índice de Salud Emprendedora (ISE)</strong>, un indicador 
    propio que integra ventas, diversificación, liquidez, capacidad de crecimiento y canales comerciales para dar una 
    lectura 360° de la salud del emprendimiento.
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Metodología y Fórmula del ISE</div>', unsafe_allow_html=True)
    st.code("""
ISE = 0.30·V + 0.20·D + 0.20·L + 0.15·C + 0.15·Ca

  V  → Score de Ventas          (tendencia + estabilidad)    30%
  D  → Score de Diversificación (Índice HHI)                 20%
  L  → Score de Liquidez        (reserva operativa en meses) 20%
  C  → Score de Crecimiento     (activos estratégicos)       15%
  Ca → Score de Canales         (IDC - dependencia comercial) 15%

  ISE  0 – 40  → 🔴 Riesgo Alto
  ISE 41 – 70  → 🟡 Riesgo Medio
  ISE 71 – 100 → 🟢 Saludable
    """, language="text")

    st.markdown('<div class="section-title">Flujo del Sistema</div>', unsafe_allow_html=True)
    steps = [
        ("1", "Perfil", "Datos básicos del emprendimiento"),
        ("2", "Ventas", "Historial 12 meses + tendencia"),
        ("3", "Canales", "IDC — dependencia comercial"),
        ("4", "Productos", "HHI — diversificación"),
        ("5", "Liquidez", "Reserva operativa"),
        ("6", "Crecimiento", "Activos estratégicos"),
        ("7", "ISE + IA", "Dashboard + diagnóstico"),
    ]
    cols = st.columns(7)
    for col, (n, t, d) in zip(cols, steps):
        with col:
            st.markdown(f"""
            <div style="background:rgba(17,24,39,0.7); border:1px solid rgba(255,255,255,0.08); border-radius:8px; padding:12px 8px; text-align:center;">
                <div style="background:#ff5a00; color:white; font-weight:700; font-size:0.9rem; border-radius:50%; width:28px; height:28px; display:flex; align-items:center; justify-content:center; margin:0 auto 8px;">{n}</div>
                <div style="color:#f1f5f9; font-weight:600; font-size:0.8rem;">{t}</div>
                <div style="color:#64748b; font-size:0.72rem; margin-top:4px;">{d}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("")
    st.info("👈 Comienza en **Perfil del Emprendimiento** o carga el caso de ejemplo **Yunka Chifles** desde el menú lateral.")


# ─────────────────────────────────────────────────────────────
# MÓDULO 1 — PERFIL
# ─────────────────────────────────────────────────────────────
def render_perfil():
    st.markdown('<div class="section-title">📋 Perfil del Emprendimiento</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748b; font-size:0.85rem; margin-bottom:16px;">Completa la información básica del negocio a evaluar.</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        nombre = st.text_input("🏷️ Nombre del negocio", value=st.session_state.get("nombre", ""))
        sector = st.selectbox("🏭 Sector económico", SECTORES, index=SECTORES.index(st.session_state.get("sector", SECTORES[0])) if st.session_state.get("sector") in SECTORES else 0)
        distrito = st.selectbox("📍 Distrito", DISTRITOS_CUSCO, index=DISTRITOS_CUSCO.index(st.session_state.get("distrito", DISTRITOS_CUSCO[0])) if st.session_state.get("distrito") in DISTRITOS_CUSCO else 0)
    with c2:
        provincia = st.text_input("🗺️ Provincia", value=st.session_state.get("provincia", "Cusco"))
        tiempo_op = st.number_input("⏳ Tiempo de operación (años)", min_value=0, max_value=50, value=int(st.session_state.get("tiempo_operacion", 1)))
        c21, c22 = st.columns(2)
        with c21:
            trabajadores = st.number_input("👷 Trabajadores", min_value=1, max_value=500, value=int(st.session_state.get("num_trabajadores", 1)))
        with c22:
            socios = st.number_input("🤝 Socios", min_value=1, max_value=50, value=int(st.session_state.get("num_socios", 1)))

    if st.button("Guardar perfil →", type="primary", use_container_width=True):
        st.session_state["nombre"] = nombre
        st.session_state["sector"] = sector
        st.session_state["distrito"] = distrito
        st.session_state["provincia"] = provincia
        st.session_state["tiempo_operacion"] = tiempo_op
        st.session_state["num_trabajadores"] = trabajadores
        st.session_state["num_socios"] = socios
        st.success(f"✅ Perfil de **{nombre}** guardado correctamente.")


# ─────────────────────────────────────────────────────────────
# MÓDULO 2 — VENTAS
# ─────────────────────────────────────────────────────────────
def render_ventas():
    st.markdown('<div class="section-title">📈 Análisis de Ventas</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748b; font-size:0.85rem; margin-bottom:16px;">Ingresa las ventas mensuales en Soles (S/) de los últimos 12 meses.</div>', unsafe_allow_html=True)

    default_ventas = st.session_state.get("ventas_mensuales", [0] * 12)

    ventas = []
    cols = st.columns(6)
    for i in range(12):
        with cols[i % 6]:
            v = st.number_input(MESES[i], min_value=0, value=int(default_ventas[i]) if i < len(default_ventas) else 0, key=f"venta_{i}", step=100)
            ventas.append(v)

    if st.button("Calcular tendencia →", type="primary", use_container_width=True):
        if sum(ventas) == 0:
            st.warning("⚠️ Ingresa al menos un valor de ventas.")
            return

        st.session_state["ventas_mensuales"] = ventas
        resultado = calcular_tendencia_ventas(ventas)
        st.session_state["resultado_ventas"] = resultado

        st.markdown("---")
        r1, r2, r3, r4 = st.columns(4)
        for col, lbl, val, clr in [
            (r1, "Tendencia", resultado["tendencia"], "neutral"),
            (r2, "Variación Total", f"{resultado['variacion_pct']}%", "up" if resultado['variacion_pct'] > 0 else "down"),
            (r3, "Prom. Mensual", f"S/{resultado['promedio_mensual']:,.0f}", "neutral"),
            (r4, "Score Ventas", f"{resultado['score']}/100", "up" if resultado['score'] >= 70 else "down"),
        ]:
            with col:
                st.markdown(f"""<div class="kpi-card">
                    <div class="kpi-value">{val}</div>
                    <div class="kpi-label">{lbl}</div>
                </div>""", unsafe_allow_html=True)

        st.plotly_chart(
            fig_ventas(ventas, resultado["y_pred"], resultado["tendencia"]),
            use_container_width=True
        )

        if resultado["coef_variacion"] > 35:
            st.markdown(f'<div class="alert-medium">⚠️ Alta volatilidad detectada (CV={resultado["coef_variacion"]}%). Las ventas presentan variaciones estacionales importantes. Se recomienda construir reservas en meses de alta temporada.</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# MÓDULO 3 — DEPENDENCIA COMERCIAL
# ─────────────────────────────────────────────────────────────
def render_canales():
    st.markdown('<div class="section-title">🔗 Dependencia Comercial</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748b; font-size:0.85rem; margin-bottom:16px;">Indica la participación (%) de cada canal en las ventas totales. La suma debe ser 100%.</div>', unsafe_allow_html=True)

    canales_default = st.session_state.get("canales", {"Ferias": 40, "Redes Sociales": 25, "Tienda Física": 20, "Distribuidores": 15})
    canales_nombres = ["Ferias", "Redes Sociales", "Tienda Física", "Distribuidores", "Supermercados", "Marketplaces", "Otro"]

    canales = {}
    c1, c2 = st.columns(2)
    for i, canal in enumerate(canales_nombres):
        with (c1 if i % 2 == 0 else c2):
            val = st.slider(canal, 0, 100, value=int(canales_default.get(canal, 0)), key=f"canal_{canal}")
            if val > 0:
                canales[canal] = val

    total = sum(canales.values())
    color_total = "#22c55e" if total == 100 else "#ef4444"
    st.markdown(f'<div style="text-align:right; color:{color_total}; font-weight:600; font-size:0.9rem; margin-top:4px;">Total: {total}% {"✓" if total == 100 else "— Ajusta para sumar 100%"}</div>', unsafe_allow_html=True)

    if st.button("Calcular dependencia →", type="primary", use_container_width=True):
        if not canales:
            st.warning("Agrega al menos un canal de ventas.")
            return
        if total != 100:
            st.error(f"Los porcentajes suman {total}%. Deben sumar exactamente 100%.")
            return

        st.session_state["canales"] = canales
        resultado = calcular_indice_dependencia(canales)
        st.session_state["resultado_canales"] = resultado

        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""<div class="kpi-card">
                <div class="kpi-value">{resultado['idc']:.2f}</div>
                <div class="kpi-label">IDC — Índice de Dependencia</div>
                <div class="kpi-delta {'down' if resultado['alerta'] else 'up'}">{'⚠️ Alerta activada' if resultado['alerta'] else '✓ Dentro del umbral'}</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""<div class="kpi-card">
                <div class="kpi-value">{resultado['canal_dominante']}</div>
                <div class="kpi-label">Canal Dominante</div>
                <div class="kpi-delta neutral">{resultado['participacion_max']}% de participación</div>
            </div>""", unsafe_allow_html=True)
        with col3:
            st.markdown(f"""<div class="kpi-card">
                <div class="kpi-value">{resultado['score']}</div>
                <div class="kpi-label">Score de Canales / 100</div>
            </div>""", unsafe_allow_html=True)

        st.plotly_chart(fig_canales(canales, resultado["canal_dominante"]), use_container_width=True)

        if resultado["alerta"]:
            st.markdown(f'<div class="alert-high">🚨 ALERTA DE DEPENDENCIA COMERCIAL: El canal <strong>{resultado["canal_dominante"]}</strong> concentra el {resultado["participacion_max"]}% de las ventas (umbral crítico: 70%). Esto representa un riesgo alto ante disrupciones en ese canal.</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# MÓDULO 4 — DIVERSIFICACIÓN
# ─────────────────────────────────────────────────────────────
def render_diversificacion():
    st.markdown('<div class="section-title">🎯 Diversificación de Productos</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748b; font-size:0.85rem; margin-bottom:16px;">Indica la participación (%) de cada producto/servicio. La suma debe ser 100%.</div>', unsafe_allow_html=True)

    productos_default = st.session_state.get("productos", {})
    num_prods = st.number_input("Número de productos/servicios", min_value=1, max_value=10, value=max(len(productos_default), 2))

    productos = {}
    c1, c2 = st.columns(2)
    for i in range(int(num_prods)):
        default_name = list(productos_default.keys())[i] if i < len(productos_default) else f"Producto {i+1}"
        default_val = list(productos_default.values())[i] if i < len(productos_default) else 0
        with (c1 if i % 2 == 0 else c2):
            nombre_p = st.text_input(f"Nombre producto {i+1}", value=default_name, key=f"prod_name_{i}")
            val_p = st.slider(f"Participación % — {nombre_p}", 0, 100, value=int(default_val), key=f"prod_val_{i}")
            if val_p > 0:
                productos[nombre_p] = val_p

    total = sum(productos.values())
    color_total = "#22c55e" if total == 100 else "#ef4444"
    st.markdown(f'<div style="text-align:right; color:{color_total}; font-weight:600;">Total: {total}%</div>', unsafe_allow_html=True)

    if st.button("Calcular diversificación →", type="primary", use_container_width=True):
        if not productos:
            st.warning("Agrega al menos un producto.")
            return

        st.session_state["productos"] = productos
        resultado = calcular_indice_diversificacion(productos)
        st.session_state["resultado_diversificacion"] = resultado

        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"""<div class="kpi-card">
                <div class="kpi-value">{resultado['id_pct']}%</div>
                <div class="kpi-label">Índice Diversificación</div>
                <div class="kpi-delta {'up' if resultado['id_pct'] > 50 else 'down'}">HHI = {resultado['hhi']}</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div class="kpi-card">
                <div class="kpi-value">{resultado['num_productos']}</div>
                <div class="kpi-label">Productos Activos</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div class="kpi-card">
                <div class="kpi-value">{resultado['score']}</div>
                <div class="kpi-label">Score Diversificación / 100</div>
            </div>""", unsafe_allow_html=True)

        st.plotly_chart(fig_productos(productos), use_container_width=True)

        if resultado["alerta"]:
            st.markdown(f'<div class="alert-medium">⚠️ ALTA CONCENTRACIÓN: El producto <strong>{resultado["producto_dominante"]}</strong> representa el {resultado["participacion_max"]}% de las ventas. Explore líneas complementarias para reducir la dependencia.</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# MÓDULO 5 — LIQUIDEZ
# ─────────────────────────────────────────────────────────────
def render_liquidez():
    st.markdown('<div class="section-title">💧 Liquidez Operativa</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748b; font-size:0.85rem; margin-bottom:16px;">Evalúa la capacidad de supervivencia financiera a corto plazo.</div>', unsafe_allow_html=True)

    meses_default = int(st.session_state.get("meses_liquidez", 2))

    meses = st.slider(
        "¿Cuántos meses podría operar el negocio sin generar ventas?",
        min_value=0, max_value=18, value=meses_default,
        help="Considera el capital disponible, reservas y líneas de crédito accesibles."
    )

    resultado = calcular_score_liquidez(meses)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value" style="color:{resultado['color']}">{meses}</div>
            <div class="kpi-label">Meses de reserva</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value" style="color:{resultado['color']}">{resultado['nivel']}</div>
            <div class="kpi-label">Clasificación</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{resultado['score']}</div>
            <div class="kpi-label">Score Liquidez / 100</div>
        </div>""", unsafe_allow_html=True)

    # Escala visual
    niveles = [
        ("0", "Sin reserva", "#ef4444", meses == 0),
        ("1–2", "Riesgo Alto", "#f97316", 1 <= meses <= 2),
        ("3–5", "Riesgo Medio", "#f59e0b", 3 <= meses <= 5),
        ("6+", "Bajo Riesgo", "#22c55e", meses >= 6),
    ]
    st.markdown("<br>", unsafe_allow_html=True)
    cols = st.columns(4)
    for col, (rng, lbl, clr, activo) in zip(cols, niveles):
        with col:
            border = f"2px solid {clr}" if activo else "1px solid rgba(255,255,255,0.08)"
            bg = f"rgba({','.join(str(int(clr[i:i+2], 16)) for i in (1,3,5))},0.15)" if activo else "rgba(17,24,39,0.5)"
            st.markdown(f"""<div style="border:{border}; background:{bg}; border-radius:10px; padding:14px; text-align:center;">
                <div style="font-size:1.2rem; font-weight:700; color:{clr};">{rng} meses</div>
                <div style="color:#94a3b8; font-size:0.78rem; margin-top:4px;">{lbl}</div>
                {"<div style='color:"+clr+"; font-size:0.8rem; margin-top:6px; font-weight:600;'>◄ Posición actual</div>" if activo else ""}
            </div>""", unsafe_allow_html=True)

    if st.button("Guardar liquidez →", type="primary", use_container_width=True):
        st.session_state["meses_liquidez"] = meses
        st.session_state["resultado_liquidez"] = resultado
        st.success(f"✅ Liquidez registrada: {meses} meses — {resultado['nivel']}")


# ─────────────────────────────────────────────────────────────
# MÓDULO 6 — CAPACIDAD DE CRECIMIENTO
# ─────────────────────────────────────────────────────────────
def render_crecimiento():
    st.markdown('<div class="section-title">🚀 Capacidad de Crecimiento</div>', unsafe_allow_html=True)
    st.markdown('<div style="color:#64748b; font-size:0.85rem; margin-bottom:16px;">Evalúa los activos estratégicos que impulsan o limitan el crecimiento del emprendimiento.</div>', unsafe_allow_html=True)

    activos = [
        ("marca_registrada", "🏷️ Marca registrada (INDECOPI)", 20),
        ("registro_sanitario", "🧪 Registro sanitario (DIGESA/SENASA)", 18),
        ("presencia_digital", "📱 Presencia digital activa (RRSS)", 16),
        ("pagina_web", "🌐 Página web propia", 12),
        ("ventas_fuera_region", "🗺️ Ventas fuera de la región Cusco", 15),
        ("clientes_institucionales", "🏛️ Clientes institucionales (municipios, hoteles, etc.)", 12),
        ("supermercados", "🛒 Distribución en supermercados o tiendas especializadas", 7),
    ]

    checks = {}
    c1, c2 = st.columns(2)
    for i, (key, label, peso) in enumerate(activos):
        with (c1 if i % 2 == 0 else c2):
            default_val = st.session_state.get(key, False)
            checks[key] = st.checkbox(f"{label} *(peso: {peso} pts)*", value=bool(default_val), key=f"crec_{key}")

    resultado = calcular_score_crecimiento(checks)

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{resultado['score']}<span style="font-size:1rem; color:#64748b;">/100</span></div>
            <div class="kpi-label">Score de Crecimiento</div>
            <div class="kpi-delta {'up' if resultado['score'] >= 50 else 'down'}">{resultado['nivel']}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        # Barra de progreso simple
        pct = resultado['score']
        color_barra = "#22c55e" if pct >= 70 else "#f59e0b" if pct >= 40 else "#ef4444"
        st.markdown(f"""
        <div style="background:rgba(17,24,39,0.7); border:1px solid rgba(255,255,255,0.08); border-radius:12px; padding:20px 22px;">
            <div style="font-size:0.75rem; color:#64748b; text-transform:uppercase; letter-spacing:1px; margin-bottom:10px;">Potencial de Crecimiento</div>
            <div style="background:rgba(255,255,255,0.07); border-radius:6px; height:14px; overflow:hidden;">
                <div style="background:{color_barra}; width:{pct}%; height:100%; border-radius:6px; transition:width 0.5s;"></div>
            </div>
            <div style="display:flex; justify-content:space-between; margin-top:6px;">
                <span style="color:#64748b; font-size:0.72rem;">Sin activos</span>
                <span style="color:{color_barra}; font-size:0.82rem; font-weight:600;">{pct} / 100</span>
                <span style="color:#64748b; font-size:0.72rem;">Alto potencial</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if st.button("Guardar evaluación →", type="primary", use_container_width=True):
        for k, v in checks.items():
            st.session_state[k] = v
        st.session_state["resultado_crecimiento"] = resultado
        st.success(f"✅ Evaluación guardada — {resultado['nivel']} ({resultado['score']} pts)")


# ─────────────────────────────────────────────────────────────
# MÓDULO 7 — DASHBOARD & ISE
# ─────────────────────────────────────────────────────────────
def render_dashboard():
    st.markdown("""
    <div class="main-header">
        <div class="badge">Dashboard Ejecutivo</div>
        <h1>Índice de Salud Emprendedora</h1>
        <div class="tagline">Diagnóstico estratégico 360° del emprendimiento</div>
    </div>
    """, unsafe_allow_html=True)

    # Recopilar resultados calculados o calcular con datos de sesión
    nombre = st.session_state.get("nombre", "Emprendimiento sin nombre")
    ventas = st.session_state.get("ventas_mensuales", [])
    canales = st.session_state.get("canales", {})
    productos = st.session_state.get("productos", {})
    meses_liq = int(st.session_state.get("meses_liquidez", 0))
    datos_crec = {k: st.session_state.get(k, False) for k in
                  ["marca_registrada","registro_sanitario","presencia_digital",
                   "pagina_web","ventas_fuera_region","clientes_institucionales","supermercados"]}

    # Calcular si hay datos
    if not ventas or sum(ventas) == 0:
        st.warning("⚠️ No hay datos de ventas. Completa primero los módulos anteriores o carga el caso Yunka Chifles.")
        return

    res_ventas = calcular_tendencia_ventas(ventas)
    res_canales = calcular_indice_dependencia(canales) if canales else {"score": 50, "canal_dominante": "N/A", "participacion_max": 0, "alerta": False, "idc": 0}
    res_div = calcular_indice_diversificacion(productos) if productos else {"score": 50, "id_pct": 0, "hhi": 1, "producto_dominante": "N/A", "participacion_max": 0, "alerta": False, "num_productos": 0}
    res_liq = calcular_score_liquidez(meses_liq)
    res_crec = calcular_score_crecimiento(datos_crec)

    res_ise = calcular_ise(
        res_ventas["score"],
        res_canales["score"],
        res_div["score"],
        res_liq["score"],
        res_crec["score"],
    )

    # Guardar en sesión para el módulo IA
    st.session_state["resultado_ventas"] = res_ventas
    st.session_state["resultado_canales"] = res_canales
    st.session_state["resultado_diversificacion"] = res_div
    st.session_state["resultado_liquidez"] = res_liq
    st.session_state["resultado_crecimiento"] = res_crec
    st.session_state["resultado_ise"] = res_ise

    # ── Fila 1: ISE + KPIs ──
    col_ise, col_kpis = st.columns([1, 2])

    with col_ise:
        st.markdown(f"""
        <div class="semaphore-container">
            <div style="font-size:0.7rem; color:#64748b; text-transform:uppercase; letter-spacing:2px; margin-bottom:8px;">Índice de Salud Emprendedora</div>
            <div class="semaphore-score" style="color:{res_ise['color']}">{res_ise['ise']}</div>
            <div class="semaphore-label" style="color:{res_ise['color']}">{res_ise['nivel']}</div>
            <div style="font-size:2rem; margin-top:8px;">{res_ise['emoji']}</div>
            <div style="color:#64748b; font-size:0.8rem; text-align:center; margin-top:12px; line-height:1.5;">{res_ise['descripcion']}</div>
        </div>
        """, unsafe_allow_html=True)
        st.plotly_chart(fig_ise_gauge(res_ise["ise"], res_ise["color"]), use_container_width=True)

    with col_kpis:
        st.markdown(f'<div style="font-weight:600; color:#94a3b8; font-size:0.8rem; margin-bottom:12px; text-transform:uppercase; letter-spacing:1px;">🏢 {nombre} · {st.session_state.get("distrito","")}, {st.session_state.get("provincia","")}</div>', unsafe_allow_html=True)

        kpi_data = [
            ("Tendencia Ventas", res_ventas["tendencia"], f"S/{res_ventas['promedio_mensual']:,.0f}/mes", "neutral"),
            ("Canal Dominante", f"{res_canales['canal_dominante']}", f"{res_canales['participacion_max']}% participación", "down" if res_canales["alerta"] else "up"),
            ("Diversificación (HHI)", f"{res_div['id_pct']}%", f"Productos: {res_div['num_productos']}", "up" if res_div['id_pct'] > 50 else "down"),
            ("Liquidez Operativa", f"{meses_liq} meses", res_liq["nivel"], "up" if meses_liq >= 3 else "down"),
            ("Capacidad Crecimiento", f"{res_crec['score']}/100", res_crec["nivel"], "up" if res_crec["score"] >= 50 else "down"),
            ("ISE Final", f"{res_ise['ise']}", res_ise["nivel"], "up" if res_ise["ise"] >= 70 else "down" if res_ise["ise"] <= 40 else "neutral"),
        ]
        r1, r2, r3 = st.columns(3)
        cols_kpi = [r1, r2, r3, r1, r2, r3]
        for col, (lbl, val, delta, clr) in zip(cols_kpi, kpi_data):
            with col:
                st.markdown(f"""<div class="kpi-card" style="margin-bottom:10px;">
                    <div class="kpi-value" style="font-size:1.2rem;">{val}</div>
                    <div class="kpi-label">{lbl}</div>
                    <div class="kpi-delta {clr}">{delta}</div>
                </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── Fila 2: Gráficos ──
    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(fig_ventas(ventas, res_ventas["y_pred"], res_ventas["tendencia"]), use_container_width=True)
    with col_b:
        if canales:
            st.plotly_chart(fig_canales(canales, res_canales["canal_dominante"]), use_container_width=True)

    col_c, col_d = st.columns(2)
    with col_c:
        scores_radar = {
            "Ventas": res_ventas["score"],
            "Canales": res_canales["score"],
            "Diversificación": res_div["score"],
            "Liquidez": res_liq["score"],
            "Crecimiento": res_crec["score"],
        }
        st.plotly_chart(fig_radar(scores_radar), use_container_width=True)
    with col_d:
        if productos:
            st.plotly_chart(fig_productos(productos), use_container_width=True)

    # ── Desglose ISE ──
    st.plotly_chart(fig_desglose_ise(res_ise["desglose"], res_ise["color"]), use_container_width=True)

    # ── Alertas ──
    st.markdown('<div class="section-title">⚡ Panel de Alertas</div>', unsafe_allow_html=True)
    alertas = []
    if res_canales.get("alerta"):
        alertas.append(("high", f"🚨 Dependencia comercial crítica: {res_canales['canal_dominante']} = {res_canales['participacion_max']}%"))
    if res_div.get("alerta"):
        alertas.append(("medium", f"⚠️ Alta concentración de producto: {res_div['producto_dominante']} = {res_div['participacion_max']}%"))
    if meses_liq < 2:
        alertas.append(("high", f"🚨 Liquidez crítica: solo {meses_liq} meses de reserva"))
    elif meses_liq < 4:
        alertas.append(("medium", f"⚠️ Liquidez moderada: {meses_liq} meses de reserva"))
    if res_ventas["variacion_pct"] < -15:
        alertas.append(("high", f"🚨 Caída de ventas: {res_ventas['variacion_pct']}% de variación"))
    if res_crec["score"] < 30:
        alertas.append(("medium", "⚠️ Escasos activos estratégicos para el crecimiento"))
    if not alertas:
        alertas.append(("low", "✅ No se detectaron alertas críticas. El emprendimiento opera dentro de parámetros saludables."))

    for nivel, msg in alertas:
        st.markdown(f'<div class="alert-{nivel}">{msg}</div><br>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# MÓDULO 8 — DIAGNÓSTICO IA
# ─────────────────────────────────────────────────────────────
def render_diagnostico_ia():
    st.markdown("""
    <div class="main-header">
        <div class="badge">Inteligencia Artificial · Claude</div>
        <h1>🤖 Diagnóstico Estratégico IA</h1>
        <div class="tagline">Análisis generado por IA basado en todos los indicadores calculados</div>
    </div>
    """, unsafe_allow_html=True)

    res_ise = st.session_state.get("resultado_ise")
    res_ventas = st.session_state.get("resultado_ventas")

    if not res_ise or not res_ventas:
        st.warning("⚠️ Primero genera el Dashboard & ISE para poder ejecutar el diagnóstico de IA.")
        return

    datos_emp = {
        "nombre": st.session_state.get("nombre", "Emprendimiento"),
        "sector": st.session_state.get("sector", "N/A"),
        "distrito": st.session_state.get("distrito", "N/A"),
        "provincia": st.session_state.get("provincia", "N/A"),
        "tiempo_operacion": st.session_state.get("tiempo_operacion", 0),
        "num_trabajadores": st.session_state.get("num_trabajadores", 0),
        "num_socios": st.session_state.get("num_socios", 0),
        "marca_registrada": st.session_state.get("marca_registrada", False),
        "registro_sanitario": st.session_state.get("registro_sanitario", False),
        "presencia_digital": st.session_state.get("presencia_digital", False),
        "pagina_web": st.session_state.get("pagina_web", False),
        "ventas_fuera_region": st.session_state.get("ventas_fuera_region", False),
        "clientes_institucionales": st.session_state.get("clientes_institucionales", False),
        "supermercados": st.session_state.get("supermercados", False),
    }

    st.markdown(f"""
    <div style="background:rgba(17,24,39,0.5); border:1px solid rgba(99,102,241,0.2); border-radius:8px; padding:14px 18px; margin-bottom:12px;">
        <span style="color:#818cf8; font-weight:600;">Emprendimiento:</span> <span style="color:#f1f5f9;">{datos_emp['nombre']}</span>
        &nbsp;&nbsp;·&nbsp;&nbsp;
        <span style="color:#818cf8; font-weight:600;">ISE:</span> <span style="color:{res_ise['color']}; font-weight:700;">{res_ise['ise']}/100 — {res_ise['nivel']}</span>
    </div>
    """, unsafe_allow_html=True)

    col_key, col_btn = st.columns([2,1])
    with col_key:
        api_key_input = st.text_input(
            "🔑 Clave API de Anthropic Claude (opcional)",
            value=st.session_state.get("api_key", ""),
            type="password",
            placeholder="sk-ant-... (opcional, deja vacío para diagnóstico automático)",
            help="Opcional: obtén tu clave en console.anthropic.com. Si no tienes, el sistema genera el diagnóstico automáticamente según el sector del negocio.",
        )
        if api_key_input:
            st.session_state["api_key"] = api_key_input
    with col_btn:
        generar = st.button("🤖 Generar diagnóstico", type="primary", use_container_width=True)

    if generar or st.session_state.get("diagnostico_ia"):
        if generar:
            with st.spinner("Consultando IA estratégica..."):
                resultado_ia = generar_diagnostico_ia(
                    datos_emp,
                    {
                        "ise": res_ise,
                        "ventas": res_ventas,
                        "canales": st.session_state.get("resultado_canales", {}),
                        "diversificacion": st.session_state.get("resultado_diversificacion", {}),
                        "liquidez": st.session_state.get("resultado_liquidez", {}),
                        "crecimiento": st.session_state.get("resultado_crecimiento", {}),
                    }
                )
            st.session_state["diagnostico_ia"] = resultado_ia

        diagnostico = st.session_state.get("diagnostico_ia", "")
        if diagnostico:
            st.markdown(f'<div class="ai-output">{diagnostico}</div>', unsafe_allow_html=True)

            st.markdown("---")
            st.markdown('<div style="color:#64748b; font-size:0.78rem; text-align:center;">Diagnóstico generado por STARTCHECK IA · Powered by Anthropic Claude · Uso académico y orientativo</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# MAIN — ROUTER DE MÓDULOS
# ─────────────────────────────────────────────────────────────
def main():
    modulo = render_sidebar()

    if "🏠" in modulo:
        render_inicio()
    elif "Perfil" in modulo:
        render_perfil()
    elif "Ventas" in modulo:
        render_ventas()
    elif "Dependencia" in modulo:
        render_canales()
    elif "Diversificación" in modulo:
        render_diversificacion()
    elif "Liquidez" in modulo:
        render_liquidez()
    elif "Capacidad" in modulo:
        render_crecimiento()
    elif "Dashboard" in modulo:
        render_dashboard()
    elif "IA" in modulo:
        render_diagnostico_ia()


if __name__ == "__main__":
    main()

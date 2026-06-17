import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="AgroInterpreta - Suelo, Foliar y Raíces",
    page_icon="🌱",
    layout="wide"
)

# =============================================================
# APP: AgroInterpreta
# Cultivo base: arándano (Vaccinium spp.)
# Uso académico: interpreta resultados de análisis de suelo, foliar y raíces.
# Nota: Los rangos son referenciales y deben ajustarse al método del laboratorio,
# variedad, edad del cultivo, zona y criterio técnico del docente/laboratorio.
# =============================================================

FOLIAR_RANGES = {
    "N":  {"nombre": "Nitrógeno", "unit": "%",   "low": 1.40, "high": 2.20, "tipo": "macro", "def": "Bajo vigor, hojas verde pálido o amarillentas, menor brotación.", "exc": "Crecimiento vegetativo excesivo, tejidos tiernos y mayor sensibilidad a estrés."},
    "P":  {"nombre": "Fósforo", "unit": "%",     "low": 0.08, "high": 0.20, "tipo": "macro", "def": "Menor crecimiento radicular, brotación lenta y posible coloración rojiza/púrpura.", "exc": "Puede inducir desequilibrios con Zn, Fe o micronutrientes."},
    "K":  {"nombre": "Potasio", "unit": "%",     "low": 0.40, "high": 0.55, "tipo": "macro", "def": "Menor llenado de fruto, bordes foliares débiles o necrosis marginal.", "exc": "Puede reducir la absorción de Mg y Ca."},
    "Ca": {"nombre": "Calcio", "unit": "%",      "low": 0.40, "high": 0.80, "tipo": "macro", "def": "Menor firmeza de tejido, brotes débiles y baja calidad de fruto.", "exc": "Puede indicar pH alto o antagonismo con Mg/K."},
    "Mg": {"nombre": "Magnesio", "unit": "%",    "low": 0.10, "high": 0.25, "tipo": "macro", "def": "Clorosis intervenal en hojas adultas, posible enrojecimiento del margen.", "exc": "Puede relacionarse con exceso de encalado o desbalance catiónico."},
    "S":  {"nombre": "Azufre", "unit": "%",      "low": 0.10, "high": 0.16, "tipo": "macro", "def": "Clorosis general parecida a deficiencia de N, especialmente en hojas jóvenes.", "exc": "Puede contribuir a salinidad o acidificación excesiva si se aplica sin control."},
    "Mn": {"nombre": "Manganeso", "unit": "ppm", "low": 100,  "high": 300,  "tipo": "micro", "def": "Clorosis intervenal y bajo crecimiento; suele aumentar el problema con pH alto.", "exc": "Riesgo de toxicidad en suelos muy ácidos; manchas o necrosis en casos severos."},
    "B":  {"nombre": "Boro", "unit": "ppm",       "low": 30,   "high": 80,   "tipo": "micro", "def": "Brotes deformes, muerte de puntos de crecimiento y mala floración.", "exc": "Toxicidad en hojas, necrosis marginal; margen de seguridad estrecho."},
    "Fe": {"nombre": "Hierro", "unit": "ppm",     "low": 45,   "high": 300,  "tipo": "micro", "def": "Clorosis intervenal en hojas jóvenes, común cuando el pH es alto o hay raíces dañadas.", "exc": "Puede presentarse en suelos muy ácidos o mal drenados."},
    "Zn": {"nombre": "Zinc", "unit": "ppm",       "low": 8,    "high": 20,   "tipo": "micro", "def": "Hojas pequeñas, entrenudos cortos y brotes débiles.", "exc": "Puede causar antagonismo con otros micronutrientes."},
    "Cu": {"nombre": "Cobre", "unit": "ppm",      "low": 3,    "high": 10,   "tipo": "micro", "def": "Clorosis intervenal, puntas débiles y muerte regresiva de brotes.", "exc": "Toxicidad radicular y acumulación por uso repetido de productos cúpricos."}
}

SOIL_RANGES = {
    "pH": {"nombre": "pH", "unit": "", "low": 4.5, "high": 5.2, "critical_low": 4.0, "critical_high": 5.5, "tipo": "reaccion", "def": "Por debajo de 4.0 puede aumentar toxicidad de Mn/Al y bajar Ca/Mg.", "exc": "Por encima de 5.5 baja la disponibilidad de Fe, Mn, Zn y Cu en arándano."},
    "CE": {"nombre": "Conductividad eléctrica", "unit": "dS/m", "low": 0.0, "high": 1.0, "critical_low": 0.0, "critical_high": 1.5, "tipo": "salinidad", "def": "Muy baja salinidad no suele ser problema, pero puede indicar baja fertilidad soluble.", "exc": "El arándano es sensible a sales; CE alta puede dañar raíces finas."},
    "MO": {"nombre": "Materia orgánica", "unit": "%", "low": 4.0, "high": 15.0, "critical_low": 2.0, "critical_high": 20.0, "tipo": "suelo", "def": "Baja materia orgánica reduce retención de humedad, aireación y actividad microbiana.", "exc": "Valores muy altos pueden alterar salinidad, humedad y disponibilidad de nutrientes."},
    "P":  {"nombre": "Fósforo disponible", "unit": "ppm", "low": 40, "high": 80, "critical_low": 20, "critical_high": 120, "tipo": "macro", "def": "Bajo P limita energía, raíces y establecimiento.", "exc": "Exceso de P puede bloquear Zn, Fe y otros micronutrientes."},
    "K":  {"nombre": "Potasio intercambiable", "unit": "ppm", "low": 50, "high": 150, "critical_low": 30, "critical_high": 250, "tipo": "macro", "def": "Bajo K reduce calidad de fruto y tolerancia a estrés.", "exc": "Exceso de K puede reducir absorción de Mg y Ca."},
    "Mg": {"nombre": "Magnesio", "unit": "ppm", "low": 40, "high": 120, "critical_low": 20, "critical_high": 200, "tipo": "macro", "def": "Bajo Mg causa clorosis intervenal en hojas adultas.", "exc": "Exceso de Mg puede indicar desbalance catiónico o pH elevado."},
    "Ca": {"nombre": "Calcio", "unit": "ppm", "low": 250, "high": 1200, "critical_low": 150, "critical_high": 2000, "tipo": "macro", "def": "Bajo Ca afecta firmeza de tejido y estructura del suelo.", "exc": "Exceso de Ca puede elevar pH y limitar Fe/Mn/Zn."},
    "S":  {"nombre": "Azufre disponible", "unit": "ppm", "low": 10, "high": 40, "critical_low": 5, "critical_high": 80, "tipo": "macro", "def": "Bajo S puede provocar clorosis general y menor síntesis proteica.", "exc": "Alto S puede aumentar sales o acidificar si se maneja mal."},
    "Fe": {"nombre": "Hierro", "unit": "ppm", "low": 5, "high": 50, "critical_low": 2, "critical_high": 100, "tipo": "micro", "def": "Bajo Fe o pH alto causa clorosis en hojas jóvenes.", "exc": "Alto Fe puede aparecer en suelos muy ácidos o saturados."},
    "Mn": {"nombre": "Manganeso", "unit": "ppm", "low": 5, "high": 50, "critical_low": 2, "critical_high": 100, "tipo": "micro", "def": "Bajo Mn se asocia a pH alto y clorosis intervenal.", "exc": "Alto Mn puede ser tóxico en pH muy ácido."},
    "Zn": {"nombre": "Zinc", "unit": "ppm", "low": 1, "high": 5, "critical_low": 0.5, "critical_high": 15, "tipo": "micro", "def": "Bajo Zn causa hojas pequeñas y entrenudos cortos.", "exc": "Alto Zn puede generar toxicidad o antagonismos."},
    "Cu": {"nombre": "Cobre", "unit": "ppm", "low": 0.2, "high": 2.0, "critical_low": 0.1, "critical_high": 10.0, "tipo": "micro", "def": "Bajo Cu causa brotes débiles y clorosis.", "exc": "Alto Cu puede afectar raíces y microorganismos del suelo."},
    "B":  {"nombre": "Boro", "unit": "ppm", "low": 0.5, "high": 1.0, "critical_low": 0.2, "critical_high": 2.0, "tipo": "micro", "def": "Bajo B afecta brotes, floración y crecimiento de tejidos nuevos.", "exc": "Alto B puede ser tóxico; aplicar solo con análisis confirmado."}
}

ROOT_RANGES = {
    "raices_activas": {"nombre": "Raíces activas blancas o café claras", "unit": "%", "low": 60, "high": 100},
    "necrosis": {"nombre": "Raíces con necrosis/pudrición", "unit": "%", "low": 0, "high": 20},
    "densidad": {"nombre": "Densidad de raíces finas", "unit": "escala 0-5", "low": 3, "high": 5},
    "profundidad": {"nombre": "Profundidad efectiva de raíces", "unit": "cm", "low": 20, "high": 45}
}


def evaluar_rango(valor, low, high, critical_low=None, critical_high=None):
    if valor is None:
        return "Sin dato", "No se ingresó valor.", 0
    critical_low = low if critical_low is None else critical_low
    critical_high = high if critical_high is None else critical_high
    if valor < critical_low:
        return "Muy bajo", "Déficit crítico o condición limitante.", 2
    if valor < low:
        return "Bajo", "Por debajo del rango recomendado.", 1
    if low <= valor <= high:
        return "Adecuado", "Dentro del rango referencial.", 0
    if valor <= critical_high:
        return "Alto", "Por encima del rango recomendado; vigilar antagonismos o toxicidad.", 1
    return "Muy alto", "Exceso crítico; requiere corrección prioritaria.", 2


def color_estado(estado):
    if estado == "Adecuado":
        return "✅"
    if estado in ["Bajo", "Alto"]:
        return "⚠️"
    if estado in ["Muy bajo", "Muy alto"]:
        return "🚨"
    return "—"


def interpretar_elementos(valores, rangos):
    filas = []
    alertas = []
    puntos = 100
    for clave, info in rangos.items():
        valor = valores.get(clave)
        estado, lectura, penalidad = evaluar_rango(
            valor,
            info["low"],
            info["high"],
            info.get("critical_low"),
            info.get("critical_high")
        )
        puntos -= penalidad * 6
        detalle = info["def"] if estado in ["Bajo", "Muy bajo"] else info["exc"] if estado in ["Alto", "Muy alto"] else "El parámetro se encuentra en equilibrio referencial."
        filas.append({
            "Elemento/parámetro": f"{info['nombre']} ({clave})",
            "Valor": valor,
            "Unidad": info["unit"],
            "Rango adecuado": f"{info['low']} - {info['high']}",
            "Estado": f"{color_estado(estado)} {estado}",
            "Interpretación": detalle
        })
        if estado != "Adecuado":
            alertas.append(f"{clave}: {estado}. {detalle}")
    puntos = max(0, min(100, puntos))
    return pd.DataFrame(filas), alertas, puntos


def interpretar_raices(raices_activas, necrosis, densidad, profundidad, olor, pudricion, drenaje):
    filas = []
    alertas = []
    puntos = 100

    estado, _, pen = evaluar_rango(raices_activas, 60, 100, 40, 100)
    # Para raíces activas, valores altos son positivos, por eso no castigamos alto.
    if raices_activas >= 60:
        estado, pen = "Adecuado", 0
    elif raices_activas >= 40:
        estado, pen = "Bajo", 1
    else:
        estado, pen = "Muy bajo", 2
    puntos -= pen * 12
    filas.append({"Parámetro": "Raíces activas blancas o café claras", "Valor": raices_activas, "Unidad": "%", "Estado": f"{color_estado(estado)} {estado}", "Interpretación": "Indica capacidad de absorción de agua y nutrientes."})
    if estado != "Adecuado":
        alertas.append("Bajo porcentaje de raíces activas: puede existir estrés por compactación, salinidad, exceso de humedad, plagas o pudrición radicular.")

    if necrosis <= 20:
        estado, pen = "Adecuado", 0
    elif necrosis <= 40:
        estado, pen = "Alto", 1
    else:
        estado, pen = "Muy alto", 2
    puntos -= pen * 15
    filas.append({"Parámetro": "Raíces con necrosis/pudrición", "Valor": necrosis, "Unidad": "%", "Estado": f"{color_estado(estado)} {estado}", "Interpretación": "Valores altos reducen absorción y pueden indicar pudrición radicular."})
    if estado != "Adecuado":
        alertas.append("Necrosis radicular elevada: revisar drenaje, exceso de riego y presencia de pudriciones como Phytophthora.")

    if densidad >= 3:
        estado, pen = "Adecuado", 0
    elif densidad >= 2:
        estado, pen = "Bajo", 1
    else:
        estado, pen = "Muy bajo", 2
    puntos -= pen * 10
    filas.append({"Parámetro": "Densidad de raíces finas", "Valor": densidad, "Unidad": "0-5", "Estado": f"{color_estado(estado)} {estado}", "Interpretación": "Las raíces finas son las más importantes para absorción nutricional."})
    if estado != "Adecuado":
        alertas.append("Densidad baja de raíces finas: puede limitar la respuesta a fertilización.")

    if 20 <= profundidad <= 45:
        estado, pen = "Adecuado", 0
    elif profundidad < 20:
        estado, pen = "Bajo", 1
    else:
        estado, pen = "Alto", 1
    puntos -= pen * 6
    filas.append({"Parámetro": "Profundidad efectiva de raíces", "Valor": profundidad, "Unidad": "cm", "Estado": f"{color_estado(estado)} {estado}", "Interpretación": "El arándano presenta sistema radical fino y superficial; profundidad baja puede indicar compactación o mal establecimiento."})

    if olor == "Fétido" or pudricion == "Sí":
        puntos -= 15
        alertas.append("Olor fétido o pudrición visible: condición compatible con baja oxigenación y posible pudrición radicular.")
    if drenaje == "Malo / encharcado":
        puntos -= 15
        alertas.append("Drenaje deficiente: aumenta el riesgo de daño radicular y pudriciones, especialmente en arándano.")

    puntos = max(0, min(100, puntos))
    return pd.DataFrame(filas), alertas, puntos


def diagnostico_integrado(suelo, foliar, alertas_suelo, alertas_foliar, alertas_raiz):
    texto = []
    ph = suelo.get("pH", 0)
    k_suelo = suelo.get("K", 0)
    mg_foliar = foliar.get("Mg", 0)
    fe_foliar = foliar.get("Fe", 0)
    p_foliar = foliar.get("P", 0)
    n_foliar = foliar.get("N", 0)

    if ph > 5.5 and fe_foliar < FOLIAR_RANGES["Fe"]["low"]:
        texto.append("La deficiencia foliar de Fe coincide con pH alto; el problema principal puede ser baja disponibilidad por pH, no necesariamente falta total de Fe en el suelo.")
    if ph > 5.5:
        texto.append("El pH está por encima del rango ideal para arándano; se reduce la disponibilidad de Fe, Mn, Zn y Cu, y aumenta el riesgo de clorosis.")
    if ph < 4.0:
        texto.append("El pH es demasiado ácido; puede aumentar la toxicidad de Mn/Al y reducir Ca y Mg disponibles.")
    if k_suelo > SOIL_RANGES["K"]["high"] and mg_foliar < FOLIAR_RANGES["Mg"]["low"]:
        texto.append("Existe posible antagonismo K-Mg: el K alto en suelo puede estar reduciendo la absorción de Mg.")
    if p_foliar < FOLIAR_RANGES["P"]["low"]:
        texto.append("El P foliar bajo puede afectar raíces, energía metabólica y establecimiento del cultivo; conviene revisar pH, humedad y fuente de fósforo.")
    if n_foliar < FOLIAR_RANGES["N"]["low"]:
        texto.append("El N foliar bajo indica limitación de crecimiento vegetativo; antes de aumentar dosis, revisar raíces, humedad y forma nitrogenada usada.")
    if alertas_raiz:
        texto.append("Las alertas radiculares sugieren que la fertilización puede no ser eficiente si primero no se corrige drenaje, oxigenación o daño de raíces finas.")
    if not texto and not alertas_suelo and not alertas_foliar and not alertas_raiz:
        texto.append("El sistema suelo-planta-raíz se interpreta como equilibrado dentro de los rangos referenciales usados por la aplicación.")
    return texto


def crear_reporte(datos_generales, df_suelo, df_foliar, df_raiz, diag, recs, puntajes):
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    texto = []
    texto.append("INFORME TÉCNICO DE INTERPRETACIÓN DE ANÁLISIS DE SUELO, FOLIAR Y RAÍCES")
    texto.append("=" * 78)
    texto.append(f"Fecha de generación: {fecha}")
    for k, v in datos_generales.items():
        texto.append(f"{k}: {v}")
    texto.append("")
    texto.append("1. RESUMEN DE PUNTAJES")
    texto.append(f"- Suelo: {puntajes['suelo']}/100")
    texto.append(f"- Foliar: {puntajes['foliar']}/100")
    texto.append(f"- Raíces: {puntajes['raices']}/100")
    texto.append(f"- Índice integral: {puntajes['integral']}/100")
    texto.append("")
    texto.append("2. INTERPRETACIÓN DE SUELO")
    texto.append(df_suelo.to_string(index=False))
    texto.append("")
    texto.append("3. INTERPRETACIÓN FOLIAR")
    texto.append(df_foliar.to_string(index=False))
    texto.append("")
    texto.append("4. INTERPRETACIÓN DE RAÍCES")
    texto.append(df_raiz.to_string(index=False))
    texto.append("")
    texto.append("5. DIAGNÓSTICO INTEGRADO")
    for i, d in enumerate(diag, 1):
        texto.append(f"{i}. {d}")
    texto.append("")
    texto.append("6. RECOMENDACIONES TÉCNICAS")
    for i, r in enumerate(recs, 1):
        texto.append(f"{i}. {r}")
    texto.append("")
    texto.append("7. NOTA TÉCNICA")
    texto.append("Los rangos son referenciales para uso académico. La interpretación final debe ajustarse al método del laboratorio, edad del cultivo, variedad, etapa fenológica, historial de fertilización y condiciones locales.")
    return "\n".join(texto)


st.title("🌱 AgroInterpreta")
st.subheader("Aplicativo para interpretar análisis de suelo, foliar y raíces en arándano")

st.info("Esta app automatiza la lectura de resultados, clasifica cada elemento como bajo, adecuado o alto, y genera un esquema de informe técnico. Cultivo base: arándano (*Vaccinium* spp.).")

with st.sidebar:
    st.header("Información técnica")
    st.write("**Cultivo:** arándano")
    st.write("**Módulos:** suelo, foliar, raíces e informe")
    st.write("**Advertencia:** los rangos son referenciales y pueden variar según laboratorio, método de extracción y zona.")
    st.markdown("---")
    st.write("**Fuentes base usadas para rangos foliares y criterios:**")
    st.caption("Oregon State University Extension; MSU Extension; UF/IFAS Extension; PNW Plant Disease Management Handbook.")

st.markdown("## Datos generales del informe")
colg1, colg2, colg3 = st.columns(3)
with colg1:
    productor = st.text_input("Nombre del productor/estudiante", "Daniela Martínez")
    cultivo = st.text_input("Cultivo", "Arándano")
with colg2:
    lote = st.text_input("Lote o zona", "Machala - El Oro")
    edad = st.text_input("Edad/etapa del cultivo", "Establecido / producción")
with colg3:
    laboratorio = st.text_input("Laboratorio", "No especificado")
    fecha_muestreo = st.date_input("Fecha de muestreo")

st.markdown("---")

with st.expander("📌 Tabla de parámetros foliares usados por la app", expanded=False):
    tabla_foliar = pd.DataFrame([
        {"Elemento": f"{v['nombre']} ({k})", "Unidad": v["unit"], "Rango adecuado": f"{v['low']} - {v['high']}", "Tipo": v["tipo"]}
        for k, v in FOLIAR_RANGES.items()
    ])
    st.dataframe(tabla_foliar, use_container_width=True)

with st.expander("📌 Tabla de parámetros de suelo usados por la app", expanded=False):
    tabla_suelo = pd.DataFrame([
        {"Parámetro": f"{v['nombre']} ({k})", "Unidad": v["unit"], "Rango adecuado": f"{v['low']} - {v['high']}", "Tipo": v["tipo"]}
        for k, v in SOIL_RANGES.items()
    ])
    st.dataframe(tabla_suelo, use_container_width=True)

# ===================== FORMULARIOS =====================

tab1, tab2, tab3, tab4 = st.tabs(["1. Suelo", "2. Foliar", "3. Raíces", "4. Informe"])

with tab1:
    st.header("Análisis de suelo")
    st.caption("Ingrese los resultados del laboratorio. En nutrientes de suelo se usan rangos referenciales; confirme si el laboratorio reporta otro método.")
    suelo_valores = {}
    cols = st.columns(3)
    keys = list(SOIL_RANGES.keys())
    defaults = {"pH": 5.0, "CE": 0.6, "MO": 5.0, "P": 45.0, "K": 80.0, "Mg": 50.0, "Ca": 500.0, "S": 15.0, "Fe": 20.0, "Mn": 20.0, "Zn": 2.0, "Cu": 0.8, "B": 0.7}
    for i, key in enumerate(keys):
        info = SOIL_RANGES[key]
        with cols[i % 3]:
            suelo_valores[key] = st.number_input(
                f"{info['nombre']} ({key}) [{info['unit']}]",
                min_value=0.0,
                max_value=5000.0,
                value=float(defaults[key]),
                step=0.1,
                key=f"soil_{key}"
            )
    df_suelo, alertas_suelo, puntaje_suelo = interpretar_elementos(suelo_valores, SOIL_RANGES)
    st.markdown("### Resultado interpretado")
    st.dataframe(df_suelo, use_container_width=True)
    st.metric("Puntaje de suelo", f"{puntaje_suelo}/100")

with tab2:
    st.header("Análisis foliar")
    st.caption("Ingrese los valores foliares en base seca. Macros en %, micros en ppm.")
    foliar_valores = {}
    cols = st.columns(3)
    fdefaults = {"N": 1.8, "P": 0.12, "K": 0.48, "Ca": 0.55, "Mg": 0.16, "S": 0.12, "Mn": 180.0, "B": 45.0, "Fe": 90.0, "Zn": 12.0, "Cu": 5.0}
    for i, key in enumerate(FOLIAR_RANGES.keys()):
        info = FOLIAR_RANGES[key]
        with cols[i % 3]:
            step = 0.01 if info["unit"] == "%" else 1.0
            foliar_valores[key] = st.number_input(
                f"{info['nombre']} ({key}) [{info['unit']}]",
                min_value=0.0,
                max_value=1000.0,
                value=float(fdefaults[key]),
                step=step,
                key=f"foliar_{key}"
            )
    df_foliar, alertas_foliar, puntaje_foliar = interpretar_elementos(foliar_valores, FOLIAR_RANGES)
    st.markdown("### Resultado interpretado")
    st.dataframe(df_foliar, use_container_width=True)
    st.metric("Puntaje foliar", f"{puntaje_foliar}/100")

with tab3:
    st.header("Análisis de raíces")
    st.caption("Evalúa raíces activas, necrosis, densidad de raíces finas, profundidad y señales de pudrición.")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        raices_activas = st.slider("Raíces activas blancas/café claras (%)", 0, 100, 70)
    with c2:
        necrosis = st.slider("Raíces con necrosis o pudrición (%)", 0, 100, 10)
    with c3:
        densidad = st.slider("Densidad de raíces finas (0 a 5)", 0, 5, 4)
    with c4:
        profundidad = st.number_input("Profundidad efectiva de raíces (cm)", 0.0, 100.0, 25.0, 1.0)

    c5, c6, c7 = st.columns(3)
    with c5:
        olor = st.selectbox("Olor de raíces", ["Normal", "Fétido"])
    with c6:
        pudricion = st.selectbox("Pudrición visible", ["No", "Sí"])
    with c7:
        drenaje = st.selectbox("Condición de drenaje", ["Bueno", "Regular", "Malo / encharcado"])

    df_raiz, alertas_raiz, puntaje_raiz = interpretar_raices(raices_activas, necrosis, densidad, profundidad, olor, pudricion, drenaje)
    st.markdown("### Resultado interpretado")
    st.dataframe(df_raiz, use_container_width=True)
    st.metric("Puntaje de raíces", f"{puntaje_raiz}/100")

with tab4:
    st.header("Informe técnico automático")
    df_suelo, alertas_suelo, puntaje_suelo = interpretar_elementos(suelo_valores, SOIL_RANGES)
    df_foliar, alertas_foliar, puntaje_foliar = interpretar_elementos(foliar_valores, FOLIAR_RANGES)
    df_raiz, alertas_raiz, puntaje_raiz = interpretar_raices(raices_activas, necrosis, densidad, profundidad, olor, pudricion, drenaje)
    indice_integral = round((puntaje_suelo * 0.35) + (puntaje_foliar * 0.40) + (puntaje_raiz * 0.25), 1)

    datos_generales = {
        "Productor/estudiante": productor,
        "Cultivo": cultivo,
        "Lote/zona": lote,
        "Edad o etapa": edad,
        "Laboratorio": laboratorio,
        "Fecha de muestreo": str(fecha_muestreo)
    }

    diag = diagnostico_integrado(suelo_valores, foliar_valores, alertas_suelo, alertas_foliar, alertas_raiz)

    recomendaciones = [
        "Corregir primero el pH y el drenaje antes de aumentar fertilización, porque estos factores controlan la disponibilidad real de nutrientes.",
        "Usar fertilizantes con nitrógeno amoniacal cuando se requiera N, evitando excesos que dañen raíces finas.",
        "Realizar seguimiento anual con análisis foliar y comparar siempre con el mismo laboratorio para reducir variaciones por método.",
        "Si hay necrosis radicular o drenaje deficiente, revisar riego, camas elevadas, compactación y posible presencia de pudrición radicular.",
        "No aplicar micronutrientes sin confirmar deficiencia, especialmente B y Cu, porque tienen margen de seguridad reducido."
    ]

    st.markdown("### Resumen del diagnóstico")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Suelo", f"{puntaje_suelo}/100")
    m2.metric("Foliar", f"{puntaje_foliar}/100")
    m3.metric("Raíces", f"{puntaje_raiz}/100")
    m4.metric("Índice integral", f"{indice_integral}/100")

    chart_df = pd.DataFrame({
        "Módulo": ["Suelo", "Foliar", "Raíces", "Integral"],
        "Puntaje": [puntaje_suelo, puntaje_foliar, puntaje_raiz, indice_integral]
    }).set_index("Módulo")
    st.bar_chart(chart_df)

    st.markdown("### Diagnóstico integrado")
    for d in diag:
        st.write("- " + d)

    st.markdown("### Alertas encontradas")
    todas_alertas = alertas_suelo + alertas_foliar + alertas_raiz
    if todas_alertas:
        for a in todas_alertas:
            st.warning(a)
    else:
        st.success("No se detectaron alertas fuera de rango con los parámetros ingresados.")

    st.markdown("### Esquema de informe generado")
    reporte = crear_reporte(
        datos_generales,
        df_suelo,
        df_foliar,
        df_raiz,
        diag,
        recomendaciones,
        {"suelo": puntaje_suelo, "foliar": puntaje_foliar, "raices": puntaje_raiz, "integral": indice_integral}
    )
    st.text_area("Informe para copiar", reporte, height=450)
    st.download_button(
        label="Descargar informe en TXT",
        data=reporte,
        file_name="informe_interpretacion_edafologia.txt",
        mime="text/plain"
    )

st.markdown("---")
st.caption("Aplicativo académico elaborado para automatizar interpretaciones de análisis de suelo, foliar y raíces. No reemplaza el criterio de un laboratorio o asesor agronómico.")

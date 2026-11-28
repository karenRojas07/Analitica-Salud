import os

import joblib
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

UMBRAL_ALERTA = 20  # minutos: por encima de este valor se emite alerta roja
SEDES = ["Sede Centro", "Sede Norte", "Sede Occidente", "Sede Sur"]
PISOS = [1, 2, 3, 4, 5]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
ARCHIVOS_MODELOS = {
    "Lasso": "modelo_espera_lasso.joblib",
    "SVR": "modelo_espera_svr.joblib",
    "GradientBoosting": "modelo_espera_gbr.joblib",
}
MODELO_PRINCIPAL = "GradientBoosting"  # menor error en la prueba (ver notebook, sección 4.3)

st.set_page_config(page_title="Panel Operativo de Sedes", layout="wide")
st.title("🏥 Panel Operativo de Tiempos de Espera en Sala")
st.caption("Grupo 4 · Optimización de tiempos de espera · Modelos: Lasso, SVR y GradientBoosting")


@st.cache_resource
def cargar_modelos():
    carpeta = os.path.dirname(os.path.abspath(__file__))
    return {n: joblib.load(os.path.join(carpeta, f)) for n, f in ARCHIVOS_MODELOS.items()}


def leer_url():
    url = os.getenv("DATABASE_URL_ESTUDIANTE")
    if not url:
        try:
            url = st.secrets.get("DATABASE_URL_ESTUDIANTE")
        except Exception:
            url = None
    return url


@st.cache_resource
def get_engine(url):
    if not url:
        return None
    # Forzar el driver psycopg2 (el que está en requirements.txt)
    for prefijo in ("postgres://", "postgresql://"):
        if url.startswith(prefijo):
            url = "postgresql+psycopg2://" + url[len(prefijo):]
            break
    return create_engine(url)


def escenario(sede, piso, dia, hora, duracion, experiencia, telemedicina):
    return {
        "piso": piso,
        "hora": hora,
        "dia_semana": dia,
        "duracion_min": duracion,
        "anios_experiencia": float(experiencia),
        "sede": sede,
        "es_telemedicina": int(telemedicina),
    }


def nivel(espera):
    if espera > UMBRAL_ALERTA:
        return "rojo"
    if espera > UMBRAL_ALERTA - 5:
        return "amarillo"
    return "verde"


try:
    modelos = cargar_modelos()
except FileNotFoundError as e:
    st.error(f"No se encontró un archivo de modelo ({e.filename}). Ejecute primero la sección 4 del notebook.")
    st.stop()

tab_panel, tab_hist = st.tabs(["🚦 Panel de simulación", "📊 Histórico real (Neon)"])

# ---------------------------------------------------------------- Panel de simulación
with tab_panel:
    st.sidebar.header("Escenario a simular")
    sede = st.sidebar.selectbox("Sede", SEDES)
    piso = st.sidebar.selectbox("Piso", PISOS)
    dia_nombre = st.sidebar.selectbox("Día de la semana", DIAS)
    hora = st.sidebar.slider("Hora de la cita (24 h)", 0, 23, 10)
    duracion = st.sidebar.slider("Duración estimada (min)", 10, 120, 30, step=5)
    experiencia = st.sidebar.slider("Años de experiencia del médico", 1, 40, 10)
    telemedicina = st.sidebar.checkbox("Es telemedicina")
    dia = DIAS.index(dia_nombre)

    entrada = pd.DataFrame([escenario(sede, piso, dia, hora, duracion, experiencia, telemedicina)])
    predicciones = {n: float(m.predict(entrada)[0]) for n, m in modelos.items()}
    espera = predicciones[MODELO_PRINCIPAL]

    st.subheader(f"Espera estimada · {sede}, piso {piso}, {dia_nombre} {hora:02d}:00")
    c1, c2, c3 = st.columns(3)
    for col, (nombre, valor) in zip((c1, c2, c3), predicciones.items()):
        etiqueta = f"{nombre} (principal)" if nombre == MODELO_PRINCIPAL else nombre
        col.metric(etiqueta, f"{valor:.1f} min")

    if nivel(espera) == "rojo":
        st.error(
            f"🚨 ALERTA ROJA: espera estimada de {espera:.1f} min (> {UMBRAL_ALERTA} min). "
            "Acción sugerida: reasignar el consultorio o ampliar el intervalo entre citas en esta franja."
        )
    elif nivel(espera) == "amarillo":
        st.warning(
            f"⚠️ PRECAUCIÓN: espera estimada de {espera:.1f} min, cercana al umbral de {UMBRAL_ALERTA} min. "
            "Acción sugerida: monitorear la sala y evitar sobrecargar la franja."
        )
    else:
        st.success(f"✅ NORMAL: espera estimada de {espera:.1f} min. Mantener la agenda actual.")

    if max(predicciones.values()) - min(predicciones.values()) > 2:
        st.info("Los modelos no coinciden del todo: trate la estimación como orientativa.")

    # Simulación de la carga horaria del día completo en la sede elegida
    st.subheader(f"Carga horaria simulada · {sede}, {dia_nombre}")
    horas = list(range(7, 21))
    sim = pd.DataFrame([escenario(sede, piso, dia, h, duracion, experiencia, telemedicina) for h in horas])
    curva = pd.DataFrame(
        {n: m.predict(sim) for n, m in modelos.items()}, index=[f"{h:02d}:00" for h in horas]
    )
    curva["Umbral (20 min)"] = UMBRAL_ALERTA
    st.line_chart(curva)

    criticas = [f"{h:02d}:00" for h, v in zip(horas, curva[MODELO_PRINCIPAL]) if v > UMBRAL_ALERTA]
    if criticas:
        st.warning(f"Franjas con alerta roja ({MODELO_PRINCIPAL}): {', '.join(criticas)}")
    else:
        st.success("Ninguna franja de 07:00 a 20:00 supera el umbral con este escenario.")

    # Alternativa de reasignación: la combinación sede/piso con menor espera estimada
    if nivel(espera) != "verde":
        alternativas = pd.DataFrame(
            [escenario(s, p, dia, hora, duracion, experiencia, telemedicina) for s in SEDES for p in PISOS]
        )
        alternativas["espera_estimada"] = modelos[MODELO_PRINCIPAL].predict(alternativas)
        mejor = alternativas.sort_values("espera_estimada").iloc[0]
        st.info(
            f"Mejor alternativa a esa hora: **{mejor['sede']}, piso {int(mejor['piso'])}** "
            f"con {mejor['espera_estimada']:.1f} min estimados."
        )

    with st.expander("Comparativa de modelos y limitaciones"):
        st.markdown(
            "- En la prueba, los tres modelos quedan casi igual que predecir la media (R² ≈ 0): "
            "con las variables operativas disponibles hay poca señal para explicar la espera.\n"
            "- Use el panel como apoyo a la decisión, no como predictor exacto.\n"
            "- Para mejorar: medir citas simultáneas por consultorio, retraso de la cita previa y ocupación real."
        )

# ---------------------------------------------------------------- Histórico real
with tab_hist:
    st.subheader("Tiempo de espera real por sede")
    engine = get_engine(leer_url())
    if engine is None:
        st.warning("Falta `DATABASE_URL_ESTUDIANTE` en el archivo `.env` (o en los secretos de Streamlit).")
    else:
        try:
            with engine.connect() as conn:
                df = pd.read_sql(
                    text(
                        "SELECT co.sede, c.tiempo_espera_min FROM citas c "
                        "JOIN consultorios co ON c.id_consultorio = co.id_consultorio "
                        "WHERE c.tiempo_espera_min BETWEEN 0 AND 120"
                    ),
                    conn,
                )
            df["sede"] = df["sede"].str.strip().str.title()
            resumen = df.groupby("sede")["tiempo_espera_min"].agg(
                citas="count",
                espera_media="mean",
                pct_sobre_umbral=lambda s: (s > UMBRAL_ALERTA).mean() * 100,
            ).round(1)
            resumen.columns = ["Citas válidas", "Espera media (min)", f"% con espera > {UMBRAL_ALERTA} min"]
            st.dataframe(resumen)
            st.bar_chart(resumen["Espera media (min)"])
        except Exception as e:
            st.error(f"No se pudo consultar la base de datos: {e}")

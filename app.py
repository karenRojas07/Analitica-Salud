import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

st.set_page_config(page_title="Panel de Salud & ML", layout="wide")
st.title("🏥 Plataforma de Inteligencia Clínica y Predicciones en Salud")

st.sidebar.header("Navegación del Taller")
opcion = st.sidebar.radio("Selecciona un Módulo:", [
    "1. Monitor de Citas en Vivo",
    "2. Predictor de Cancelación de Citas",
    "3. Clasificador de Riesgo de Paciente",
    "4. Calculadora de Costos de Cita"
])

# Conexión a Neon con DATABASE_URL_ESTUDIANTE
def _leer_url():
    # 1) variable de entorno / .env, 2) st.secrets, 3) campo en la barra lateral
    url = os.getenv("DATABASE_URL_ESTUDIANTE")
    if not url:
        try:
            url = st.secrets.get("DATABASE_URL_ESTUDIANTE")
        except Exception:
            url = None
    if not url:
        url = st.sidebar.text_input(
            "DATABASE_URL_ESTUDIANTE (Neon)", type="password",
            help="Pega la cadena de conexión postgresql://... o defínela en un archivo .env"
        )
    return url

DATABASE_URL_ESTUDIANTE = _leer_url()

@st.cache_resource
def get_engine(url):
    if not url:
        return None
    # Forzar el driver psycopg2 (el que está en requirements.txt)
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return create_engine(url)

engine = get_engine(DATABASE_URL_ESTUDIANTE)

if opcion == "1. Monitor de Citas en Vivo":
    st.subheader("📊 Citas Registradas en el Sistema")

    if engine is not None:
        try:
            with engine.connect() as conn:
                df = pd.read_sql(
                    text("SELECT id_cita, fecha_hora, dias_anticipacion, es_telemedicina, estado, costo_total FROM citas LIMIT 10;"),
                    conn
                )
            st.dataframe(df)
        except Exception as e:
            st.error(f"No se pudo consultar la base de datos: {e}")
    else:
        st.warning(
            "Falta la conexión a la base de datos. Pega la URL en la barra lateral "
            "o crea un archivo `.env` con `DATABASE_URL_ESTUDIANTE=postgresql://...` y reinicia la app."
        )

elif opcion == "2. Predictor de Cancelación de Citas":
    st.subheader("🔮 Predecir Probabilidad de Cancelación de Cita")

    # TODO: ESTUDIANTE - Crear widgets interactivos con Streamlit
    anticipacion = st.slider("Días de anticipación:", min_value=1, max_value=60, value=15)
    telemedicina = st.checkbox("¿Es consulta por telemedicina?")
    hora = st.slider("Hora de la cita (formato 24h):", min_value=7, max_value=20, value=10)
    edad = st.number_input("Edad del paciente:", min_value=0, max_value=110, value=35)
    estrato = st.selectbox("Estrato socioeconómico:", [1, 2, 3, 4, 5, 6])
    imc_c = st.number_input("IMC del paciente:", min_value=12.0, max_value=60.0, value=25.0, key="imc_c")
    hipertension_c = st.checkbox("Diagnóstico de Hipertensión", key="hta_c")
    diabetes_c = st.checkbox("Diagnóstico de Diabetes", key="dm_c")
    anios_exp_c = st.slider("Años de experiencia del especialista:", 1, 40, 10, key="exp_c")
    genero = st.selectbox("Género:", ["F", "M"])

    modelo_citas = joblib.load("modelo_citas.joblib")
    columnas_modelo = list(modelo_citas.feature_names_in_)
    especialidades = [c.replace("especialidad_", "", 1) for c in columnas_modelo if c.startswith("especialidad_")]
    especialidad = st.selectbox("Especialidad:", especialidades)

    if st.button("Calcular Riesgo de Cancelación"):

        base = {
            "dias_anticipacion": anticipacion,
            "es_telemedicina": int(telemedicina),
            "hora_cita": hora,
            "edad": edad,
            "estrato": estrato,
            "imc": imc_c,
            "hipertension": int(hipertension_c),
            "diabetes": int(diabetes_c),
            "anios_experiencia": anios_exp_c,
            f"genero_{genero}": 1,
            f"especialidad_{especialidad}": 1,
        }
        # El modelo espera exactamente las columnas del entrenamiento (con dummies); las demás van en 0
        datos_cita = pd.DataFrame([base]).reindex(columns=columnas_modelo, fill_value=0)

        probabilidad = modelo_citas.predict_proba(datos_cita)[0][1]
        prediccion = modelo_citas.predict(datos_cita)[0]

        st.metric(
            "Probabilidad estimada de cancelación",
            f"{probabilidad:.2%}"
        )

        st.progress(float(probabilidad))

        if prediccion == 1:
            st.warning("Predicción del modelo: cita cancelada.")
        else:
            st.success("Predicción del modelo: cita completada.")

elif opcion == "3. Clasificador de Riesgo de Paciente":
    st.subheader("🩺 Estratificación de Riesgo Clínico (Bajo / Medio / Alto)")

    # TODO: ESTUDIANTE - Entradas de signos vitales y antecedentes
    edad = st.number_input("Edad del paciente:", min_value=0, max_value=110, value=35)
    imc = st.number_input("Índice de Masa Corporal (IMC):", min_value=12.0, max_value=60.0, value=25.0)
    presion_sistolica = st.number_input("Presión Sistólica (mmHg):", min_value=80.0, max_value=220.0, value=120.0)
    glucosa = st.number_input("Nivel de Glucosa (mg/dL):", min_value=60.0, max_value=350.0, value=95.0)
    tiene_hipertension = st.checkbox("Diagnóstico de Hipertensión")
    tiene_diabetes = st.checkbox("Diagnóstico de Diabetes")

    if st.button("Clasificar Nivel de Riesgo"):

        # TODO: ESTUDIANTE - Cargar modelo_riesgo.joblib y predecir
        modelo_riesgo = joblib.load("modelo_riesgo.joblib")

        datos_riesgo = pd.DataFrame({
            "edad": [edad],
            "imc": [imc],
            "hipertension": [int(tiene_hipertension)],
            "diabetes": [int(tiene_diabetes)],
            "presion_sistolica": [presion_sistolica],
            "nivel_glucosa": [glucosa]
        })

        prediccion = modelo_riesgo.predict(datos_riesgo)[0]

        st.metric("Nivel de riesgo estimado", prediccion)

        if prediccion == "Bajo":
            st.success("Clasificación del modelo: riesgo bajo.")
        elif prediccion == "Medio":
            st.warning("Clasificación del modelo: riesgo medio.")
        elif prediccion == "Alto":
            st.error("Clasificación del modelo: riesgo alto.")

        st.caption("Modelo de carácter académico. No sustituye una valoración médica.")

elif opcion == "4. Calculadora de Costos de Cita":
    st.subheader("💰 Estimador de Costo Total de la Consulta Médica")

    tarifa_base = st.number_input("Tarifa base de la especialidad ($):", min_value=30000.0, max_value=300000.0, value=80000.0)
    duracion = st.slider("Duración estimada (minutos):", min_value=10, max_value=120, value=30)
    experiencia = st.slider("Años de experiencia del especialista:", min_value=1, max_value=40, value=10)
    estrato = st.selectbox("Estrato socioeconómico:", [1, 2, 3, 4, 5, 6])
    telemedicina = st.checkbox("¿Es consulta por telemedicina?")

    if st.button("Estimar Costo"):

        # TODO: ESTUDIANTE - Cargar modelo_costo.joblib y estimar costo_total
        modelo_costo = joblib.load("modelo_costo.joblib")

        datos_costo = pd.DataFrame({
            "tarifa_base": [tarifa_base],
            "duracion_min": [duracion],
            "anios_experiencia": [experiencia],
            "estrato": [estrato],
            "es_telemedicina": [int(telemedicina)]
        })

        costo_estimado = modelo_costo.predict(datos_costo)[0]

        st.metric(
            "Costo total estimado",
            f"$ {costo_estimado:,.2f} COP"
        )

        st.info("Estimación generada mediante el modelo de regresión.")

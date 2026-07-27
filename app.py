import streamlit as st
import pandas as pd
import datetime
import plotly.express as px

# Configuración inicial de la página
st.set_page_config(page_title="Gym Tracker Pro", page_icon="🏋️‍♂️", layout="wide")

st.title("🏋️‍♂️ Mi Seguimiento de Gimnasio")
st.markdown("Registra tu peso corporal, sobrecarga progresiva, pasos diarios y cardio.")

# 1. Inicializar base de datos simulada en session_state
if 'df_gym' not in st.session_state:
    # Datos de ejemplo para que la app no arranque vacía
    data = {
        'Fecha': pd.to_datetime(['2026-07-20', '2026-07-22', '2026-07-24', '2026-07-26']),
        'Peso Corporal (kg)': [75.5, 75.3, 75.1, 75.0],
        'Pasos': [8500, 10200, 9100, 11500],
        'Cardio (min)': [20, 30, 25, 45],
        'Ejercicio Principal': ['Sentadilla', 'Press Banca', 'Peso Muerto', 'Sentadilla'],
        'Peso Levantado (kg)': [80, 65, 100, 85],
        'Repeticiones': [8, 10, 5, 8]
    }
    st.session_state.df_gym = pd.DataFrame(data)

# 2. Barra lateral para registro de datos
st.sidebar.header("📝 Registrar Nuevo Avance")

with st.sidebar.form("registro_form"):
    fecha_input = st.date_input("Fecha", datetime.date.today())
    peso_corp_input = st.number_input("Peso Corporal (kg)", min_value=30.0, max_value=200.0, value=75.0, step=0.1)
    
    st.markdown("### 🏃‍♂️ Actividad Diaria")
    pasos_input = st.number_input("Pasos", min_value=0, value=10000, step=500)
    cardio_input = st.number_input("Cardio (minutos)", min_value=0, value=30, step=5)
    
    st.markdown("### 🏋️‍♂️ Entrenamiento de Fuerza")
    ejercicio_input = st.selectbox("Ejercicio Principal", ["Sentadilla", "Press Banca", "Peso Muerto", "Press Militar", "Dominadas"])
    peso_lev_input = st.number_input("Peso Levantado (kg)", min_value=0.0, value=60.0, step=2.5)
    reps_input = st.number_input("Repeticiones", min_value=0, value=10, step=1)
    
    submit_button = st.form_submit_button(label="Guardar Registro")

# Lógica para guardar datos
if submit_button:
    nuevo_registro = pd.DataFrame({
        'Fecha': [pd.to_datetime(fecha_input)],
        'Peso Corporal (kg)': [peso_corp_input],
        'Pasos': [pasos_input],
        'Cardio (min)': [cardio_input],
        'Ejercicio Principal': [ejercicio_input],
        'Peso Levantado (kg)': [peso_lev_input],
        'Repeticiones': [reps_input]
    })
    st.session_state.df_gym = pd.concat([st.session_state.df_gym, nuevo_registro], ignore_index=True)
    st.sidebar.success("¡Registro guardado con éxito!")

# 3. Panel Principal (Métricas y Gráficos)
df = st.session_state.df_gym.sort_values(by="Fecha")

# Métricas destacadas
col1, col2, col3 = st.columns(3)
col1.metric("Peso Corporal Actual", f"{df['Peso Corporal (kg)'].iloc[-1]} kg", 
            f"{round(df['Peso Corporal (kg)'].iloc[-1] - df['Peso Corporal (kg)'].iloc[0], 1)} kg vs inicio", delta_color="inverse")
col2.metric("Récord de Pasos", f"{df['Pasos'].max()} pasos")
col3.metric("Total Cardio Registrado", f"{df['Cardio (min)'].sum()} min")

st.markdown("---")

# Pestañas para organizar la información
tab1, tab2, tab3 = st.tabs(["📉 Composición y Actividad", "💪 Sobrecarga Progresiva", "📋 Historial Completo"])

with tab1:
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("Evolución del Peso Corporal")
        fig_peso = px.line(df, x='Fecha', y='Peso Corporal (kg)', markers=True, line_shape="spline")
        st.plotly_chart(fig_peso, use_container_width=True)
        
    with col_b:
        st.subheader("Pasos y Cardio")
        fig_actividad = px.bar(df, x='Fecha', y=['Pasos', 'Cardio (min)'], barmode='group')
        st.plotly_chart(fig_actividad, use_container_width=True)

with tab2:
    st.subheader("Progreso de Fuerza por Ejercicio")
    ejercicio_filtro = st.selectbox("Selecciona un ejercicio para analizar", df['Ejercicio Principal'].unique())
    
    df_ejercicio = df[df['Ejercicio Principal'] == ejercicio_filtro]
    
    if not df_ejercicio.empty:
        fig_fuerza = px.line(df_ejercicio, x='Fecha', y='Peso Levantado (kg)', 
                             text='Repeticiones', markers=True, 
                             title=f"Evolución en {ejercicio_filtro} (El número indica las reps)")
        fig_fuerza.update_traces(textposition="top center")
        st.plotly_chart(fig_fuerza, use_container_width=True)
    else:
        st.info("Aún no hay datos suficientes para este ejercicio.")

with tab3:
    st.subheader("Base de Datos")
    st.dataframe(df.style.format({"Fecha": lambda x: x.strftime('%Y-%m-%d')}), use_container_width=True)

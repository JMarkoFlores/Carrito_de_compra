import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime, date
import os

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Dashboard Shopping Cart", layout="wide", page_icon="🛒")


# ── Autenticación ─────────────────────────────────────────────────────────────
def login():
    st.sidebar.title("🔐 Iniciar Sesión")
    email    = st.sidebar.text_input("Email")
    password = st.sidebar.text_input("Contraseña", type="password")
    if st.sidebar.button("Ingresar"):
        try:
            resp = requests.post(f"{API_URL}/auth/login",
                                 data={"username": email, "password": password})
            if resp.status_code == 200:
                st.session_state["token"] = resp.json()["access_token"]
                st.session_state["email"] = email
                st.rerun()
            else:
                st.sidebar.error("Credenciales incorrectas")
        except Exception as e:
            st.sidebar.error(f"Error de conexión: {e}")


def logout():
    if st.sidebar.button("Cerrar Sesión"):
        for k in ["token", "email"]:
            st.session_state.pop(k, None)
        st.rerun()


def headers():
    return {"Authorization": f"Bearer {st.session_state['token']}"}


# ── Secciones del dashboard ───────────────────────────────────────────────────
def seccion_metricas():
    st.subheader("📊 Métricas Clave")
    try:
        data = requests.get(f"{API_URL}/dashboard/metricas", headers=headers()).json()
        c1, c2, c3 = st.columns(3)
        c1.metric("💰 Ventas del día",    f"${data['ventas_hoy']:.2f}")
        c3.metric("🏦 Ingresos totales",  f"${data['ingresos_totales']:.2f}")
        if data.get("producto_mas_vendido"):
            c2.metric("🏆 Más vendido",
                      data["producto_mas_vendido"]["nombre"],
                      f"{data['producto_mas_vendido']['total_vendido']} uds")
    except Exception as e:
        st.error(f"Error al obtener métricas: {e}")


def seccion_evolucion():
    st.subheader("📈 Evolución de Ventas (últimos 30 días)")
    try:
        data = requests.get(f"{API_URL}/dashboard/ventas/evolucion",
                            headers=headers()).json()
        if data:
            df = pd.DataFrame(data)
            df["fecha"] = pd.to_datetime(df["fecha"])
            fig = px.line(df, x="fecha", y="total",
                          title="Ventas diarias", markers=True,
                          labels={"total": "Total ($)", "fecha": "Fecha"})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos de ventas aún.")
    except Exception as e:
        st.error(f"Error al obtener evolución: {e}")


def seccion_estadisticas():
    st.subheader("📉 Estadísticas Descriptivas")
    try:
        data = requests.get(f"{API_URL}/dashboard/estadisticas", headers=headers()).json()
        st.metric("Promedio de compra por usuario",
                  f"${data['promedio_compra_por_usuario']:.2f}")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Distribución por categoría**")
            if data["distribucion_categorias"]:
                df_cat = pd.DataFrame(
                    list(data["distribucion_categorias"].items()),
                    columns=["Categoría", "Unidades vendidas"]
                )
                fig = px.pie(df_cat, names="Categoría", values="Unidades vendidas",
                             title="Productos vendidos por categoría")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Sin datos de categorías.")

        with col2:
            st.write("**Frecuencia de compras (por día)**")
            if data["frecuencia_compras"]:
                df_frec = pd.DataFrame(
                    list(data["frecuencia_compras"].items()),
                    columns=["Fecha", "Nº Pedidos"]
                )
                df_frec["Fecha"] = pd.to_datetime(df_frec["Fecha"])
                fig2 = px.bar(df_frec, x="Fecha", y="Nº Pedidos",
                              title="Pedidos por día")
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("Sin datos de frecuencia.")
    except Exception as e:
        st.error(f"Error al obtener estadísticas: {e}")


def seccion_reportes():
    st.subheader("📄 Generación de Reportes (Admin)")
    tab1, tab2 = st.tabs(["Reporte Operacional", "Reporte de Gestión"])

    with tab1:
        st.write("Descarga el listado de pedidos por rango de fechas.")
        col1, col2 = st.columns(2)
        with col1:
            fi = st.date_input("Fecha inicio", date.today().replace(day=1))
        with col2:
            ff = st.date_input("Fecha fin", date.today())
        if st.button("⬇️ Generar Reporte Operacional"):
            params = {"fecha_inicio": fi.isoformat(), "fecha_fin": ff.isoformat()}
            resp = requests.get(f"{API_URL}/reportes/operacional",
                                headers=headers(), params=params)
            if resp.status_code == 200:
                st.download_button(
                    label="📥 Descargar PDF",
                    data=resp.content,
                    file_name=f"reporte_operacional_{fi}_{ff}.pdf",
                    mime="application/pdf"
                )
            else:
                st.error(f"Error {resp.status_code}: {resp.text}")

    with tab2:
        st.write("Descarga los indicadores de rendimiento (KPIs) y estadísticas de gestión.")
        if st.button("⬇️ Generar Reporte de Gestión"):
            resp = requests.get(f"{API_URL}/reportes/gestion", headers=headers())
            if resp.status_code == 200:
                st.download_button(
                    label="📥 Descargar PDF",
                    data=resp.content,
                    file_name="reporte_gestion.pdf",
                    mime="application/pdf"
                )
            else:
                st.error(f"Error {resp.status_code}: {resp.text}")


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    st.title("🛒 Dashboard — Shopping Cart System")

    if "token" not in st.session_state:
        login()
        st.warning("Por favor inicia sesión para continuar.")
        return

    st.sidebar.success(f"✅ Sesión: {st.session_state.get('email', '')}")
    logout()

    menu = st.sidebar.radio("Navegación", ["Métricas", "Evolución de Ventas",
                                            "Estadísticas", "Reportes"])

    if menu == "Métricas":
        seccion_metricas()
    elif menu == "Evolución de Ventas":
        seccion_evolucion()
    elif menu == "Estadísticas":
        seccion_estadisticas()
    elif menu == "Reportes":
        seccion_reportes()


if __name__ == "__main__":
    main()

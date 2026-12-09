from __future__ import annotations

import json
import os

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from sklearn.linear_model import LinearRegression

from analytics import SalesAnalytics
from chatbot import answer_question
from database import delete_sale, fetch_sales, insert_sale, update_sale
from mcp_bridge import call_mcp_tool

st.set_page_config(page_title="DataInsight AI", page_icon="🧺", layout="wide")

st.markdown("""
<style>
.stApp {background: linear-gradient(135deg,#f4f8f7 0%,#fffaf0 100%);}
.block-container {padding-top: 1.6rem;}
.hero {padding: 1.25rem 1.5rem; border-radius: 18px; background:#153b35; color:white; margin-bottom:1rem;}
.hero h1 {color:white; margin:0;}
.hero p {color:#d8eee8; margin:.35rem 0 0 0;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🧺 DataInsight AI</h1><p>Ventas e inventario: registra, analiza y estima resultados.</p></div>', unsafe_allow_html=True)

rows = fetch_sales()
if not rows:
    st.info("No hay registros todavía. Agrega una venta en la pestaña Administración.")
    df = pd.DataFrame(columns=["id", "fecha", "producto", "categoria", "precio", "cantidad", "stock", "total"])
else:
    df = pd.DataFrame(rows)

tabs = st.tabs(["📊 Resumen", "🧾 Administración", "📈 Análisis y predicción", "💬 Chatbot MCP", "ℹ️ Acerca del proyecto"])

with tabs[0]:
    st.subheader("Resumen de la tienda")
    if not df.empty:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Ventas registradas", f"{len(df)}")
        c2.metric("Ingresos acumulados", f"${df['total'].sum():,.2f} MXN")
        c3.metric("Productos diferentes", f"{df['producto'].nunique()}")
        latest_inventory = df.sort_values(["fecha", "id"]).groupby("producto", as_index=False).tail(1)
        c4.metric("Productos con poco stock", f"{(latest_inventory['stock'] <= 10).sum()}")
        st.caption("Datos de demostración incluidos: 120 ventas. Puedes modificar los registros desde Administración.")
        st.dataframe(df.sort_values("fecha", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.write("El resumen aparecerá cuando registres ventas.")

with tabs[1]:
    st.subheader("Administrar ventas")
    a, b = st.columns([1, 1])
    with a:
        query = st.text_input("Buscar producto", placeholder="Ej. arroz")
    with b:
        categories = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist()) if not df.empty else ["Todas"]
        chosen_category = st.selectbox("Filtrar por categoría", categories)
    filtered = df.copy()
    if query:
        filtered = filtered[filtered["producto"].str.contains(query, case=False, na=False)]
    if chosen_category != "Todas":
        filtered = filtered[filtered["categoria"] == chosen_category]
    st.dataframe(filtered, use_container_width=True, hide_index=True)

    with st.expander("➕ Registrar una venta"):
        with st.form("add_sale", clear_on_submit=True):
            x1, x2, x3, x4 = st.columns(4)
            date = x1.date_input("Fecha")
            product = x2.text_input("Producto")
            category = x3.selectbox("Categoría", ["Abarrotes", "Bebidas", "Limpieza", "Frutas y verduras", "Lácteos"])
            price = x4.number_input("Precio (MXN)", min_value=0.01, value=20.0, step=1.0)
            x5, x6 = st.columns(2)
            quantity = x5.number_input("Cantidad vendida", min_value=1, value=1, step=1)
            stock = x6.number_input("Existencia actual", min_value=0, value=10, step=1)
            if st.form_submit_button("Guardar venta"):
                if not product.strip():
                    st.error("Escribe el nombre del producto.")
                else:
                    insert_sale(str(date), product.strip(), category, price, quantity, stock)
                    st.success("Venta guardada. Actualiza la página para ver el cambio.")

    with st.expander("✏️ Modificar o eliminar un registro"):
        if not df.empty:
            selected_id = st.selectbox("Selecciona el número del registro", df["id"].tolist())
            item = df[df["id"] == selected_id].iloc[0]
            with st.form("edit_sale"):
                e1, e2, e3 = st.columns(3)
                new_product = e1.text_input("Producto", str(item["producto"]))
                new_price = e2.number_input("Precio", min_value=0.01, value=float(item["precio"]), step=1.0)
                new_quantity = e3.number_input("Cantidad", min_value=1, value=int(item["cantidad"]), step=1)
                e4, e5 = st.columns(2)
                new_stock = e4.number_input("Stock", min_value=0, value=int(item["stock"]), step=1)
                new_category = e5.text_input("Categoría", str(item["categoria"]))
                save_edit = st.form_submit_button("Guardar cambios")
                delete_it = st.form_submit_button("Eliminar registro")
                if save_edit:
                    update_sale(int(selected_id), new_product, new_category, new_price, new_quantity, new_stock)
                    st.success("Registro actualizado. Actualiza la página para ver el cambio.")
                if delete_it:
                    delete_sale(int(selected_id))
                    st.warning("Registro eliminado. Actualiza la página para ver el cambio.")
        else:
            st.info("Primero registra una venta.")

with tabs[2]:
    st.subheader("Gráficas y predicción")
    if len(df) >= 2:
        analytics = SalesAnalytics(df.to_dict("records"))
        prepared = analytics.preparar_registros()
        st.caption(f"Análisis funcional de ejemplo: {len(prepared)} registros procesados; total calculado: ${analytics.total_ventas():,.2f} MXN.")
        first_name, first_total = analytics.muestra_perezosa()
        st.caption(f"Generadores con yield/next (primer dato bajo demanda): {first_name}, venta ${first_total:,.2f} MXN.")
        fig1, ax1 = plt.subplots()
        category_sales = df.groupby("categoria")["total"].sum().sort_values(ascending=False)
        category_sales.plot(kind="bar", ax=ax1, color="#198c7a")
        ax1.set_title("Ventas por categoría"); ax1.set_ylabel("MXN"); ax1.set_xlabel("")
        st.pyplot(fig1); plt.close(fig1)

        fig2, ax2 = plt.subplots()
        ax2.hist(df["total"], bins=10, color="#e8a649", edgecolor="white")
        ax2.set_title("Distribución de importes por venta"); ax2.set_xlabel("MXN"); ax2.set_ylabel("Frecuencia")
        st.pyplot(fig2); plt.close(fig2)

        fig3, ax3 = plt.subplots()
        ax3.scatter(df["cantidad"], df["total"], color="#315c98", alpha=.7)
        ax3.set_title("Cantidad vendida y total de la venta"); ax3.set_xlabel("Cantidad"); ax3.set_ylabel("MXN")
        st.pyplot(fig3); plt.close(fig3)

        monthly = df.copy()
        monthly["periodo"] = pd.to_datetime(monthly["fecha"]).dt.to_period("M").astype(str)
        monthly["mes"] = pd.factorize(monthly["periodo"], sort=True)[0] + 1
        monthly_sales = monthly.groupby("mes")["total"].sum().reset_index().sort_values("mes")
        if len(monthly_sales) >= 2:
            model = LinearRegression().fit(monthly_sales[["mes"]], monthly_sales["total"])
            next_month = st.number_input("Periodo siguiente que quieres estimar", min_value=1, max_value=60, value=int(monthly_sales["mes"].max()) + 1)
            prediction = float(model.predict(pd.DataFrame({"mes": [int(next_month)]}))[0])
            st.metric("Venta mensual estimada", f"${max(0, prediction):,.2f} MXN")
            st.write(f"Coeficiente: {model.coef_[0]:.2f} | Intercepto: {model.intercept_:.2f}")
            fig4, ax4 = plt.subplots()
            ax4.scatter(monthly_sales["mes"], monthly_sales["total"], label="Ventas observadas", color="#315c98")
            order = monthly_sales.sort_values("mes")
            ax4.plot(order["mes"], model.predict(order[["mes"]]), label="Recta de regresión", color="#dd7b37")
            ax4.scatter([next_month], [prediction], marker="X", s=110, label="Predicción", color="#198c7a")
            ax4.set_title("Regresión lineal de ventas mensuales"); ax4.set_xlabel("Mes"); ax4.set_ylabel("MXN"); ax4.legend()
            st.pyplot(fig4); plt.close(fig4)
        else:
            st.info("Agrega ventas de al menos dos meses para ajustar la regresión.")
    else:
        st.info("Necesitas al menos dos ventas para mostrar las gráficas.")

with tabs[3]:
    st.subheader("Pregunta sobre ventas e inventario")
    st.write("El chatbot utiliza herramientas MCP para consultar la base de datos. Si configuras una clave de Gemini, el modelo elegirá la herramienta y redactará la respuesta.")
    api_key = st.text_input("Clave API de Gemini (opcional para modo demostración)", type="password", value=os.getenv("GEMINI_API_KEY", ""))
    question = st.text_input("Tu pregunta", placeholder="¿Qué productos tienen poco stock?")
    if st.button("Consultar", type="primary") and question.strip():
        try:
            answer, calls = answer_question(question.strip(), api_key)
            st.markdown(answer)
            with st.expander("Ver llamadas reales al servidor MCP"):
                for name, result in calls:
                    st.code(f"{name}()\n{json.dumps(result, ensure_ascii=False, indent=2)}", language="json")
        except Exception as exc:
            st.error(f"No se pudo completar la consulta: {exc}")

with tabs[4]:
    st.subheader("Acerca del proyecto")
    st.write("DataInsight AI es un panel educativo para administrar ventas e inventario, analizar datos, graficarlos y estimar ventas.")
    st.write("**Tecnologías:** Python, Streamlit, SQLite, pandas, Matplotlib, scikit-learn, MCP y Gemini opcional.")
    st.write("**Autoría:** Equipo0600/estudiante: jahdiel hernandez rubio.")



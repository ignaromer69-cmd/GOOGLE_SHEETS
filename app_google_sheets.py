import json
from io import BytesIO

import pandas as pd
import streamlit as st
import gspread

from google.oauth2.service_account import Credentials

# ===================== CONFIGURACIÓN ===================== #
st.set_page_config(
    page_title="Sistema de Inventario",
    page_icon="📦",
    layout="wide"
)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

NOMBRE_HOJA = "STREAMLIT"

COLUMNAS = [
    "ID",
    "Número Serie",
    "SAP",
    "SOLOT",
    "Documento Material",
    "Nombre Usuario",
    "Almacén",
    "Sociedad",
    "Centro",
    "Material",
    "Orden Compra",
    "Stock",
    "Stock Original",
]

# ===================== GOOGLE SHEETS ===================== #
@st.cache_resource
def conectar_google_sheet():

    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=SCOPES
    )

    client = gspread.authorize(creds)

    sheet = client.open(NOMBRE_HOJA).sheet1

    return sheet


sheet = conectar_google_sheet()


# ===================== CARGAR DATOS ===================== #
def cargar_datos():

    try:

        datos = sheet.get_all_records()

        inventario = {}

        contador_id = 1

        for fila in datos:

            item_id = int(fila["ID"])

            inventario[item_id] = {
                "serie": fila["Número Serie"],
                "sap": str(fila["SAP"]),
                "solot": str(fila["SOLOT"]),
                "documento": str(fila["Documento Material"]),
                "usuario": str(fila["Nombre Usuario"]),
                "almacen": str(fila["Almacén"]),
                "sociedad": str(fila["Sociedad"]),
                "centro": str(fila["Centro"]),
                "nombre": str(fila["Material"]),
                "orden": str(fila["Orden Compra"]),
                "cantidad": int(fila["Stock"]),
                "cantidad_original": int(fila["Stock Original"]),
            }

            contador_id = max(contador_id, item_id + 1)

        return inventario, contador_id

    except Exception as e:

        st.error(f"Error cargando datos desde Google Sheets: {e}")

        return {}, 1


# ===================== GUARDAR DATOS ===================== #
def guardar_datos():

    try:

        sheet.clear()

        sheet.append_row(COLUMNAS)

        for item_id, datos in st.session_state.inventario.items():

            fila = [
                item_id,
                datos.get("serie", ""),
                datos.get("sap", ""),
                datos.get("solot", ""),
                datos.get("documento", ""),
                datos.get("usuario", ""),
                datos.get("almacen", ""),
                datos.get("sociedad", ""),
                datos.get("centro", ""),
                datos.get("nombre", ""),
                datos.get("orden", ""),
                datos.get("cantidad", 0),
                datos.get("cantidad_original", 0),
            ]

            sheet.append_row(fila)

    except Exception as e:

        st.error(f"Error guardando datos en Google Sheets: {e}")


# ===================== INICIALIZAR ===================== #
def inicializar_estado():

    if "inventario" not in st.session_state:

        inventario, contador_id = cargar_datos()

        st.session_state.inventario = inventario
        st.session_state.contador_id = contador_id

    if "editar_id" not in st.session_state:

        st.session_state.editar_id = None


# ===================== DATAFRAME ===================== #
def inventario_a_dataframe():

    filas = []

    for key, datos in st.session_state.inventario.items():

        filas.append({
            "ID": key,
            "Número Serie": datos.get("serie", ""),
            "SAP": datos.get("sap", ""),
            "SOLOT": datos.get("solot", ""),
            "Documento Material": datos.get("documento", ""),
            "Nombre Usuario": datos.get("usuario", ""),
            "Almacén": datos.get("almacen", ""),
            "Sociedad": datos.get("sociedad", ""),
            "Centro": datos.get("centro", ""),
            "Material": datos.get("nombre", ""),
            "Orden Compra": datos.get("orden", ""),
            "Stock": int(datos.get("cantidad", 0)),
            "Stock Original": int(datos.get("cantidad_original", 0)),
        })

    return pd.DataFrame(filas, columns=COLUMNAS)


# ===================== VALIDAR ===================== #
def validar_numero(valor):

    try:

        numero = int(valor)

        if numero < 0:

            st.error("La cantidad no puede ser negativa.")

            return None

        return numero

    except:

        st.error("La cantidad debe ser numérica.")

        return None


# ===================== LIMPIAR ===================== #
def limpiar_formulario():

    for key in [
        "serie",
        "sap",
        "solot",
        "documento",
        "usuario",
        "almacen",
        "sociedad",
        "centro",
        "nombre",
        "orden",
        "cantidad"
    ]:

        st.session_state[f"form_{key}"] = ""


# ===================== AGREGAR MATERIAL ===================== #
def agregar_material(valores):

    cantidad = validar_numero(valores["cantidad"])

    if cantidad is None:

        return

    item = {
        "serie": valores["serie"],
        "sap": valores["sap"],
        "solot": valores["solot"],
        "documento": valores["documento"],
        "usuario": valores["usuario"],
        "almacen": valores["almacen"],
        "sociedad": valores["sociedad"],
        "centro": valores["centro"],
        "nombre": valores["nombre"],
        "orden": valores["orden"],
        "cantidad": cantidad,
        "cantidad_original": cantidad,
    }

    item_id = st.session_state.contador_id

    st.session_state.inventario[item_id] = item

    st.session_state.contador_id += 1

    guardar_datos()

    st.success("Material agregado correctamente.")

    limpiar_formulario()


# ===================== INTERFAZ ===================== #
inicializar_estado()

st.title("📦 Sistema Inventario + Google Sheets")

with st.form("form_material"):

    col1, col2 = st.columns(2)

    with col1:

        serie = st.text_input("Número Serie")
        sap = st.text_input("SAP")
        solot = st.text_input("SOLOT")
        documento = st.text_input("Documento Material")
        usuario = st.text_input("Nombre Usuario")

    with col2:

        almacen = st.text_input("Almacén")
        sociedad = st.text_input("Sociedad")
        centro = st.text_input("Centro")
        nombre = st.text_input("Material")
        orden = st.text_input("Orden Compra")
        cantidad = st.text_input("Cantidad")

    guardar = st.form_submit_button("Guardar")

    if guardar:

        agregar_material({
            "serie": serie,
            "sap": sap,
            "solot": solot,
            "documento": documento,
            "usuario": usuario,
            "almacen": almacen,
            "sociedad": sociedad,
            "centro": centro,
            "nombre": nombre,
            "orden": orden,
            "cantidad": cantidad,
        })

        st.rerun()

# ===================== TABLA ===================== #
df = inventario_a_dataframe()

st.dataframe(df, use_container_width=True)


# ===================== EXPORTAR ===================== #
def generar_excel(df):

    salida = BytesIO()

    with pd.ExcelWriter(salida, engine="openpyxl") as writer:

        df.to_excel(writer, index=False)

    salida.seek(0)

    return salida


if not df.empty:

    st.download_button(
        "📥 Descargar Excel",
        data=generar_excel(df),
        file_name="inventario.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

st.info("Recuerda agregar las credenciales Google Cloud en Streamlit Secrets.")

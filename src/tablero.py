"""Ejecutar desde la raíz con python -m streamlit run src/tablero.py."""
import os
from pathlib import Path
import streamlit as st
from src.datos import RAIZ
from src.kpis import indicadores

st.set_page_config(page_title="Metrobús · Movilidad y salud",layout="wide")
st.title("Metrobús y COVID-19 en la CDMX")
st.write("Afluencia por línea y casos confirmados por fecha de ingreso a unidades médicas de la ciudad.")
lago=Path(os.environ.get("METROBUS_LAGO",RAIZ/"build/lago"))
modelos=Path(os.environ.get("METROBUS_MODELOS",RAIZ/"build/resultados/modelos"))
if not (lago/"actual.json").is_file():
    st.info("Genera el corte con python -m src.etl y los pronósticos con python -m src.modelos.")
    st.stop()
completa,_=indicadores(lago,modelos)
domingos=completa.domingo.dt.date.tolist()
fechas=st.select_slider("Domingos de cierre",options=domingos,value=(domingos[0],domingos[-1]))
linea=st.selectbox("Afluencia de",range(8),format_func=lambda x:"Toda la red" if x==0 else f"Línea {x}")
df,k=indicadores(lago,modelos,*fechas,linea)
for cols,claves in [(st.columns(4),[("Semanas","semanas",0),("Viajes","viajes",0),("Casos CDMX","casos_cdmx",0),("Participación (%)","participacion_pct",1)]),
                     (st.columns(3),[("Pearson viajes–casos","pearson",3),("MAE de demanda (viajes)","mae_h3",0),("Días con refuerzo sugerido","dias_refuerzo",0)])]:
    for col,(etiqueta,clave,digitos) in zip(cols,claves):
        col.metric(etiqueta,"Sin dato" if k[clave] is None else f"{k[clave]:,.{digitos}f}")
izq,der=st.columns(2)
izq.subheader("Viajes por semana")
izq.line_chart(df.set_index("domingo").viajes,color="#08776a")
der.subheader("Casos por semana")
der.line_chart(df.set_index("domingo").casos,color="#ad5226")
st.caption("Los indicadores del modelo usan solo fechas de prueba coincidentes y el mismo corte de origen. El refuerzo es una prioridad de revisión.")
with st.expander("Consultar filas del intervalo"):
    st.dataframe(df,hide_index=True)
st.download_button("Descargar el intervalo",df.to_csv(index=False).encode("utf-8-sig"),"intervalo_metrobus.csv","text/csv")

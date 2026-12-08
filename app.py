import streamlit as st
import pandas as pd
from pypdf import PdfReader
import io
from datetime import datetime
import plotly.express as px

st.set_page_config(
    page_title="Agente Negociación Alquileres",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CONFIGURACIÓN Y AUTENTICACIÓN SIMPLE ====================
PASSWORD = "alquileres2026"  # Cambiar en producción o usar st.secrets

def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    
    if not st.session_state.authenticated:
        st.title("🏢 Acceso al Agente de Negociación de Alquileres")
        st.markdown("Herramienta interna para renovación de contratos de sucursales.")
        pwd = st.text_input("Contraseña de acceso", type="password")
        if st.button("Ingresar"):
            if pwd == PASSWORD:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta")
        st.stop()

check_password()

# ==================== HEADER ====================
st.title("🏢 Agente de Negociación de Contratos de Alquiler")
st.markdown("**Sucursales | Prioriza intereses de la empresa | Preserva la relación propietario-locatario**")
st.caption("Marco legal vigente: Código Civil y Comercial + DNU 70/2023 (libertad contractual). Herramienta de apoyo — revisión legal obligatoria.")

# ==================== SIDEBAR INPUTS ====================
with st.sidebar:
    st.header("📄 Datos del contrato actual")
    uploaded_file = st.file_uploader("Subir contrato de locación (PDF)", type=["pdf"])
    monto_actual = st.number_input("Monto actual del alquiler ($)", min_value=0, value=800000, step=10000)
    zona = st.text_input("Zona / Localidad", value="La Plata, Buenos Aires")
    superficie = st.number_input("Superficie aproximada (m²)", min_value=10, value=80, step=5)
    vencimiento = st.date_input("Fecha de vencimiento del contrato")
    sucursal = st.text_input("Nombre / Código de sucursal", value="Sucursal Centro")
    objetivo_ahorro = st.slider("Objetivo de ahorro deseado (%)", 0, 20, 5)
    
    st.markdown("---")
    st.info("El agente primero busca alternativas más económicas en la zona y luego prepara la negociación.")

# ==================== PROCESAMIENTO ====================
if uploaded_file is not None:
    # Extraer texto del PDF
    try:
        reader = PdfReader(io.BytesIO(uploaded_file.read()))
        texto_contrato = ""
        for page in reader.pages:
            texto_contrato += page.extract_text() or ""
        texto_preview = texto_contrato[:2000] + "..." if len(texto_contrato) > 2000 else texto_contrato
    except Exception as e:
        texto_contrato = "No se pudo extraer texto del PDF."
        texto_preview = texto_contrato
        st.warning(f"Error al leer PDF: {e}")

    if st.button("🚀 Analizar contrato y generar plan de negociación", type="primary", use_container_width=True):
        with st.spinner("Analizando mercado, contrato y generando escenarios de negociación..."):
            # Cálculos base
            oferta_ancla = monto_actual * (1 - objetivo_ahorro / 100)
            oferta_media = monto_actual * 0.98
            oferta_maxima = monto_actual * 1.03  # tope para no desestabilizar
            
            # ==================== 1. ALTERNATIVAS DE MERCADO ====================
            st.header("1. Alternativas de mercado en la zona")
            st.markdown(f"**Zona analizada:** {zona} | **Superficie de referencia:** {superficie} m²")
            st.warning("Los precios de la tabla son **referencias orientativas** calculadas a partir del monto actual. Para uso empresarial serio, la empleada debe abrir los links de la tabla, verificar locales reales, precios actualizados y contactar a las inmobiliarias o dueños directamente.")

            # Construcción de slugs y links específicos
            zona_slug = zona.lower().replace(" ", "-").replace(",", "").replace(".", "").strip()
            precio_bajo = int(monto_actual * 0.80)
            precio_medio = int(monto_actual * 0.95)
            precio_alto = int(monto_actual * 1.10)

            # Links reales filtrados (se abren en nueva pestaña)
            link_zonaprop_bajo = f"https://www.zonaprop.com.ar/locales-comerciales-alquiler-{zona_slug}.html"
            link_argenprop = f"https://www.argenprop.com/locales-comerciales-alquiler-{zona_slug}"
            link_meli = f"https://listado.mercadolibre.com.ar/inmuebles/locales-comerciales/alquiler/{zona_slug}"

            alternativas = pd.DataFrame({
                "Tipo de búsqueda": [
                    "Locales más económicos",
                    "Locales en rango similar",
                    "Locales de mejor ubicación",
                    "Dueño directo (sin comisión)",
                    "Búsqueda general en la zona"
                ],
                "Rango de precio orientativo ($)": [
                    f"Hasta ${precio_bajo:,.0f}",
                    f"${precio_bajo:,.0f} – ${precio_medio:,.0f}",
                    f"${precio_medio:,.0f} – ${precio_alto:,.0f}",
                    "Variable (filtrar dueño directo)",
                    f"Desde ${precio_bajo:,.0f}"
                ],
                "Ahorro potencial estimado": [
                    "10–20 %",
                    "0–10 %",
                    "Puede ser superior",
                    "5–15 %",
                    "Variable"
                ],
                "Link ZonaProp": [link_zonaprop_bajo] * 5,
                "Link Argenprop": [link_argenprop] * 5,
                "Link Mercado Libre": [link_meli] * 5
            })

            # Mostrar tabla con links clickeables
            st.dataframe(
                alternativas,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Link ZonaProp": st.column_config.LinkColumn("ZonaProp", display_text="Abrir búsqueda"),
                    "Link Argenprop": st.column_config.LinkColumn("Argenprop", display_text="Abrir búsqueda"),
                    "Link Mercado Libre": st.column_config.LinkColumn("Mercado Libre", display_text="Abrir búsqueda")
                }
            )

            st.caption("Los links abren resultados reales y actualizados en cada portal. Desde ahí se pueden ver fotos, precios vigentes, ubicación exacta y datos de contacto de la inmobiliaria o del dueño.")

            # Gráfico de referencia
            fig = px.bar(
                x=["Más económicos", "Rango similar", "Mejor ubicación", "Dueño directo", "Promedio zona"],
                y=[precio_bajo, precio_medio, precio_alto, int(monto_actual * 0.90), int(monto_actual * 0.97)],
                title="Rangos de precio orientativos (verificar en portales)",
                labels={"x": "Tipo de local", "y": "Precio mensual estimado ($)"}
            )
            st.plotly_chart(fig, use_container_width=True)

            # ==================== 2. ANÁLISIS Y SUGERENCIAS CONTRACTUALES ====================
            st.header("2. Análisis del contrato actual y sugerencias de actualización")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Extracto del contrato cargado")
                st.text_area("Texto extraído (preview)", texto_preview, height=250, disabled=True)
            
            with col2:
                st.subheader("Sugerencias según marco vigente (2026)")
                st.markdown("""
                **Marco legal actual:**
                - Libertad contractual plena (DNU 70/2023 derogó Ley 27.551).
                - Plazo: libremente pactable (supletorio 3 años para comercial si no se indica).
                - Ajuste: cualquier índice (IPC, ICL, CER, fijo en USD, etc.).
                - Moneda: pesos o dólares a elección de las partes.
                - Depósito y anticipos: sin topes legales rígidos.
                
                **Recomendaciones prioritarias para la empresa:**
                - Preferir ajuste por **IPC** o tope de aumento anual.
                - Incluir cláusula de **rescisión anticipada** con penalidad razonable (ej. 1 mes).
                - Derecho de preferencia en renovación.
                - Especificar responsabilidades de mantenimiento y expensas.
                - Evitar ajustes mensuales; preferir trimestral o semestral.
                - Considerar precio en USD solo si hay ingresos dolarizados o cobertura.
                """)
            
            st.info("Estas sugerencias deben ser revisadas y adaptadas por el área legal antes de cualquier propuesta formal al propietario.")

            # ==================== 3. SIMULACIÓN DE 10 ESCENARIOS ====================
            st.header("3. Simulación de 10 escenarios de negociación")
            st.markdown("Escala de dificultad 1 (más fácil) a 10 (más difícil). En todos los casos el agente prioriza los intereses de la empresa y preserva la relación.")

            escenarios = [
                {
                    "nivel": 1,
                    "titulo": "Propietario flexible - Acepta primera oferta",
                    "perfil": "Dueño colaborativo, valora la continuidad del inquilino confiable.",
                    "estrategia": "Oferta ancla clara + agradecimiento por la relación. Cerrar rápido.",
                    "dialogo": f"Propietario: '¿Qué proponen para la renovación?'\nEmpresa: 'Mantenemos el monto actual de ${monto_actual:,.0f} o un ajuste mínimo del 2%. Valoramos mucho la relación de años.'\nPropietario: 'Perfecto, acepto.'",
                    "resultado": "Cierre en oferta ancla o muy cercana. Relación excelente."
                },
                {
                    "nivel": 2,
                    "titulo": "Propietario razonable - Pide ajuste moderado",
                    "perfil": "Busca actualización por inflación pero abierto a negociar.",
                    "estrategia": "Mostrar alternativas más baratas + proponer ajuste por IPC semestral.",
                    "dialogo": "Propietario: 'Necesito al menos un 8% de aumento.'\nEmpresa: 'Entendemos la inflación. En la zona hay opciones un 10% más económicas. Propongo +3% ahora y ajuste por IPC cada 6 meses.'",
                    "resultado": "Acuerdo en rango 3-5%. Relación preservada."
                },
                {
                    "nivel": 3,
                    "titulo": "Propietario con expectativas de mercado",
                    "perfil": "Conoce el mercado y cita precios de portales.",
                    "estrategia": "Presentar comparativo de alternativas + resaltar historial de pago puntual.",
                    "dialogo": "Propietario: 'En ZonaProp hay locales a ${int(monto_actual*1.1):,.0f}.'\nEmpresa: 'También hay a ${int(monto_actual*0.9):,.0f}. Somos inquilinos de larga data sin deudas. Propongo mantener o +2%.'",
                    "resultado": "Concesión controlada. Buen cierre."
                },
                {
                    "nivel": 4,
                    "titulo": "Propietario que pide ajuste por ICL o IPC alto",
                    "perfil": "Insiste en índice oficial completo.",
                    "estrategia": "Proponer tope o frecuencia menor + alternativas.",
                    "dialogo": "Propietario: 'Quiero el ajuste completo por IPC del período.'\nEmpresa: 'Podemos pactar IPC con tope del 6% anual o ajuste semestral. También evaluamos mudanza a local más económico.'",
                    "resultado": "Ajuste contenido. Relación estable."
                },
                {
                    "nivel": 5,
                    "titulo": "Propietario indeciso / con asesor",
                    "perfil": "Consulta con inmobiliaria o familiar.",
                    "estrategia": "Dar tiempo + enviar propuesta escrita profesional + alternativas.",
                    "dialogo": "Propietario: 'Tengo que consultar con mi contador.'\nEmpresa: 'Perfecto. Les enviamos propuesta formal con comparativo de mercado y beneficios de continuidad. Quedamos a disposición.'",
                    "resultado": "Cierre posterior favorable."
                },
                {
                    "nivel": 6,
                    "titulo": "Propietario que menciona otros interesados",
                    "perfil": "Presión de mercado / amenaza de no renovar.",
                    "estrategia": "Reforzar BATNA (alternativas) + valor de inquilino estable.",
                    "dialogo": "Propietario: 'Tengo dos interesados que pagan más.'\nEmpresa: 'Entendemos. Nosotros tenemos opciones más económicas en la zona. Preferimos continuar por la relación, pero necesitamos un precio competitivo.'",
                    "resultado": "Negociación más larga pero controlada."
                },
                {
                    "nivel": 7,
                    "titulo": "Propietario duro - Exige aumento fuerte",
                    "perfil": "Posición firme, poco flexible inicialmente.",
                    "estrategia": "Anclaje bajo + concesiones graduales + énfasis en costos de vacancia.",
                    "dialogo": "Propietario: 'Mínimo 12% de aumento o no renuevo.'\nEmpresa: 'Un aumento de esa magnitud nos obliga a evaluar mudanza. Proponemos +4% + ajuste semestral por IPC. La vacancia tiene costos para ambas partes.'",
                    "resultado": "Cierre en 5-7%. Relación tensa pero recuperable."
                },
                {
                    "nivel": 8,
                    "titulo": "Propietario con IA o asesoramiento profesional",
                    "perfil": "Usa herramientas o abogado que genera respuestas estructuradas.",
                    "estrategia": "Superior preparación de datos + profesionalismo + alternativas concretas.",
                    "dialogo": "Propietario (vía IA): 'Según análisis de mercado el valor justo es X.'\nEmpresa: 'Nuestros datos de portales y alternativas reales muestran rango Y. Presentamos comparativo detallado y propuesta equilibrada.'",
                    "resultado": "Ventaja por mejor preparación de datos. Cierre razonable."
                },
                {
                    "nivel": 9,
                    "titulo": "Propietario muy resistente + presión de mercado",
                    "perfil": "Poco colaborativo, prioriza maximizar ingreso.",
                    "estrategia": "Máxima claridad de BATNA + propuesta final con plazo de respuesta.",
                    "dialogo": "Propietario: 'No bajo de este monto.'\nEmpresa: 'Respetamos su posición. Tenemos alternativas viables más económicas. Nuestra oferta final es Z. Si no hay acuerdo, iniciaremos el proceso de mudanza.'",
                    "resultado": "Cierre o decisión de mudanza con datos. Relación limitada."
                },
                {
                    "nivel": 10,
                    "titulo": "Escenario más difícil - Propietario agresivo + IA avanzada",
                    "perfil": "Posición maximalista, respuestas rápidas y argumentadas con IA.",
                    "estrategia": "Datos superiores, profesionalismo extremo, enfoque en costos mutuos de ruptura, oferta final firme.",
                    "dialogo": "Propietario: 'Análisis con IA indica que el valor de mercado es 15% superior. No negociamos por debajo.'\nEmpresa: 'Nuestro relevamiento de alternativas reales y costos de relocalización muestra que un aumento superior al 5% no es viable. Oferta final: [monto]. Preferimos continuidad, pero la decisión empresarial prioriza la sostenibilidad.'",
                    "resultado": "Máxima protección de intereses. Posible mudanza o cierre en rango aceptable. Relación gestionada con profesionalismo."
                }
            ]

            for esc in escenarios:
                with st.expander(f"🔹 Nivel {esc['nivel']}/10 - {esc['titulo']}", expanded=(esc['nivel'] <= 2)):
                    st.markdown(f"**Perfil del propietario:** {esc['perfil']}")
                    st.markdown(f"**Estrategia recomendada:** {esc['estrategia']}")
                    st.markdown("**Ejemplo de diálogo:**")
                    st.code(esc['dialogo'], language=None)
                    st.success(f"**Resultado esperado:** {esc['resultado']}")

            # ==================== 4. RECOMENDACIÓN FINAL ====================
            st.header("4. Recomendación ejecutiva y plan de acción")
            
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("Oferta ancla recomendada", f"${oferta_ancla:,.0f}", f"-{objetivo_ahorro}%")
            with col_b:
                st.metric("Rango de negociación", f"${oferta_ancla:,.0f} - ${oferta_maxima:,.0f}")
            with col_c:
                st.metric("Monto actual", f"${monto_actual:,.0f}")

            st.subheader("Script de apertura recomendado")
            st.info(f"""
Estimado/a propietario/a:

Le contactamos en relación a la próxima renovación del contrato de locación del local ubicado en {zona} (Sucursal: {sucursal}).

Valoramos la relación construida a lo largo de estos años y el cumplimiento mutuo de las obligaciones.

Hemos realizado un análisis de mercado en la zona y encontramos alternativas competitivas. Nuestra propuesta inicial es renovar por un monto de ${oferta_ancla:,.0f} mensuales, con ajuste semestral por IPC y cláusulas actualizadas según la normativa vigente.

Quedamos a disposición para conversar y llegar a un acuerdo que sea beneficioso para ambas partes.

Saludos cordiales,
Equipo de Gestión de Sucursales
            """)

            st.subheader("Próximos pasos recomendados")
            st.markdown("""
            1. Revisar las alternativas de mercado en portales reales (ZonaProp, Argenprop).
            2. Validar sugerencias contractuales con el área legal.
            3. Enviar propuesta formal por escrito.
            4. Utilizar los escenarios según la respuesta del propietario.
            5. Documentar el resultado para mejora continua del proceso.
            """)

            st.success("✅ Análisis completo generado. Recuerde: esta herramienta apoya la decisión, no la reemplaza. Revisión legal y aprobación interna son obligatorias antes de contactar al propietario.")

else:
    st.info("👈 Cargue el contrato PDF y complete los datos en la barra lateral para comenzar el análisis.")

# Footer
st.markdown("---")
st.caption("Agente de Negociación de Alquileres | Uso interno | Versión 1.0 | Diciembre 2026")

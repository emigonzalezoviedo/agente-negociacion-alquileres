# Agente de Negociación de Alquileres - Sucursales

Aplicación Streamlit para apoyar la renovación de contratos de locación comercial de sucursales.

## Funcionalidades
- Carga de contrato actual (PDF)
- Análisis y sugerencias de actualización según marco legal argentino vigente (Código Civil y Comercial + DNU 70/2023)
- Búsqueda orientativa de alternativas de mercado
- Simulación de 10 escenarios de negociación (escala 1-10 de dificultad)
- Scripts de negociación priorizando intereses de la empresa y preservación de la relación
- Recomendación de oferta y plan de acción

## Requisitos
- Python 3.9+
- Las dependencias en `requirements.txt`

## Ejecución local
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Despliegue público (link para la empleada)
1. Subir este repositorio a GitHub (público o privado).
2. Ir a [share.streamlit.io](https://share.streamlit.io)
3. Conectar cuenta de GitHub y crear app apuntando a `app.py`.
4. Obtener el link público (ej: `https://tuusuario-alquileres-app.streamlit.app`).
5. (Opcional) Configurar contraseña en el código o en Secrets de Streamlit.

**Nota importante**: Esta herramienta es de apoyo a la decisión. Toda comunicación final al propietario y firma de contrato debe ser revisada por responsable legal y de la empresa. No reemplaza asesoramiento jurídico profesional.

## Disclaimer
Los datos de mercado son orientativos. Verificar siempre en portales actualizados (ZonaProp, Argenprop, etc.). Las simulaciones son escenarios ilustrativos.

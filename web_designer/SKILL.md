# 🎨 SKILL: Web Design & Conversion Layer

Este documento define la inteligencia operativa para la creación de activos digitales de alta conversión y dashboards de control financiero en el ecosistema **SADD**.

## 🎯 Objetivo
Transformar datos técnicos y métricas de negocio en interfaces visuales impactantes que faciliten la venta y el monitoreo de rentabilidad.

## 🏗️ Inventario de Software

### 📈 Accountly & Dashboards (`accountly/` & `accounting-dashboard/`)
*   **`main.py`**: Orquestador del dashboard financiero.
*   **`src/extractors.py`**: Conectores para la extracción de datos de ARCA (AFIP), Bancos (Santander, Credicoop), Mercado Pago y Western Union.
*   **`src/processors.py`**: Lógica de normalización contable y cálculo de saldos.
*   **`src/generator.py`**: Motor de renderizado que genera el `index.html` estático.
*   **`assets/`**: Librerías locales (Bootstrap, Chart.js, Dashboard.js) para asegurar la soberanía y velocidad de carga sin dependencias externas (CDN).

### 🚀 Landing Page Factory (`landing-page-generator/`)
*   **`landing-page-generator.py`**: Motor de generación dinámica de sitios.
    *   **Entrada**: Archivos CSV con datos de oferta y contacto.
    *   **Salida**:
        1.  **HTML Landing Page**: Diseño optimizado para conversión con CTAs integrados.
        2.  **Google Contacts CSV**: Archivo optimizado para importar contactos masivamente en móviles Android/iOS.
    *   **Integración**: Genera links de "Click-to-WhatsApp" con mensajes personalizados para automatizar el inicio de la conversación.

## 🚀 Guía de Operación

### Para monitoreo financiero:
1.  Asegurar que los volcados de datos (CSVs de bancos/MP) estén en las carpetas de origen.
2.  Ejecutar: `python accountly/main.py`.
3.  Abrir `index.html` para visualizar el estado financiero real.

### Para campañas de tráfico pago:
1.  Definir la oferta en un archivo CSV.
2.  Ejecutar: `python landing-page-generator.py`.
3.  Desplegar el HTML generado y cargar el CSV en Google Contacts para iniciar el seguimiento vía WhatsApp.

---
**Desarrollado por:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Versión:** 2026.05.12 | **Engineering Excellence**

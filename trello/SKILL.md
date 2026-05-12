# 📋 SKILL: Trello Integration & Data Export

Este documento define la inteligencia operativa para la extracción y gestión de datos desde Trello dentro del ecosistema **SADD**.

## 🎯 Objetivo
Centralizar la información de gestión de proyectos y prospección alojada en Trello, permitiendo su integración en la base de datos soberana `contactos.db`.

## 🏗️ Inventario de Software

### 🧩 Data Extraction
*   **`trello_extractor.py`**: Motor de exportación masiva.
    *   **Uso:** Conecta con el Workspace de Trello mediante API (Key/Token) o procesa volcados JSON.
    *   **Capacidades:**
        *   Mapeo de Tableros (Boards), Listas (Lists) y Tarjetas (Cards).
        *   Extracción de descripciones, comentarios y adjuntos.
        *   Detección de patrones de contacto (emails, sitios web) dentro de las tarjetas.
    *   **Salida:** Genera un archivo `trello_workspace_export.json` estructurado para su posterior ingesta por `data_extraction.py`.

## 🚀 Guía de Operación
1.  Verificar credenciales de API de Trello en el entorno local.
2.  Ejecutar el extractor: `python trello/trello_extractor.py`.
3.  Validar el archivo JSON generado.
4.  Utilizar `marketing_automation/data_extraction.py` para sincronizar los nuevos contactos con la base de datos central.

---
**Desarrollado por:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Versión:** 2026.05.12 | **Engineering Excellence**

# 🧹 SKILL: Data Scrubbing & Maintenance

Este documento define las capacidades del agente para el saneamiento, normalización y respaldo de la base de datos de leads en el ecosistema **SADD**.

## 🎯 Objetivo
Garantizar la integridad molecular de los datos, eliminando artefactos de extracción y normalizando campos críticos para asegurar la efectividad de las campañas de marketing.

## 🏗️ Inventario de Software

### 1. `db_backup.py` (Respaldo Preventivo)
*   **Uso:** Crea copias de seguridad de `contactos.db` con marca de tiempo.
*   **Destino:** `subagent-driven_development/marketing_automation/src/backups/`.
*   **Protocolo:** Ejecutar SIEMPRE antes de cualquier operación de escritura masiva.

### 2. `scrubber_base.py` (Motor de Reglas)
*   **Uso:** Biblioteca central de funciones de limpieza.
*   **Capacidades:**
    *   `clean_title()`: Normaliza títulos de cargos y empresas.
    *   `clean_email()`: Valida y limpia direcciones de correo.
    *   `clean_phone()`: Unifica formatos telefónicos internacionales.
    *   `clean_json_artifacts()`: Elimina basura de scraping (ej: `{"value": "..."}`) de direcciones y nombres.

### 3. `main_scrubber.py` (Orquestador de Limpieza)
*   **Uso:** Ejecuta el proceso de scrubbing sobre toda la base de datos `main`.
*   **Flujo:**
    1.  Carga registros.
    2.  Aplica reglas de `scrubber_base.py`.
    3.  Actualiza `contactos.db` de forma atómica.
*   **Comando:** `python data_scrubbing/main_scrubber.py`

## 🚀 Guía de Operación
1.  Realizar backup: `python data_scrubbing/db_backup.py`.
2.  Analizar estado actual de los datos (muestreo).
3.  Ejecutar scrubbing: `python data_scrubbing/main_scrubber.py`.
4.  Verificar resultados y regenerar dashboard de reportes.

---
**Desarrollado por:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Versión:** 2026.05.12 | **Engineering Excellence**

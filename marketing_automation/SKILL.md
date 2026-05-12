# 🚀 SKILL: Marketing Automation & Omnichannel Orchestration

Este documento define la inteligencia técnica para la ejecución de campañas omnicanal y gestión de leads en el ecosistema **SADD**.

## 🎯 Objetivo
Orquestar envíos masivos sincronizados (SMTP + Web Forms), extraer leads de fuentes dinámicas y mantener la soberanía de la comunicación digital.

## 🏗️ Inventario de Software

### 🧩 Core Orchestration
*   **`orchestrator.py`**: El cerebro central. Coordina en hilos paralelos el motor SMTP y el motor Web Form.
*   **`data_extraction.py`**: Extractor híbrido que escanea cuentas de correo (IMAP) y tableros de Trello para identificar nuevos leads.

### 📧 Email Marketing Suite (`src/e-mail_marketing_campaigns/`)
*   **`campaign_engine.py`**: Motor base para el envío de correos con lógica de `warm-up` y retardos humanos.
*   **`campaign_launcher.py`**: Interfaz de alto nivel para lanzar campañas secuenciales (SMTP -> IMAP -> Forms).
*   **`e-mail_marketing.py`**: Implementación robusta con auditoría IMAP integrada para detección de rebotes.
*   **`preflight_audit.py`**: Validador de infraestructura. Verifica credenciales y conectividad antes de lanzamientos.
*   **`imap_bot.py`**: Bot especializado en el monitoreo persistente de bandejas de entrada.
*   **`remarketing_engine.py`**: Motor de seguimiento que utiliza reportes previos para re-contactar prospectos con el mismo hilo.
*   **`find_unknown_leads.py`**: Escáner de base de datos para identificar registros incompletos o sin procesar.
*   **`node_sender/sender.js`**: Motor de alta velocidad en Node.js para envíos masivos optimizados.

### 📝 Web Form Testing (`src/e-mail_marketing_campaigns/form_tester/`)
*   **`main.py`**: Punto de entrada para el envío automatizado a formularios de contacto.
*   **`src/crawler_worker.py`**: Navega sitios web buscando formularios de contacto.
*   **`src/sender_worker.py`**: Ejecuta el envío de la propuesta comercial a través del formulario detectado.
*   **`src/pipeline_runner.py`**: Gestiona la cola de sitios a procesar.

### 📊 Reporting & Analytics (`src/reports/`)
*   **`dashboard_generator.py`**: Genera el tablero interactivo `dashboard.html` basado en `contactos.db`.
*   **`report_generator.py`**: Crea reportes ejecutivos en PDF sobre el rendimiento de las campañas.
*   **`gmail_report.py`**: Analiza especificamente el rendimiento en cuentas de Gmail.

### 📂 Support & Infrastructure (`src/backups/`)
*   **`db_manager.py`**: Utilidades de bajo nivel para consultas SQL seguras.
*   **`backup_manager.py`**: Gestión de rotación de copias de seguridad.

## 🚀 Protocolo de Ejecución
1.  **Carga:** Configurar `.env` con las variables de campaña.
2.  **Validación:** `python preflight_audit.py`.
3.  **Lanzamiento:** `python orchestrator.py`.
4.  **Monitoreo:** `python imap_bot.py`.
5.  **Cierre:** `python dashboard_generator.py`.

---
**Desarrollado por:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Versión:** 2026.05.12 | **Engineering Excellence**

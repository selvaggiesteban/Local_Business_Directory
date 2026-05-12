# 🎯 SKILL: Massive & Sovereign E-mail Marketing Orchestration

Este documento define la inteligencia operativa y técnica para la ejecución de campañas de Email Marketing de alto rendimiento dentro de la arquitectura **SADD (Subagent-driven development)**.

## 🏗️ Arquitectura del Módulo
El sistema opera bajo una lógica de **"8 Capas SMTP"** con rotación dinámica y persistencia en tiempo real en una base de datos de 170MB (`contactos.db`).

### 🧩 Componentes Core (Scripts)
1.  **`orchestrator.py` (El Cerebro):** Punto de entrada soberano. Gestiona la ejecución dual sincronizada de SMTP y Prospección Web (Forms), asegurando que la base de datos se actualice instantáneamente tras cada éxito.
2.  **`e-mail_marketing.py` (Motor SMTP):** El motor de "ADN Puro". 
    *   **Ritmo Humano:** Utiliza `get_delays()` para alternar esperas entre 1 y 10 minutos.
    *   **Auditoría IMAP:** Escaneo molecular de bandejas de entrada para detección de rebotes (Bounces) y alertas de seguridad.
    *   **Reporting:** Generación automática de reportes detallados en PDF y JSON.
3.  **`campaign_launcher.py`:** Orquestador de fase dual que recicla la lógica de envío y extracción IMAP, utilizando un pool cíclico de cuentas para maximizar la reputación del remitente.
4.  **`preflight_audit.py` (Seguridad):** Script de validación atómica. Verifica la salud de las conexiones SMTP e IMAP de todas las cuentas configuradas antes del despegue.
5.  **`remarketing_engine.py`:** Motor de seguimiento inteligente. Mapea destinatarios de campañas previas basándose en reportes CSV enriquecidos para retomar hilos de conversación de forma automatizada.
6.  **`node_sender/sender.js`:** Implementación en Node.js para envíos ultra-rápidos con rotación de 8 remitentes y soporte para múltiples proveedores (Gmail, Hostinger, dominios propios).

## 📊 Inteligencia de Datos (`contactos.db`)
El sistema utiliza una tabla maestra `main` con campos críticos de trazabilidad:
*   `smtp_procesado`: Flag binario (0/1) para evitar duplicidad de envíos.
*   `last_sender_account`: Registra qué cuenta de la flota realizó el último contacto.
*   `interaction_count`: Contador incremental para medir el "calor" del lead.
*   `conflict_flag`: Marcador para intervención manual en registros con múltiples emails.

## 🚀 Protocolo de Ejecución (SOP)

### 1. Fase de Pre-flight
Antes de iniciar cualquier campaña masiva, es obligatorio validar la infraestructura:
```bash
python src/e-mail_marketing_campaigns/preflight_audit.py
```

### 2. Configuración de Ráfagas
El sistema está diseñado para enviar en **ráfagas escalonadas**. La configuración ideal para 1000 contactos utiliza la rotación de las 8 cuentas activas, distribuyendo ~125 correos por cuenta con retardos variables para evitar el marcado como SPAM.

### 3. Lanzamiento Soberano
Para una campaña dual (Email + Form), se recomienda usar el orquestador:
```bash
python orchestrator.py
```

## 💡 Directivas de Comando Sugeridas
*   *"SADD: Extraé 1000 leads de contactos.db con smtp_procesado=0, validalos con preflight_audit y lanzá la campaña de ráfagas escalonadas usando la flota de 8 remitentes."*
*   *"Agente: Ejecutá el remarketing_engine sobre el último reporte de 'Propuesta SEO', cambiando el asunto a 'Seguimiento Estratégico' y manteniendo el mismo remitente original."*

## 🧹 Data Scrubbing & Enrichment
El sistema incluye un módulo especializado en la limpieza y normalización de datos para garantizar la máxima calidad en las campañas y la integridad del dashboard.

### 🧩 Componentes de Limpieza
Ubicados en `C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\data_scrubbing`:
1.  **`db_backup.py`**: Genera respaldos automáticos con timestamp en la carpeta de backups antes de cualquier operación crítica.
2.  **`scrubber_base.py`**: Biblioteca de utilidades para:
    *   **Normalización de Emails**: Eliminación de prefijos espurios y validación de extensiones.
    *   **Saneamiento de Geografía**: Eliminación de artefactos JSON en campos de dirección, ciudad y país.
    *   **Normalización de Países**: Mapeo de códigos a nombres completos.
3.  **`main_scrubber.py`**: Orquestador de limpieza que procesa la base de datos siguiendo las directivas de seguridad aprobadas.

### 🚀 Protocolo de Mantenimiento
Para mantener la salud de la base de datos, se recomienda ejecutar el proceso de scrubbing semanalmente o tras importaciones masivas:
```bash
cd C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\data_scrubbing
python main_scrubber.py
```

### 📊 Actualización de Métricas
Tras la limpieza, es imperativo regenerar el dashboard para reflejar el estado real de los prospectos:
```bash
cd C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\src\reports
python dashboard_generator.py
```

---
**Desarrollado por:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Versión:** 2026.05.12 | **Engineering Excellence**

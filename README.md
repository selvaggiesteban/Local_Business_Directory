<div align="center">

# 🚀 Subagent-Driven Marketing Automation

**Un ecosistema robusto de automatización de marketing, prospección inteligente y gestión masiva de leads impulsado por agentes y bots.**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://sqlite.org/)
[![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=flat-square&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=flat-square&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)

</div>

---

## 📖 Descripción del Proyecto

Este proyecto es una plataforma integral para la gestión automatizada de campañas de email marketing y consolidación de audiencias. Diseñado para operar sobre bases de datos masivas (actualmente soportando bases de **+450,000 contactos**), el sistema integra bots de control remoto vía correo electrónico (IMAP), descubrimiento automatizado de prospectos, y un dashboard de métricas analíticas generado dinámicamente.

El enfoque **"Subagent-Driven"** modulariza tareas complejas en scripts especializados (bots) que interactúan entre sí para limpiar datos, extraer KPIs, monitorear inboxes y lanzar campañas de remarketing.

---

## ✨ Características Principales

*   🤖 **Bot de Control Remoto (IMAP):** Un demonio que escucha en segundo plano comandos en lenguaje natural (ej. *"¿Cómo va?"*, *"estado"*) enviados a un correo administrador, respondiendo instantáneamente con diagnósticos o ejecutando campañas.
*   🕵️ **Lead Discovery Automático (`find_unknown_leads`):** Escanea continuamente tus bandejas de entrada para detectar remitentes que no están en tu base de datos, cruzando dominios para identificar nuevos contactos ("Nuevos Externos" o "Coincidencias de Dominio").
*   📊 **Dashboard de KPIs Dinámico (`panel.html`):** Interfaz analítica construida con TailwindCSS y Chart.js que visualiza la salud de la base de datos (Entregabilidad SMTP, Omnicanalidad, Densidad de datos por sector).
*   🔄 **Generador de Reportes Automatizado:** Script en Python que analiza la base de datos SQLite y actualiza sintácticamente el DOM del Dashboard HTML en tiempo real sin romper el diseño.
*   🗄️ **Motor de Datos Masivos:** Procesamiento eficiente de registros SQL, detección de anomalías (JSON malformados en geografía, emails inválidos) y segmentación avanzada por entidad y país.

---

## 📂 Estructura del Proyecto

```text
📁 subagent-driven_development/
├── 📄 find_unknown_leads.py       # Escáner IMAP para descubrimiento de nuevos prospectos
├── 📁 marketing_automation/
│   ├── 📄 panel.html              # Dashboard visual interactivo (Tailwind + Chart.js)
│   └── 📁 src/
│       ├── 🤖 imap_bot.py         # Bot principal: monitoreo y ejecución remota NLP
│       ├── 📁 reports/
│       │   └── 📊 dashboard_generator.py  # Script inyector de métricas en panel.html
│       └── 📁 e-mail_marketing_campaigns/
│           ├── 🤖 imap_bot_old.py # Bot legacy (control por menú numérico)
│           ├── ⚙️ ping_campaign.py        # Diagnóstico de campañas
│           └── ⚙️ remarketing_engine.py   # Motor de remarketing dirigido
└── 📁 data/
    └── 🗄️ contacts.db             # Base de datos SQLite (+450k leads) - No versionada
```

---

## 🛠️ Instalación y Configuración

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/subagent-driven_development.git
cd subagent-driven_development
```

### 2. Entorno Virtual y Dependencias
Se recomienda utilizar un entorno virtual (venv).
```bash
python -m venv venv
# Activar entorno (Windows)
.\venv\Scripts\activate
# Activar entorno (Linux/Mac)
source venv/bin/activate

# Instalar dependencias necesarias
pip install python-dotenv
```

### 3. Variables de Entorno (`.env`)
Crea un archivo `.env` en el directorio raíz o dentro de `src/` con la siguiente configuración:
```env
IMAP_ADMIN_EMAIL=tu.correo@admin.com
IMAP_APP_PASSWORD=tu_contraseña_de_aplicacion
SMTP_ACCOUNTS=cuenta1@dominio.com|pass1,cuenta2@dominio.com|pass2
```

---

## 🚀 Uso del Sistema

### 📊 Actualizar el Dashboard
Para generar las últimas métricas desde `contacts.db` e inyectarlas en la interfaz visual `panel.html`:
```bash
python marketing_automation/src/reports/dashboard_generator.py
```
*Abre `panel.html` en cualquier navegador web para visualizar los resultados actualizados.*

### 🤖 Iniciar el Bot de Control Remoto
Para activar el asistente virtual que monitoreará tu bandeja de entrada en busca de comandos administrativos:
```bash
python marketing_automation/src/imap_bot.py
```
*Tip: Envía un correo a tu `IMAP_ADMIN_EMAIL` con el texto "ping" o "estado" para recibir un reporte automático.*

### 🕵️ Buscar Nuevos Leads
Escanea tus correos recientes para capturar contactos no registrados en tu base de datos:
```bash
python find_unknown_leads.py
```

---

## ⚠️ Problemas Conocidos y Roadmap (TODOs)

- [ ] **Limpieza de Datos (Data Cleansing):** Múltiples registros en `contacts.db` contienen artefactos JSON (`"postal_code":""`) en las columnas geográficas que deben ser normalizados.
- [ ] **Validación de Correos:** Implementar regex para purgar rutas de archivos (ej. `2x.png`) guardadas erróneamente en el campo `Email_Principal`.
- [ ] **Refactorización de Bot Legacy:** Migrar completamente las funciones de `imap_bot_old.py` (Opciones 1 al 5) al nuevo sistema NLP de `imap_bot.py`.
- [ ] **Integración de Envíos Masivos:** Conectar métricas dinámicas de rebote (SMTP) y lecturas directamente al dashboard HTML.

---

## 📄 Licencia

Este proyecto es de uso privado. Todos los derechos reservados. Desarrollado por **Esteban Selvaggi**.

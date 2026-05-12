# SADD: Subagent-driven development
## La arquitectura soberana para el dominio digital y la supremacía en el mercado

![Autoridad de mercado](https://img.shields.io/badge/Autoridad-Alto_rendimiento-gold?style=for-the-badge)
![Cumplimiento](https://img.shields.io/badge/Cumplimiento-Excelencia_legal-blue?style=for-the-badge)
![Seguridad](https://img.shields.io/badge/Seguridad-Arquitectura_zero_trace-green?style=for-the-badge)
![ROI](https://img.shields.io/badge/ROI-Grado_corporativo-brightgreen?style=for-the-badge)

---

## Resumen ejecutivo: el activo estratégico definitivo
Subagent-driven development (SADD) no es solo código; es un activo estratégico de propiedad intelectual diseñado y desarrollado por Esteban Selvaggi. Representa una arquitectura de orquestación autónoma que fusiona la potencia de la inteligencia artificial con motores de ejecución industrial para dominar los tres pilares del éxito en el mercado: captación, conversión y posicionamiento.

Este ecosistema te permite operar con la agilidad de una startup y la fuerza de una multinacional, eliminando la dependencia de plataformas externas y centralizando toda la inteligencia en una infraestructura propia, soberana y optimizada para resultados reales.

---

## Arquitectura de la flota (Core product suites)

SADD se organiza en cuatro divisiones de alto rendimiento, orquestadas por un cerebro central para potenciar tus automatizaciones de marketing:

### 1. Marketing automation suite (Automatizaciones de marketing)
El motor de ejecución omnicanal para que domines el alcance.
*   E-mail marketing pro: sistema de orquestación masiva con rotación de 8 capas smtp, auditoría imap en tiempo real y limpieza automática de rebotes.
*   Web form tester: agente autónomo de prospección mediante validación y envío en formularios de contacto.
*   Omnichannel gateway: integración estratégica para messenger y whatsapp, asegurando que no se te escape ningún lead.

### 2. SEO manager & content factory (Posicionamiento web)
La fábrica de autoridad para un posicionamiento web técnico y dominante.
*   Aggressive content engine: generador de contenido masivo optimizado para seo, capaz de inyectar artículos en Wordpress vía wp-cli.
*   Site auditor & crawler: herramientas de análisis profundo para identificar brechas en la competencia y mejorar tu visibilidad online.
*   Rankmath integration: automatización de metadatos técnicos para que indexés antes que nadie.

### 3. Web designer & conversion layer (Diseño web)
Diseño web de alto impacto orientado 100% a tus resultados financieros.
*   Accountly & dashboards: sistemas de visualización financiera y contable (Bootstrap/Chart.js) para que sigás tus métricas críticas.
*   Landing page generator: motor de creación dinámica de sitios optimizados para campañas de publicidad de alta conversión.
*   UX/UI optimization: arquitectura reactiva diseñada para retener al usuario y cerrar la venta.

### 4. Industrial web scraper (Inteligencia de mercado)
Tu fuente de verdad y extracción de datos para campañas de marketing digital.
*   Industrial crawlers: motores especializados en la extracción molecular de leads desde Kompass, Paginasamarillas y Linkedin.
*   Competitor research: análisis profundo de e-commerce para que detectés tendencias y precios de la competencia al toque.
*   CRM V2 engine: base de datos enriquecida de 170mb con lógica de limpieza y trazabilidad total de la fuente_dato.

---

## Diagrama de orquestación SADD
```mermaid
graph TD
    A[Orquestador central] --> B[Marketing automation]
    A --> C[SEO manager]
    A --> D[Web scraper]
    A --> E[Web designer]
    B --> B1[SMTP/IMAP]
    B --> B2[WhatsApp/Messenger]
    C --> C1[WP-CLI Publisher]
    C --> C2[Fábrica de contenido IA]
    D --> D1[Leads industriales]
    D --> D2[Inteligencia de mercado]
    E --> E1[Landing pages]
    E --> E2[Dashboards Accountly]
    subgraph "CRM V2 (Datos soberanos)"
    F[(contactos.db)]
    end
    B & C & D --> F
```

---

## Ejecución técnica: prompts de comando (CLI)
SADD se opera mediante directivas de consola de alta precisión. A continuación, se detallan los comandos disponibles para cada suite:

### 1. Marketing Automation & Orquestación
*   **Orquestador Dual (SMTP + Web Forms):**
    `python marketing_automation/orchestrator.py`
    *Configuración vía .env: SUBJECT, MESSAGE_BODY, EMAIL_LIST, DOMAINS_LIST.*
*   **Extracción de leads (IMAP + Trello):**
    `python marketing_automation/data_extraction.py`
*   **Lanzador Secuencial de Campañas:**
    `python marketing_automation/src/e-mail_marketing_campaigns/campaign_launcher.py`
*   **Auditoría de Conectividad (Pre-flight):**
    `python marketing_automation/src/e-mail_marketing_campaigns/preflight_audit.py`
*   **Monitoreo de Rebotes IMAP:**
    `python marketing_automation/src/e-mail_marketing_campaigns/imap_bot.py`

### 2. SEO Manager & Content Factory
*   **SEO Content Generator (Fase 1 - Extracción):**
    `python seo_manager/seo-content-generator/seo_content_generator.py --sitemap <URL_SITEMAP> --phase 1`
*   **SEO Content Generator (Fase 2 - IA Content):**
    `python seo_manager/seo-content-generator/seo_content_generator.py --excel <ARCHIVO_EXCEL> --phase 2`
*   **WordPress SEO Crawler:**
    `python seo_manager/wordpress-seo-crawler/wordpress_seo_crawler.py <URL_SITIO> -m 100 -o reporte_seo.csv`

### 3. Industrial Web Scrapers
*   **Smart Research Assistant (Interactivo):**
    `python web_scraper/smart-research-assistant/main.py`
*   **Investigación de Competencia E-commerce:**
    `python web_scraper/ecommercer-competitor-research/ecommerce_competitor_research.py`
*   **Scraper de Kompass:**
    `python web_scraper/kompass_web_scraper/kompass_scraper.py`
*   **Scraper de Páginas Amarillas:**
    `python web_scraper/paginasamarillas_web_scraper/paginasamarillas_web_scraper.py`
*   **Crawler de Keywords Long-Tail:**
    `python web_scraper/long-tail-keyword-crawler/src/main.py`

### 4. Data Scrubbing & Mantenimiento
*   **Limpieza Masiva de Base de Datos:**
    `python data_scrubbing/main_scrubber.py`
*   **Backup de Seguridad:**
    `python data_scrubbing/db_backup.py`

### 5. Web Design & Dashboards
*   **Landing Page Generator:**
    `python web_designer/landing-page-generator/landing-page-generator.py`
*   **Accountly Financial Dashboard:**
    `python web_designer/accountly/main.py`
*   **Trello Workspace Extractor:**
    `python trello/trello_extractor.py`

---

## Marco legal y blindaje de responsabilidad
SADD está diseñado para operar bajo los estándares más estrictos del Código civil y comercial de la nación (Argentina):
*   Responsabilidad laboral: optimizamos tu tiempo mediante el concepto de aumento de capacidad, eliminando el laburo repetitivo sin descuidar tu juicio ético.
*   Buena fe comercial (Art. 9): lógica programada para cumplir con la lealtad comercial en todas tus campañas de publicidad.
*   Protección de datos (Ley 25.326): arquitectura pensada para que mantengás la soberanía de la información en tus servidores locales.

---

## Valor comercial: ¿por qué invertir en SADD?
*   Chau opex: olvidate de pagar suscripciones mensuales en dólares a plataformas de terceros.
*   Escalabilidad al palo: procesá desde cientos hasta millones de datos con el mismo rigor técnico.
*   Dueño de todo: sos el dueño del código, de los datos y de la infraestructura. Sin vueltas ni intermediarios.

---

## Dirección técnica
Esteban Selvaggi
Digital architect & software engineer
🌐 [selvaggiesteban.dev](https://selvaggiesteban.dev)
🔗 [LinkedIn](https://www.linkedin.com/in/selvaggiesteban/)

---
"SADD: transformamos el código fuente en el arma definitiva para que domines el mercado digital."

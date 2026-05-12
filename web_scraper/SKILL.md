# 🕵️ SKILL: Industrial Web Scraper & Market Intelligence

Este documento define la inteligencia operativa para la extracción molecular de datos y la inteligencia de mercado competitiva en el ecosistema **SADD**.

## 🎯 Objetivo
Transformar el vasto océano de datos web en una base de datos de leads calificados y conocimiento profundo sobre la competencia.

## 🏗️ Inventario de Software

### 🧠 Smart Research Assistant (`smart-research-assistant/`)
*   **`main.py`**: Punto de entrada interactivo para investigación de keywords.
*   **`src/search_engine.py`**: Orquestador de búsquedas en múltiples motores.
*   **`src/scraper.py`**: Motor de extracción de texto limpio desde URLs.
*   **`src/analyzer.py`**: Lógica de procesamiento de lenguaje natural (NLP) para resumir y estructurar el corpus.
*   **`src/html_generator.py`**: Generador de artículos SEO optimizados.
*   **`src/pdf_generator.py`**: Generador de reportes ejecutivos en PDF.
*   **`src/local_search.py`**: Buscador especializado en datos locales (GBP).

### 🕷️ Industrial Crawlers
*   **`kompass_scraper.py`**: Scraper especializado en el directorio industrial Kompass.
*   **`paginasamarillas_web_scraper.py`**: Motor de extracción para Páginas Amarillas España.
*   **`ecommerce_competitor_research.py`**: Analizador de precios. Compara productos propios contra MercadoLibre y Google Shopping.

### 🔍 Long-Tail Keyword Crawler (`long-tail-keyword-crawler/`)
*   **`src/main.py`**: Orquestador del rastreo de palabras clave de larga cola.
*   **`src/core/engine.py`**: Motor de ejecución multi-hilo.
*   **`src/crawlers/`**: Implementaciones específicas para Google y Bing.
*   **`src/scrapers/serp_scraper.py`**: Extractor de resultados de búsqueda (SERPs).
*   **`investigate_local_competitors.py`**: Script especializado en el análisis de competidores por zona geográfica.

## 🚀 Guía de Operación

### Para prospección masiva:
1.  Elegir el scraper adecuado (Kompass/PaginasAmarillas).
2.  Ejecutar el script y esperar la generación del archivo de salida.
3.  Importar resultados a `contactos.db` tras pasar por `data_scrubbing`.

### Para creación de contenido estratégico:
1.  Ejecutar `python smart-research-assistant/main.py`.
2.  Introducir la keyword objetivo.
3.  Revisar el HTML y PDF generados en la carpeta `reports`.

---
**Desarrollado por:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Versión:** 2026.05.12 | **Engineering Excellence**

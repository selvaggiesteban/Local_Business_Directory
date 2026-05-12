# 📈 SKILL: SEO Manager & Content Factory

Este documento define la inteligencia operativa para el posicionamiento web técnico y la generación masiva de contenido estratégico en el ecosistema **SADD**.

## 🎯 Objetivo
Transformar el análisis técnico de sitios web en estrategias de contenido de alta conversión e inyectar autoridad mediante automatización IA.

## 🏗️ Inventario de Software

### 🧪 SEO Analysis & Generation (`seo-content-generator/`)
*   **`seo_content_generator.py`**: El motor principal de la suite.
    *   **Modo New Site**: Procesa un brief de negocio para crear una estrategia desde cero.
    *   **Modo Existing Site**: Analiza sitemaps y URLs para optimización.
    *   **Sistema de 2 Fases**:
        1.  **Fase 1 (`--phase 1`)**: Extracción de arquitectura y generación de Excel base.
        2.  **Fase 2 (`--phase 2`)**: Producción de contenido IA basado en keywords definidas por el usuario.
    *   **Soporte Multiformato**: Procesa `.txt`, `.docx`, `.pdf` para briefs.
    *   **Research**: Integración con Selenium para investigación competitiva en buscadores.

### 🕷️ WordPress Intelligence (`wordpress-seo-crawler/`)
*   **`wordpress_seo_crawler.py`**: Crawler especializado en la arquitectura de WordPress.
    *   **Extracción**: Metadatos SEO, headers (H1-H6), enlaces internos/externos, y atributos ALT de imágenes.
    *   **Análisis**: Identifica CTAs y brechas de contenido.
    *   **Salida**: Reportes CSV detallados para auditorías rápidas.
*   **`ejemplo_uso.py`**: Script de referencia para la implementación rápida del crawler en nuevos proyectos.

## 🚀 Protocolo de Ejecución

### Para sitios nuevos:
1.  Preparar el brief en la carpeta correspondiente.
2.  Ejecutar: `python seo_content_generator.py --brief <archivo> --mode new`.

### Para optimización de sitios existentes:
1.  **Auditoría inicial**: `python wordpress_seo_crawler.py <URL>`.
2.  **Extracción técnica**: `python seo_content_generator.py --sitemap <URL> --phase 1`.
3.  **Refinamiento**: Editar el Excel `analisis-seo-completo.xlsx` con las keywords objetivo.
4.  **Generación final**: `python seo_content_generator.py --excel <archivo> --phase 2`.

---
**Desarrollado por:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Versión:** 2026.05.12 | **Engineering Excellence**

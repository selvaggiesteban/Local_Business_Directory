---
name: seo-site-auditor
description: Auditoría técnica SEO completa de sitios web. Actívalo cuando el usuario pida revisar un sitio, detectar errores SEO, analizar velocidad, estructura, rastreo, indexación, Core Web Vitals, links rotos o estado general del SEO técnico. Triggers: auditoría, audit, revisar sitio, analizar sitio, errores SEO, problemas técnicos, Core Web Vitals, indexación, crawl, rastreo, sitemap, robots.txt.
---

# SEO Site Auditor

Skill para realizar auditorías técnicas SEO completas de sitios web. Produce un reporte priorizado con problemas encontrados y recomendaciones accionables.

## Objetivo

Identificar todos los problemas técnicos que impiden o limitan el posicionamiento orgánico del sitio, priorizados por impacto.

## Cuándo usarlo

Usar cuando el usuario pida:
- Auditoría o análisis técnico del sitio
- Revisar errores SEO, problemas de indexación o rastreo
- Evaluar velocidad, Core Web Vitals o experiencia de usuario técnica
- Revisar estructura de URLs, links internos o arquitectura
- Analizar robots.txt, sitemap.xml o meta robots

## Inputs requeridos

- URL del sitio a auditar (dominio completo con http/https)
- Acceso a GSC si está disponible (para datos reales de indexación)
- CMS y plugin SEO utilizado (WordPress + Yoast, RankMath, etc.)
- Prioridades del cliente (¿qué le preocupa más?)

## Proceso paso a paso

1. **Rastreo básico** — Verificar robots.txt, sitemap.xml, canonicals y directivas de indexación
2. **Indexación** — Revisar qué páginas están indexadas vs excluidas (GSC o site:dominio.cl)
3. **Estructura de URLs** — Evaluar permalinks, profundidad de carpetas, URLs amigables
4. **Contenido duplicado** — Detectar páginas con contenido similar, sin canonical o paginación mal configurada
5. **Links internos** — Revisar links rotos (404), redirecciones en cadena y huérfanos
6. **Velocidad y Core Web Vitals** — LCP, CLS, FID/INP usando PageSpeed Insights
7. **Mobile-first** — Verificar que el sitio es responsive y pasa el test de mobile de Google
8. **Datos estructurados / Schema** — Revisar si tiene schema y si está bien implementado
9. **Meta tags** — Revisar títulos SEO, meta descripciones, Open Graph y ausencias
10. **HTTPS y seguridad** — Confirmar certificado SSL, mixed content y redirecciones http→https

## Output esperado

Reporte estructurado con:
- **Resumen ejecutivo** (estado general del sitio en 3-5 líneas)
- **Problemas críticos** (impacto alto — solucionar primero)
- **Problemas medios** (mejoras importantes)
- **Mejoras menores** (nice-to-have)
- **Tabla de prioridades** con: problema / impacto / esfuerzo / recomendación

Guardar en: `/outputs/YYYYMMDD_auditoria_seo_[cliente].md`

## Reglas y restricciones

- NUNCA recomendar eliminar páginas indexadas sin confirmar con el cliente
- NUNCA modificar archivos del sitio directamente — solo reportar y recomendar
- Siempre explicar el impacto de cada problema en lenguaje simple (no solo técnico)
- Priorizar por impacto en tráfico orgánico, no por facilidad de implementación

## Referencias

| Archivo | Qué contiene |
|---|---|
| `context/empresa.md` | URL del sitio, CMS, herramientas disponibles |
| `context/reglas.md` | Restricciones operativas y accesos |
| `context/servicios.md` | Alcance del servicio SEO contratado |

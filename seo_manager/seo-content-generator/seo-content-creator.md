---
name: seo-content-creator
description: Creación y optimización de contenido SEO para posicionar en Google. Actívalo cuando el usuario pida escribir un artículo, optimizar una página, crear contenido web, redactar meta títulos o descripciones, mejorar headings, o cualquier tarea de escritura orientada a SEO. Triggers: escribir artículo, crear contenido, optimizar página, blog post, meta título, meta descripción, heading, H1, H2, contenido SEO, redactar.
---

# SEO Content Creator

Skill para crear y optimizar contenido web orientado a posicionamiento orgánico en Google. Produce textos listos para publicar: estructurados, optimizados y útiles para el usuario.

## Objetivo

Crear contenido que satisfaga la intención de búsqueda del usuario y cumpla con los criterios de calidad de Google (E-E-A-T), mientras incorpora las keywords objetivo de forma natural.

## Cuándo usarlo

Usar cuando el usuario pida:
- Escribir artículos de blog optimizados para SEO
- Redactar páginas de servicio o landing pages
- Optimizar contenido existente (mejorar su SEO sin reescribirlo entero)
- Crear meta títulos y meta descripciones
- Definir estructura de headings (H1, H2, H3) para un artículo
- Generar alt text para imágenes
- Crear FAQs para schema markup

## Inputs requeridos

- Keyword principal objetivo
- Keywords secundarias o LSI (si las hay)
- Intención de búsqueda: ¿qué busca el usuario con esa keyword?
- Tipo de contenido: artículo informacional / página de servicio / landing / FAQ
- Extensión aproximada deseada
- Tono: formal / cercano / técnico / divulgativo
- URL o slug donde se publicará

## Proceso paso a paso

1. **Analizar la intención** — ¿Qué quiere ver alguien que busca esta keyword? Informarse, comparar, comprar, contactar.
2. **Revisar la competencia** — ¿Qué estructura tienen los top 3 resultados actuales en Google para esa keyword?
3. **Definir estructura** — H1, H2s y H3s que cubran el tema en profundidad y capturen keywords secundarias
4. **Escribir el contenido** — Natural, útil, sin keyword stuffing. Densidad objetivo: 1-2% keyword principal
5. **Meta título** — Máx. 60 caracteres, incluir keyword principal, generar curiosidad o urgencia
6. **Meta descripción** — Máx. 155 caracteres, incluir keyword, llamada a la acción clara
7. **Alt text de imágenes** — Descriptivo, incluir keyword cuando sea natural
8. **Revisión E-E-A-T** — ¿El contenido demuestra experiencia, expertise, autoridad y confianza?
9. **Checklist final** — Keyword en H1, en primer párrafo, en al menos un H2, en meta título y descripción

## Output esperado

Documento con:
- **Meta título** (con conteo de caracteres)
- **Meta descripción** (con conteo de caracteres)
- **Slug sugerido**
- **Contenido completo** con headings en formato Markdown (H1, H2, H3)
- **Alt text** para las imágenes sugeridas
- **FAQ** al final si aplica (para schema markup)

Guardar en: `/outputs/YYYYMMDD_articulo_[keyword-slug].md`

## Reglas y restricciones

- NUNCA hacer keyword stuffing — el texto debe sonar natural
- NUNCA inventar datos, estadísticas o citas sin fuente verificable
- El H1 debe ser único en el sitio — no duplicarlo en otra página
- Meta título máximo 60 caracteres (idealmente 50-55)
- Meta descripción máximo 155 caracteres
- Mínimo 800 palabras para posts de blog, 300 para páginas de servicio
- Siempre escribir para el humano primero, para Google segundo
- Usar lenguaje natural en español de Chile

## Referencias

| Archivo | Qué contiene |
|---|---|
| `context/empresa.md` | Tono de comunicación, idioma, mercado objetivo |
| `context/servicios.md` | Terminología del negocio, productos/servicios |
| `context/reglas.md` | Restricciones de formato y estilo |

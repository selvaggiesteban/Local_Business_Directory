---
name: seo-aggressive-strategy
description: Estrategia SEO agresiva de keywords y plan de contenidos para posicionar un sitio en Google. Actívalo cuando el usuario pida encontrar keywords, analizar competencia orgánica, crear un plan de contenidos SEO, identificar oportunidades de posicionamiento, o diseñar la estrategia SEO del cliente. Triggers: keywords, palabras clave, estrategia SEO, plan de contenidos, competencia orgánica, oportunidades, posicionamiento, keyword research.
---

# SEO Aggressive Strategy

Skill para diseñar estrategias de keywords y planes de contenidos enfocados en resultados rápidos y posicionamiento orgánico sostenible.

## Objetivo

Identificar las palabras clave con mayor potencial de conversión y menor competencia para el cliente, y traducirlas en un plan de contenidos accionable.

## Cuándo usarlo

Usar cuando el usuario pida:
- Investigación de palabras clave (keyword research)
- Análisis de la competencia orgánica
- Plan de contenidos SEO para los próximos meses
- Encontrar oportunidades de posicionamiento rápido
- Definir la arquitectura de contenido del sitio

## Inputs requeridos

- Nicho / industria del cliente
- Productos o servicios principales
- Mercado objetivo (Chile, Latam, global)
- Sitios de competencia directa (si los conoce)
- Herramientas disponibles (Ahrefs, SEMrush, Ubersuggest, Google KP, etc.)
- Objetivo: ¿tráfico informacional, transaccional, o mixto?

## Proceso paso a paso

1. **Seed keywords** — Listar las 10-20 palabras clave semilla del negocio
2. **Expansión** — Usar herramientas o razonamiento semántico para expandir: variantes, long-tails, preguntas frecuentes
3. **Clasificación por intención** — Informacional / Navegacional / Transaccional / Comercial
4. **Priorización** — Cruzar volumen de búsqueda + dificultad KD + relevancia comercial
5. **Análisis de competencia** — Ver qué keywords rankean los competidores directos y cuáles son vulnerables
6. **Quick wins** — Identificar keywords con baja dificultad y tráfico razonable para atacar primero
7. **Mapa de contenidos** — Asignar cada keyword a una URL: existente o a crear
8. **Calendario editorial** — Proponer orden de publicación según prioridad y esfuerzo

## Output esperado

1. **Tabla de keywords** con: keyword / intención / volumen estimado / KD / URL asignada / prioridad
2. **Análisis de competencia** (top 3 competidores, sus páginas más fuertes, gaps)
3. **Calendario editorial** con fechas tentativas y tipo de contenido
4. **Quick wins identificados** (listado separado para atacar en las primeras 4 semanas)

Guardar en: `/outputs/YYYYMMDD_estrategia_keywords_[cliente].md`

## Reglas y restricciones

- Siempre priorizar long-tails con intención transaccional — convierten mejor
- No atacar keywords con KD > 70 si el dominio tiene DR < 30
- Incluir siempre keywords con el modificador geográfico (ej: "+ Chile", "+ Santiago") para clientes locales
- No proponer más de 20 artículos en el calendario del primer mes — mejor pocos y bien ejecutados
- Verificar que no haya canibalización entre las URLs asignadas

## Referencias

| Archivo | Qué contiene |
|---|---|
| `context/empresa.md` | Negocio, mercado objetivo, herramientas disponibles |
| `context/servicios.md` | Productos y servicios del cliente para mapear intención |
| `context/reglas.md` | Restricciones del proyecto |

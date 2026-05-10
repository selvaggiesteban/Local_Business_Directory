---
name: seo-dashboard
description: Reportes de performance SEO y análisis de métricas. Actívalo cuando el usuario pida un reporte SEO, revisar resultados, analizar datos de Google Search Console o GA4, ver evolución de posiciones, clics o impresiones, interpretar métricas o preparar un informe para el cliente. Triggers: reporte SEO, informe, métricas, GSC, Google Search Console, GA4, posiciones, clics, impresiones, performance, resultados, evolución.
---

# SEO Dashboard

Skill para generar reportes de performance SEO, interpretar datos de Google Search Console y GA4, y presentar resultados al cliente de forma clara y accionable.

## Objetivo

Traducir los datos de herramientas SEO en insights concretos: qué está funcionando, qué no, por qué, y cuáles son los próximos pasos.

## Cuándo usarlo

Usar cuando el usuario pida:
- Reporte mensual de SEO
- Análisis de métricas de GSC o GA4
- Revisar evolución de posiciones / clics / impresiones
- Identificar páginas que ganaron o perdieron tráfico
- Preparar informe para presentar al cliente
- Diagnosticar una caída de tráfico orgánico

## Inputs requeridos

- Período del reporte (mes actual vs mes anterior, o año vs año)
- Datos de GSC: clics, impresiones, CTR promedio, posición promedio
- Datos de páginas más vistas y keywords principales
- Datos de GA4 si están disponibles (sesiones orgánicas, conversiones)
- Hitos del período: cambios en el sitio, publicaciones nuevas, updates de Google

## Proceso paso a paso

1. **Recopilar datos** — Pedir al usuario los exports de GSC / GA4 o los datos disponibles
2. **Métricas clave** — Clics, impresiones, CTR, posición promedio (período actual vs anterior)
3. **Top páginas** — Top 10 páginas por clics orgánicos, variación respecto al período anterior
4. **Top keywords** — Top 20 queries, posición actual, clics, impresiones
5. **Páginas ganadoras** — ¿Cuáles subieron en clics o posición?
6. **Páginas perdedoras** — ¿Cuáles cayeron? Investigar por qué
7. **Nuevas publicaciones** — Rendimiento del contenido nuevo publicado en el período
8. **Diagnóstico** — Interpretar los datos: ¿qué causó los cambios?
9. **Próximos pasos** — 3-5 acciones concretas para el siguiente mes

## Output esperado

Reporte estructurado con:

### Resumen ejecutivo
- 3-5 líneas con los resultados más importantes del período

### Métricas generales
| Métrica | Período actual | Período anterior | Variación |
|---|---|---|---|
| Clics | | | |
| Impresiones | | | |
| CTR | | | |
| Posición promedio | | | |

### Top 10 páginas por clics
(tabla con URL, clics, impresiones, CTR, posición)

### Top keywords
(tabla con query, clics, impresiones, posición promedio)

### Análisis y diagnóstico
- Qué funcionó y por qué
- Qué cayó y posibles causas

### Próximos pasos
1. Acción concreta 1
2. Acción concreta 2
3. Acción concreta 3

Guardar en: `/outputs/YYYYMMDD_reporte_seo_[mes]_[cliente].md`

## Reglas y restricciones

- NUNCA presentar datos sin contexto — siempre comparar con período anterior
- Explicar las métricas en lenguaje simple para clientes no técnicos
- Si hay una caída, siempre proponer hipótesis (no alarmar sin diagnóstico)
- Incluir siempre próximos pasos concretos — el reporte no es solo descripción
- Distinguir claramente entre datos reales (del export) y estimaciones o inferencias

## Interpretación de métricas clave

| Situación | Posible causa | Acción sugerida |
|---|---|---|
| Impresiones suben, clics bajan | CTR cayó — meta títulos poco atractivos | Optimizar meta títulos de las páginas afectadas |
| Posición promedio sube, clics bajan | Subimos en keywords de bajo tráfico | Revisar mix de keywords objetivo |
| Página perdió posiciones de golpe | Update de Google o penalización | Revisar calidad del contenido, links y spam score |
| Página nueva sin impresiones a los 30 días | No indexada o sin autoridad | Revisar indexación en GSC, agregar links internos |
| CTR muy bajo en posición 1-3 | Meta título o descripción poco relevante | Reescribir meta tags con mejor propuesta de valor |

## Referencias

| Archivo | Qué contiene |
|---|---|
| `context/empresa.md` | Acceso a GSC y GA4, herramientas disponibles |
| `context/reglas.md` | Formato de entregables y naming de archivos |
| `inputs/` | Exports de GSC/GA4 que el usuario sube para analizar |

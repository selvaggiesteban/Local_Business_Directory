---
name: seo-wordpress-publisher
description: Publicación técnica de contenido SEO en WordPress con Yoast SEO o RankMath. Actívalo cuando el usuario pida publicar, subir o configurar una página o artículo en WordPress, ajustar el plugin SEO, configurar permalinks, categorías, etiquetas, schema markup, o cualquier tarea de implementación técnica en el CMS. Triggers: publicar en WordPress, subir artículo, WordPress, Yoast, RankMath, permalink, categorías, etiquetas, slug, schema, publicar post.
---

# SEO WordPress Publisher

Skill para la implementación técnica de contenido SEO en WordPress. Cubre desde la carga del contenido hasta la configuración completa del plugin SEO y los metadatos.

## Objetivo

Asegurar que cada página o artículo publicado en WordPress esté correctamente configurado a nivel técnico para maximizar su potencial de posicionamiento.

## Cuándo usarlo

Usar cuando el usuario pida:
- Publicar o actualizar un artículo/página en WordPress
- Configurar Yoast SEO o RankMath para una entrada
- Definir slug, categorías, etiquetas o imagen destacada
- Agregar schema markup (FAQ, HowTo, Article, etc.)
- Revisar configuración técnica SEO de una página existente
- Configurar Open Graph / Twitter Cards para una entrada

## Inputs requeridos

- Contenido listo para publicar (del skill `seo-content-creator` o provisto por el usuario)
- Meta título y meta descripción
- Keyword principal (focus keyword en Yoast/RankMath)
- Slug / permalink definitivo
- Categoría y etiquetas
- Imagen destacada (nombre del archivo y alt text)
- ¿Es nuevo post o actualización de uno existente?
- Plugin SEO instalado: Yoast / RankMath / otro

## Proceso paso a paso

1. **Crear/abrir la entrada** — Nuevo post o editar el existente en el editor de WordPress
2. **Pegar el contenido** — En el editor Gutenberg, preservar la estructura H1/H2/H3
3. **Configurar el slug** — URL amigable, sin stop words innecesarias, con la keyword
4. **Asignar categoría y etiquetas** — Usar taxonomía existente; no crear categorías nuevas sin criterio
5. **Subir imagen destacada** — Optimizar tamaño antes de subir, agregar alt text con keyword
6. **Configurar Yoast / RankMath:**
   - Focus keyword
   - SEO title (meta título)
   - Meta description
   - Verificar semáforo verde (o al menos amarillo)
7. **Revisar Open Graph** — Título, descripción e imagen para compartir en redes
8. **Agregar schema si aplica** — FAQ schema, HowTo, Article (según tipo de contenido)
9. **Links internos** — Agregar 2-3 links a otras páginas relevantes del sitio
10. **Vista previa y publicación** — Revisar en móvil antes de publicar

## Output esperado

Checklist de publicación completado:

- [ ] Slug configurado correctamente
- [ ] Categoría y etiquetas asignadas
- [ ] Imagen destacada con alt text
- [ ] Focus keyword configurada en Yoast/RankMath
- [ ] Meta título (máx. 60 caracteres)
- [ ] Meta descripción (máx. 155 caracteres)
- [ ] Schema markup agregado (si aplica)
- [ ] Links internos incluidos
- [ ] Open Graph configurado
- [ ] Publicado y visible en el sitio

## Reglas y restricciones

- NUNCA publicar sin aprobación previa del cliente
- NUNCA crear un slug que ya existe en el sitio — verificar antes
- NUNCA usar el título del artículo como slug directamente — debe ser la keyword en formato URL
- Siempre comprimir imágenes antes de subir (máx. 150kb para imágenes del cuerpo)
- No crear categorías nuevas sin consenso — la proliferación de categorías daña la arquitectura SEO
- Verificar que el semáforo de Yoast/RankMath no esté en rojo antes de publicar

## Configuración Yoast SEO — referencia rápida

```
SEO Title:        [Keyword principal] - [Nombre del sitio]  (máx 60 car.)
Meta Description: [Descripción con keyword + CTA]           (máx 155 car.)
Focus Keyword:    keyword-principal
Slug:             keyword-principal-en-url
```

## Configuración RankMath — referencia rápida

```
Focus Keyword:    keyword-principal
SEO Title:        %title% - %sitename%   (usar variables de RankMath)
Description:      Descripción con keyword + llamada a la acción
```

## Referencias

| Archivo | Qué contiene |
|---|---|
| `context/empresa.md` | CMS, plugin SEO, acceso a WordPress |
| `context/reglas.md` | Restricción de publicar sin aprobación |
| `outputs/` | Contenido listo para publicar generado en sesiones anteriores |

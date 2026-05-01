---
name: wp-page-designer
description: Edición y mejora de diseño de páginas WordPress vía REST API. Actívalo cuando el usuario pida mejorar el diseño visual de una página, cambiar la URL/slug de una página, aplicar CSS personalizado, modernizar el layout de una sección del sitio, o cualquier cambio de diseño en copywriters.cl. Triggers: diseño, CSS, mejorar diseño, modernizar, layout, slug, URL, blog, rediseño, estilo, visual.
---

# WP Page Designer

Skill para aplicar cambios de diseño visual en WordPress/Elementor de forma programática. Cubre CSS personalizado, cambios de URL, redirects y mejoras de layout.

## Cuándo usarlo

Usar cuando el usuario pida:
- Mejorar o modernizar el diseño de una página o sección
- Cambiar el slug/URL de una página o el blog
- Aplicar CSS personalizado al sitio
- Instalar y configurar un redirect 301

---

## Mapa de capacidades REST API (copywriters.cl)

Estas son las capacidades reales verificadas en producción. Consultar este mapa antes de planificar cualquier cambio.

### ✅ Funciona vía REST API (App Password)

| Acción | Endpoint | Notas |
|---|---|---|
| Cambiar slug de página | `POST /wp/v2/pages/{id}` con `{"slug": "nuevo-slug"}` | Inmediato |
| Cambiar slug de post | `POST /wp/v2/posts/{id}` con `{"slug": "nuevo-slug"}` | Inmediato |
| Instalar plugin desde WordPress.org | `POST /wp/v2/plugins` con `{"slug": "nombre-plugin", "status": "active"}` | Requiere permiso de instalación |
| Crear redirect 301 | `POST /redirection/v1/redirect` | Requiere plugin Redirection instalado |
| Leer colores globales Elementor | `GET /elementor/v1/globals` | Devuelve paleta completa |
| Leer tipografía global Elementor | `GET /elementor/v1/globals/typography` | Devuelve fuentes configuradas |
| Leer ajustes del sitio | `GET /wp/v2/settings` | título, descripción, posts_per_page, etc. |
| Publicar/actualizar posts y páginas | `POST /wp/v2/posts` / `/wp/v2/pages` | Incluyendo meta Yoast |

### ✅ CSS global vía Elementor Kit meta (método confirmado)

```python
import requests, json

css = "/* tu CSS aquí */"

requests.post(
    'https://copywriters.cl/wp-json/wp/v2/elementor_library/5741',
    auth=auth,
    json={'meta': {'_elementor_page_settings': {'custom_css': css}}}
)

# Limpiar caché para que se aplique
requests.delete('https://copywriters.cl/wp-json/elementor/v1/cache', auth=auth)
```
> El CSS queda compilado en `wp-content/uploads/elementor/css/post-5741.css` y se sirve en todas las páginas del sitio. Verificado en producción el 15/04/2026.

### ❌ No funciona vía REST API (requiere nonce de sesión o FTP)

| Acción | Por qué no funciona |
|---|---|
| `POST /elementor/v1/post` | Requiere nonce de browser, no acepta App Password |
| `/wp/v2/custom_css` | No registrado en este sitio |
| Editar theme files / functions.php | Sin acceso FTP/SSH |
| `/wp/v2/global-styles/themes/hello-elementor` | No devuelve ID editable |

---

## Flujo para aplicar CSS personalizado

### Opción A — Plugin CSS via REST (recomendada para cambios frecuentes)

1. Verificar si `simple-custom-css` u otro plugin CSS con API está instalado:
   ```bash
   GET /wp/v2/plugins → buscar plugin con endpoint REST para CSS
   ```

2. Si no está, instalar `wp-add-custom-css` o `custom-css-js` via REST:
   ```python
   requests.post('/wp/v2/plugins', json={"slug": "custom-css-js", "status": "active"})
   ```

3. Usar el endpoint del plugin para inyectar CSS y verificar con `GET` de la página objetivo.

### Opción B — Manual (30 segundos, siempre disponible)

1. Copiar el CSS generado desde `/outputs/YYYYMMDD_*_css_*.css`
2. WP Admin → **Elementor → Configuración del sitio → CSS personalizado**
3. Pegar y guardar

> **Nota:** La Opción B es la más rápida para cambios puntuales. Usar Opción A solo si los cambios CSS serán frecuentes y automatizados.

---

## Flujo para cambiar URL de una página

```python
# 1. Encontrar el ID de la página
GET /wp/v2/pages?search=nombre-pagina&_fields=id,slug,link

# 2. Actualizar el slug
POST /wp/v2/pages/{id}
body: {"slug": "nuevo-slug"}

# 3. Verificar que la nueva URL responde 200
curl -o /dev/null -w "%{http_code}" https://copywriters.cl/nuevo-slug/

# 4. Crear redirect 301 de la URL antigua
POST /redirection/v1/redirect
body: {
  "url": "/url-antigua/",
  "action_type": "url",
  "action_code": 301,
  "action_data": {"url": "/nuevo-slug/"},
  "match_type": "url",
  "status": "enabled",
  "group_id": 1
}
```

> ⚠️ Si el plugin Redirection no está instalado, instalarlo primero:
> ```python
> POST /wp/v2/plugins → {"slug": "redirection", "status": "active"}
> POST /redirection/v1/plugin → {"action": "setup"}  # inicializar tablas DB
> ```

---

## Flujo para auditar y escribir CSS de una página

1. **Obtener HTML de la página objetivo:**
   ```bash
   curl -s https://copywriters.cl/pagina/ -o /tmp/pagina.html
   ```

2. **Extraer clases CSS relevantes:**
   ```python
   import re
   html = open('/tmp/pagina.html').read()
   classes = re.findall(r'class="([^"]+)"', html)
   # Filtrar por sección relevante (ej: "elementor-post", "entry-", etc.)
   ```

3. **Leer colores globales de Elementor:**
   ```python
   GET /elementor/v1/globals
   # Devuelve: primary, secondary, text, accent + colores guardados
   ```

4. **Escribir CSS targetizado** — ver sección de patrones más abajo.

5. **Guardar en outputs:**
   ```
   /outputs/YYYYMMDD_css_[seccion]_copywriters.css
   ```

6. **Aplicar** — via Opción A (plugin) o Opción B (manual Elementor).

---

## Patrones CSS para Elementor Posts Widget (skin-cards)

El blog de copywriters.cl usa el widget Posts de Elementor con skin `cards`. Clases principales:

```
.elementor-posts--skin-cards           → contenedor del grid
.elementor-posts-container             → grid de cards
.elementor-post__card                  → card individual
.elementor-post__thumbnail             → imagen destacada
.elementor-post__text                  → área de título + excerpt
.elementor-post__title                 → título del post
.elementor-post__excerpt               → resumen
.elementor-post__read-more             → botón "Leer más"
.elementor-post__meta-data             → fecha y comentarios
.elementor-post-date                   → fecha
```

**Card moderna — estructura CSS base:**
```css
.elementor-posts--skin-cards .elementor-post__card {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.07);
  border: 1px solid rgba(0,0,0,0.04);
  overflow: hidden;
  transition: box-shadow 0.3s ease, transform 0.3s ease;
}
.elementor-posts--skin-cards .elementor-post__card:hover {
  box-shadow: 0 10px 36px rgba(0,0,0,0.13);
  transform: translateY(-5px);
}
.elementor-posts--skin-cards .elementor-post__thumbnail {
  aspect-ratio: 16/9;
  overflow: hidden;
}
.elementor-posts--skin-cards .elementor-post__thumbnail img {
  width: 100%; height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}
.elementor-posts--skin-cards .elementor-post__card:hover .elementor-post__thumbnail img {
  transform: scale(1.06);
}
```

El CSS completo más reciente está en:
`/outputs/20260415_blog_css_moderno_copywriters.css`

---

## Colores del sitio (Elementor globals — verificados)

| Variable | Hex | Uso |
|---|---|---|
| Primary | `#6EC1E4` | Botones, links, CTAs |
| Secondary | `#54595F` | Texto secundario |
| Text | `#7A7A7A` | Cuerpo del texto |
| Accent | `#61CE70` | Acentos, badges |

Fuentes activas: **Bebas Neue** (títulos hero), **Montserrat** (headings), **Inter** (body text).

---

## IDs de páginas clave (copywriters.cl)

| Página | ID WordPress | Slug actual |
|---|---|---|
| Blog / Artículos | 3871 | `articulos` |
| Home | 4922 | — (página de inicio) |
| Elementor Kit (estilos globales) | 5741 | — |

---

## Reglas y restricciones

- NUNCA modificar `.htaccess` directamente — usar el plugin Redirection vía API
- NUNCA cambiar un slug sin crear el redirect 301 correspondiente
- NUNCA sobreescribir estilos base de Elementor que afecten todo el sitio — usar selectores específicos
- Siempre verificar con `curl` que la URL nueva responde 200 y la antigua redirige 301
- Testear en mobile (375px) después de aplicar CSS
- Preservar colores de marca: usar `#6EC1E4` como color de acento en botones

## Referencias

| Archivo | Qué contiene |
|---|---|
| `context/empresa.md` | Accesos WP, dominio, plugin SEO, fuentes |
| `context/reglas.md` | Restricciones de modificación del sitio |
| `inputs/.env` | Credenciales REST API |
| `outputs/20260415_blog_css_moderno_copywriters.css` | CSS moderno para el blog (listo para usar) |

---
name: web-developer-ux
description: Desarrollo web front-end, diseño UX/UI y mejoras visuales en WordPress. Actívalo cuando el usuario pida mejorar el diseño, tipografía, colores, layout, experiencia de usuario, CSS personalizado, velocidad de carga, responsive design, o cualquier cambio visual en el sitio. Triggers: diseño, fuente, font, tipografía, colores, estética, layout, UX, UI, CSS, visual, blog, header, footer, responsive, mobile.
---

# Web Developer & UX

Skill para mejoras de diseño, experiencia de usuario y desarrollo front-end en WordPress. Combina criterio de UX con implementación técnica vía CSS personalizado, WordPress REST API y conocimiento de los principales page builders (Elementor, Divi, Gutenberg).

## Objetivo

Mejorar la experiencia visual y de usuario del sitio sin comprometer la performance SEO ni la velocidad de carga. Cada cambio visual debe ser intencional, medible y consistente con la identidad de marca.

## Cuándo usarlo

Usar cuando el usuario pida:
- Mejorar tipografía, fuentes o jerarquía visual
- Cambiar colores, espaciados o layout del blog/páginas
- Hacer el diseño más moderno, limpio o profesional
- Agregar CSS personalizado para ajustes visuales
- Mejorar la experiencia en mobile (responsive)
- Optimizar la velocidad de carga (Core Web Vitals)
- Revisar jerarquía visual y legibilidad
- Crear o ajustar templates de Elementor/Gutenberg

## Inputs requeridos

- URL de la página o sección a mejorar
- Descripción del problema o resultado esperado ("más moderno", "mejor legibilidad", etc.)
- Restricciones: colores de marca, fuentes ya definidas, elementos intocables
- Acceso: panel WordPress, credenciales API o FTP si aplica

## Principios UX aplicados

### Tipografía
- Máximo 2-3 fuentes por sitio (una para títulos, una para cuerpo, opcional una de acento)
- Tamaño base mínimo: 16px en body
- Line-height cuerpo: 1.6–1.8 para máxima legibilidad
- Contraste título/cuerpo: diferencia mínima de 4pt entre H1 y párrafo
- Google Fonts preferidas para sitios profesionales B2B: Inter, Plus Jakarta Sans, DM Sans, Sora, Outfit

### Colores
- Fondo: blanco o gris muy claro (#f8f9fa) — nunca fondo puro negro en texto largo
- Texto: #1a1a1a o #2d2d2d (más suave que negro puro)
- Acento: color de marca, usado con moderación
- Ratio de contraste WCAG AA mínimo: 4.5:1 para texto normal

### Layout
- Ancho máximo de contenido: 720-800px para artículos (mejor legibilidad)
- Whitespace generoso: respirar es UX
- Cards de blog: imagen 16:9, sombra suave, hover con elevación
- CTA visible en el fold

### Performance
- Cargar fuentes con `display=swap` para evitar FOIT
- Preferir fuentes del sistema si la diferencia visual es mínima
- Evitar cargar más de 2-3 variantes de peso por fuente
- Usar `preconnect` para Google Fonts

## Proceso para mejoras CSS en WordPress

1. **Auditar diseño actual** — Inspeccionar con DevTools, identificar fuentes/colores activos
2. **Definir cambios** — Lista concreta de qué cambia y por qué
3. **Escribir CSS** — Clases específicas, evitar `!important` salvo necesidad
4. **Aplicar via WordPress** — Preferir en este orden:
   a. Customizer → CSS adicional (para cambios pequeños)
   b. Plugin "Simple Custom CSS" (para cambios medianos)
   c. Archivo `style.css` del child theme (para cambios estructurales)
   d. REST API `POST /wp/v2/settings` o endpoint del tema si disponible
5. **Verificar en mobile** — Chrome DevTools, breakpoints 375px / 768px / 1024px
6. **Medir impacto** — PageSpeed antes/después si el cambio afecta carga

## Fuentes recomendadas para copywriters.cl

Perfil: Agencia de marketing digital B2B, tono profesional pero cercano, audiencia empresarial chilena.

| Rol | Fuente | Por qué |
|---|---|---|
| Títulos | **Plus Jakarta Sans** | Moderna, geométrica, autoridad sin rigidez |
| Cuerpo | **Inter** | Máxima legibilidad en pantalla, estándar de la industria |
| Alternativa | **DM Sans** | Más redonda, más cálida, ideal si el tono es más cercano |

```css
/* Google Fonts import */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&family=Inter:wght@400;500&display=swap');

body {
  font-family: 'Inter', system-ui, sans-serif;
  font-size: 16px;
  line-height: 1.7;
  color: #2d2d2d;
}

h1, h2, h3, h4 {
  font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  font-weight: 700;
  line-height: 1.25;
  color: #1a1a1a;
}
```

## Output esperado

- CSS listo para aplicar (comentado y organizado)
- Lista de cambios realizados con justificación UX
- Capturas antes/después si es posible
- Nota de impacto en performance (si aplica)

## Reglas y restricciones

- NUNCA editar el tema principal (parent theme) — solo child theme o CSS adicional
- NUNCA cargar más de 3 Google Fonts distintas
- NUNCA usar `font-size` menor a 14px en cualquier elemento visible
- Siempre verificar contraste con herramienta (WebAIM Contrast Checker)
- Preservar clases CSS de Elementor/Yoast — no sobreescribir su estructura base
- Testear en mobile antes de considerar el cambio completo

## Referencias

| Archivo | Qué contiene |
|---|---|
| `context/empresa.md` | Paleta de colores, fuentes actuales, acceso WordPress |
| `context/reglas.md` | Restricciones de diseño y aprobación |
| `inputs/.env` | Credenciales REST API para aplicar cambios programáticamente |

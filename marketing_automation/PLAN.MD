## 📊 Fase 4: Inteligencia de Datos y Trazabilidad (Excelencia)
*Garantizar la concatenación y el almacenamiento sin deformaciones.*
- [ ] **Evolución del Esquema:** Adición de columnas de estado: `smtp_procesado`, `form_procesado`, `email_last_response`, `last_validation_date`.
- [ ] **Persistencia Dual:** Actualización de la DB de 170 MB por cada evento de éxito en formularios o emails.
- [ ] **Reporte Maestro V3:** Inclusión de métricas y resumen detallado de las 8 bandejas (Remitente, Asunto, Fragmento, Fecha).
- [ ] **Detección de Bloqueos:** Implementación de pausas automáticas ante alertas de seguridad de Google.

- [ ] **Protocolo de Conflicto:** Implementación de banderas de "Multi-valor" para registros con múltiples teléfonos o emails encontrados; el sistema guardará ambos y solicitará revisión manual.
- [ ] **Persistencia de Scrapers:** Refactorización de Kompass, PaginasAmarillas y Ecommerce para inyectar datos directamente en la tabla `main`.
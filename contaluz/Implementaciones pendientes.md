# Implementaciones pendientes

Excelente momento para hacer reformas: la base ya está bien, pero aún le faltan "capas de producto" para sentirse 100% especializada en contadores.

## 1) Implementaciones extra que deberías hacer (fuera del markdown)

1. **Unificar marca y datos en todo el sitio**
   - **Por qué:** hoy hay mezcla de nombres (Contaluz / García & Asociados / CPA), eso baja confianza.
   - **Qué hacer:** definir una sola identidad (nombre, teléfono, ciudad, email, razón social) y reflejarla en `layout.astro`, `index.astro`, `about.astro`, `contact.astro`, `services.astro`.
   - **Impacto comercial:** se siente firma seria y consistente, no "plantilla adaptada".

2. **Crear página "Sectores que atendemos"**
   - **Por qué:** te posiciona por especialidad (salud, restaurantes, construcción, inmobiliario), no por "contador genérico"., también e
   - **Qué incluir:** 4-6 tarjetas por sector con "dolores típicos", "riesgo tributario frecuente" y "servicios recomendados".
   - **Impacto comercial:** sube conversión porque cada cliente se identifica con su industria.

3. **Crear página "Recursos" (hub de valor)**
   - **Por qué:** hoy los recursos quedarían dispersos entre páginas.
   - **Qué incluir:** checklist descargables, glosario tributario, calendario, plantillas.
   - **Impacto comercial:** te ayuda a vender consultoría como autoridad, no solo como servicio operativo.

4. **Añadir sección "Casos reales" en Home**
   - **Por qué:** testimonios ayudan, pero casos con antes/después venden más.
   - **Qué incluir:** 3 mini casos: problema, intervención, resultado (ej. "reducción de sanciones", "orden contable en 60 días").
   - **Impacto comercial:** muestra resultados concretos, no solo promesas.

5. **Agregar "FAQ comercial" en `contact` y `services`**
   - **Por qué:** reduce fricción antes de escribir por WhatsApp.
   - **Qué incluir:** precios desde, tiempos de respuesta, qué documentos deben enviar, cómo inicia el servicio.
   - **Impacto comercial:** filtra mejor leads y te ahorra preguntas repetitivas.

6. **Mejorar arquitectura de servicios**
   - **Por qué:** hoy los detalles de servicio se parecen mucho entre sí.
   - **Qué hacer:** en cada `/services/[slug]` personalizar: entregables, proceso, tiempos, perfil ideal de cliente y CTA específico.
   - **Impacto comercial:** cada landing se vuelve "página de venta" real y mejora SEO.

7. **Crear página "Precios orientativos" (rangos)**
   - **Por qué:** evita el "¿y cuánto cuesta?" en frío.
   - **Qué incluir:** planes por tipo de cliente (persona natural, pyme micro, pyme en crecimiento), con alcance y "desde".
   - **Impacto comercial:** atrae prospectos más calificados y reduce regateo.

8. **Incluir bloque "Acreditaciones y cumplimiento" en Home + About**
   - **Por qué:** en contabilidad, la confianza técnica decide compra.
   - **Qué incluir:** T.P., membresías, normativa aplicada, política de ética profesional.
   - **Impacto comercial:** justifica ticket premium frente a competidores baratos.

## 2) Indicadores económicos: dónde ubicarlos

1. **Ubicación principal: Home, justo debajo de la franja de credenciales**
   - Entre el bloque "trayectoria/sectores/ciudad" y la sección de "servicios".
   - **Por qué aquí:** aparece "above the fold extendido", se ve rápido y refuerza valor utilitario desde el inicio.

2. **Ubicación secundaria: widget compacto global en el footer**
   - Mini bloque con 3-4 datos (UVT, salario mínimo, tasa usura, fecha de actualización).
   - **Por qué:** disponible en todas las páginas sin estorbar.

3. **Ubicación terciaria recomendada: página `Recursos` con versión completa**
   - Tabla amplia, explicación de cada indicador y vigencia.
   - **Por qué:** convierte ese contenido en landing indexable para SEO.

4. **No ponerlos en `contact` como foco principal**
   - En contacto el objetivo es conversión (agendar / WhatsApp), no distracción.
   - Si quieres, solo un mini recordatorio al final.

5. **Formato visual recomendado**
   - 4 cards horizontales en desktop y carrusel/stack en móvil.
   - Cada card: nombre del indicador, valor, vigencia, fuente oficial.
   - Añade "Actualizado al: DD/MM/AAAA" para credibilidad.

---

Si quieres, el siguiente paso te lo puedo dar como **roadmap por fases (Semana 1, 2 y 3)** para que sepas exactamente qué implementar primero sin romper el flujo actual del proyecto.

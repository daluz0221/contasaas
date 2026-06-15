# Documento de Arquitectura de Software — Plataforma de Sitios Web para Contadores

> **Proyecto:** ContaSaaS (plataforma multi-tenant) · **Primer tenant y fuente de verdad visual:** Contaluz
> **Versión:** 2.0 (consolidada) · **Estado:** todas las decisiones tomadas y justificadas. Sin alternativas abiertas.
> **Operación:** plataforma administrada por **una sola persona** (la agencia). Las decisiones están dimensionadas a ese contexto: se prioriza simplicidad operativa sobre completitud.
> **Stack obligatorio:** Django · Django Templates · PostgreSQL · Tailwind CSS · AWS
> **Naturaleza del producto:** CMS multi-tenant vertical (nicho contadores), administrado por agencia. No es un page-builder ni un SaaS de autoservicio.

---

## Tabla de contenidos

1. [Resumen Ejecutivo](#resumen-ejecutivo)
2. [Arquitectura General](#arquitectura-general)
3. [Estrategia de Migración desde Astro](#estrategia-de-migración-desde-astro)
4. [Multi-Tenancy](#multi-tenancy)
5. [Arquitectura de Templates](#arquitectura-de-templates)
6. [Modelo de Datos](#modelo-de-datos)
7. [Feature Flags](#feature-flags)
8. [SEO](#seo)
9. [Dominios](#dominios)
10. [Panel Cliente](#panel-cliente)
11. [Superadmin](#superadmin)
12. [Operaciones de Plataforma](#operaciones-de-plataforma) — Clonación · Staging · Backups · Auditoría · Analytics · Go-Live
13. [Seguridad](#seguridad)
14. [AWS](#aws)
15. [MVP](#mvp)
16. [Roadmap por fases](#roadmap-por-fases)
17. [Riesgos](#riesgos)
18. [Decisiones Arquitectónicas](#decisiones-arquitectónicas)
19. [Evolución Futura](#evolución-futura)

---

## Resumen Ejecutivo

### Objetivo del producto

Crear y administrar **múltiples sitios web de contadores** desde una única aplicación y base de código. Flujo de **agencia**: la agencia consigue al cliente, crea el sitio a partir de una plantilla base, configura el dominio propio del cliente, entrega acceso, y el cliente edita **únicamente su contenido** (no la estructura ni el diseño). La plataforma aloja también el **sitio corporativo** de la agencia, tratado como artefacto independiente.

### Tesis arquitectónica

CMS multi-tenant vertical **administrado por agencia**, no constructor de páginas. Esto define todo:

- **Sin editor visual.** El cliente edita **campos tipados** sobre una plantilla **fija**.
- **Un editor por sitio** (el cliente) + la agencia (superadmin). Sin sistemas de roles complejos.
- **Páginas fijas en código**; solo su contenido es dato.
- **La plantilla Astro `contaluz` es la fuente de verdad visual**; se destila en tokens, parciales Django y esquema de contenido. Tras migrar, **Django es la única fuente de verdad** y Astro se congela.
- **Principio rector: resistir la sobreingeniería.** Workload de agencia (10–100 sitios, tráfico bajo, contenido casi estático). Cada feature de plataforma es deuda hasta que el dolor real la justifique.

### Decisiones troncales

| Eje | Decisión final |
|---|---|
| Multi-tenancy | BD compartida + columna `tenant_id` (aislamiento row-level) |
| Aislamiento | Scoping **explícito** en vistas + tests de aislamiento en CI |
| Resolución de tenant | Middleware por `Host` (lookup indexado, sin cache) |
| Migración Astro | **Multi-tenant desde el inicio**, validado con un único tenant (Contaluz) |
| Identidad | `User` custom (`AbstractUser`, login email), `tenant` FK nullable; 1 editor/sitio |
| Páginas/contenido | Páginas fijas en código; `SiteContent`/`SeoSettings`/`ThemeSettings`/`PageSeo` |
| Funcionalidades | **Feature flags por tenant** (BooleanFields) + visibilidad por contenido |
| Templates | `base.html` → `tenant_base.html` → páginas; componentes en parciales |
| Theming | 1 plantilla, **temas preestablecidos** (sin color picker libre) |
| Dominios/SSL | Caddy On-Demand TLS + wildcard para subdominios provisionales |
| Alta de cliente | `clone_tenant` desde un tenant plantilla (allowlist estricta) |
| Panel cliente | Dashboard custom **mínimo** |
| Superadmin | Django admin + acciones custom |
| Hosting | 1 instancia de app + **BD gestionada** + S3 (media) + WhiteNoise (estáticos) |
| Entornos | Producción + **Staging** apagable |
| Backups | BD gestionada (PITR) + versionado S3 + export lógico por tenant |
| Trazabilidad | Auditoría mínima (Fase 3) + tag `tenant` en logs/Sentry |

---

## Arquitectura General

### Estilo arquitectónico

Aplicación **monolítica modular** en Django, server-rendered con Django Templates. Sin SPA, sin separación frontend/backend, sin microservicios. Maximiza simplicidad, productividad, mantenibilidad por un equipo de una persona y SEO.

### Componentes lógicos

```
                 Internet (dominios de clientes + plataforma)
                                  │
                                  ▼
                    ┌──────────────────────────┐
                    │  Caddy (reverse proxy)    │  TLS on-demand por dominio
                    └─────────────┬─────────────┘
                                  ▼
                    ┌──────────────────────────┐
                    │  Gunicorn + Django        │
                    │  Middleware tenant: Host → request.tenant
                    │  apps: tenants · content · dashboard
                    └─────────────┬─────────────┘
                                  ▼
                    ┌──────────────────────────┐
                    │  PostgreSQL (gestionada)  │  Una BD, esquema compartido, tenant_id
                    └──────────────────────────┘
        media de usuario ──► S3 (prefijo tenant_<id>/) ──► CloudFront (opcional)
        estáticos ─────────► WhiteNoise (servidos por la app)
        correo ────────────► SES (desde dominio de plataforma)
```

### Aplicaciones Django

- **`tenants`** — `Tenant`, `Domain`, `User`, `ThemeSettings`, `SiteContent`, `SeoSettings`, `PageSeo`, middleware de resolución, context processor.
- **`content`** — `Service`, `FAQ`, `Testimonial`, `Lead`, `Post`, `EconomicIndicator` (global), `AuditLog`, helpers de SEO/JSON-LD.
- **`dashboard`** — panel del cliente.

### El sitio corporativo es independiente

El corporativo **vende desarrollo web**, no es un sitio de contador: **no es un tenant**. Se despliega como **sitio estático independiente** para desacoplar el canal de ventas del uptime del producto.

### Estructura de carpetas

```
contasaas/
├── manage.py
├── requirements.txt
├── config/settings/            # base.py, dev.py, staging.py, prod.py
├── apps/
│   ├── tenants/
│   ├── content/
│   └── dashboard/
├── templates/                  # ver sección "Arquitectura de Templates"
├── static/{css,js}/
├── media/                      # solo local; en producción → S3
├── deploy/{Caddyfile,docker-compose.yml}
└── docs/architecture.md
```

---

## Estrategia de Migración desde Astro

Decisión obligatoria sobre **cómo** ejecutar la migración de la plantilla Astro a Django.

### Opción A — Single-tenant primero, multi-tenant después

Migrar Astro a un Django single-tenant y, más adelante, retrofitear multi-tenancy.

- **Complejidad:** baja al inicio, alta al convertir.
- **Riesgo:** alto. Multi-tenancy toca el **fundamento del modelo de datos** (añadir `tenant_id` a todos los modelos, middleware, scoping, theming). Es justo lo clasificado como **irreversible**.
- **Retrabajo:** alto. Se rehace la parte más difícil dos veces; migraciones de datos para introducir `tenant_id` retroactivamente.
- **Tiempo:** parece más rápido al principio; más lento en total.

### Opción B — Multi-tenant desde el inicio (validado con un único tenant) ✅ ELEGIDA

Construir las fundaciones multi-tenant desde la Fase 0/1, pero **migrar el contenido de un solo tenant real (Contaluz)** como primer y único tenant durante la migración.

- **Complejidad:** las abstracciones (`TenantOwnedModel`, middleware, scoping) son **baratas de añadir al inicio** y caras de añadir después.
- **Riesgo:** bajo-medio, acotado por validar con un solo tenant antes de onboardar más.
- **Retrabajo:** mínimo; no se rehace el fundamento.
- **Tiempo:** marginalmente mayor al inicio, mucho menor en total.

**Justificación:** la multi-tenancy es una decisión de fundación (irreversible). Retrofitearla (Opción A) duplica el trabajo más arriesgado del proyecto y obliga a una migración de datos delicada. La Opción B paga un coste marginal pequeño al inicio y elimina el retrabajo. Coherente con el ADR "decidir la multi-tenancy antes de escribir código". **Decisión cerrada: Opción B.**

---

## Multi-Tenancy

### Decisión: BD compartida, esquema compartido, `tenant_id` (row-level)

Cada modelo de contenido pertenece a un `Tenant` por FK; el aislamiento es **lógico**.

**Justificación frente a las alternativas descartadas:**

- **Esquema por tenant (descartado):** migraciones por esquema (frágil a escala), datos compartidos complicados, reporting cross-tenant incómodo.
- **BD por tenant (descartado):** coste y operación inviables para una sola persona.
- **`tenant_id` (elegido):** **una migración, un backup, un deploy**. Superadmin consulta todo trivialmente. Coste mínimo. Escala de sobra para sitios simples de tráfico bajo. Si un cliente exigiera aislamiento físico, ese tenant puede moverse a su BD con un router sin reescribir el resto.

### Aislamiento: scoping explícito (no managers mágicos)

Se **rechaza** el manager auto-filtrado por `contextvar`/thread-local (se rompe en Celery, commands, migraciones, async y oculta intención). En su lugar:

- `TenantOwnedModel` abstracto con `tenant = ForeignKey(Tenant)` y PK `BigAutoField`.
- Default manager intacto; `TenantQuerySet.for_tenant(tenant)` + `TenantContentMixin` que **siempre** filtra por `request.tenant`.
- Detalle: `get_object_or_404(Model, slug=..., tenant=request.tenant)`.
- **Test de aislamiento obligatorio en CI:** dos tenants; afirmar que ninguna vista/sitemap/feed de A expone datos de B.

No se usan UUID como PK (fragmentan índices). Las URLs usan **slugs**, únicos **por tenant** (`unique_together = (tenant, slug)`).

### Resolución de tenant por dominio

Middleware temprano que clasifica `request.get_host()` (normalizado) en casos explícitos: `admin.<plataforma>` → superadmin (`tenant=None`); `*.<plataforma>` → tenant por subdominio (wildcard cert); dominio de cliente → tenant vía `Domain` (lookup unique-indexed, **sin cache**); host desconocido → 404. El corporativo no pasa por este middleware (deploy aparte).

---

## Arquitectura de Templates

Objetivo: **evitar el caos cuando existan muchos clientes** mediante una jerarquía clara con responsabilidades únicas. Es un **entregable obligatorio de la Fase 1**.

### Jerarquía y herencia

```
templates/
├── base.html                 # esqueleto HTML, <head> SEO, blocks globales. Sin chrome de marca.
├── tenant_base.html          # extends base.html: header/nav/footer del tenant + inyección de tema. Toda página de cliente hereda de aquí.
├── components/               # parciales reutilizables (los "componentes" de Astro)
│   ├── navbar.html
│   ├── hero.html
│   ├── service_card.html
│   ├── faq.html              # acordeón
│   ├── testimonials.html     # carrusel
│   ├── economic_indicators.html
│   ├── cta.html
│   ├── contact_form.html
│   ├── blog_card.html
│   └── footer.html
├── pages/                    # una plantilla por página fija; extends tenant_base.html
│   ├── home.html
│   ├── about.html
│   ├── services.html
│   ├── service_detail.html
│   ├── contact.html
│   └── faq.html
├── blog/                     # list.html, detail.html (si blog_enabled)
└── legal/                    # terms/privacy/cookies/data (templadas con datos del tenant)
```

### Responsabilidades

| Nivel | Responsabilidad | Cambia por tenant |
|---|---|---|
| `base.html` | Doctype, `<head>`, meta/SEO base, carga de CSS/JS, blocks (`title`, `head_extra`, `content`) | No |
| `tenant_base.html` | Header, navbar (según feature flags), footer, inyección de variables de tema | Sí (datos/tema) |
| `components/*` | Fragmentos UI reutilizables; reciben datos por contexto, sin lógica de negocio | No (estructura) |
| `pages/*` | Composición de componentes para una página concreta | No (estructura) |

### Reutilización y mantenimiento

- **Un solo juego de plantillas** para todos los tenants; la variación es **datos + tema**, nunca estructura.
- Los componentes se incluyen con `{% include "components/hero.html" %}` y reciben datos explícitos; nada de HTML duplicado entre páginas.
- El cliente **nunca** edita plantillas. Un cambio de diseño se hace **una vez** y se propaga a todos.
- El sitio corporativo (deploy aparte) tiene su propio juego mínimo de plantillas y **no** hereda de `tenant_base.html`.

---

## Modelo de Datos

### Identidad y acceso (1 editor por sitio)

```
User (AbstractUser, login por email, sin username)
  ├── is_staff = True   → agencia (superadmin); tenant = NULL; acceso total vía admin
  └── is_staff = False  → cliente (único editor); tenant = FK(Tenant)

Tenant.owner = OneToOneField(User)
```

**Regla de acceso única:** `user.is_staff or (user.is_authenticated and user.tenant_id == request.tenant_id)`. Sin roles ni permisos granulares ni invitación de editores.

### Entidades del dominio

```
Tenant
  owner→User, is_published(bool), is_active(bool), created_at
  feature flags: blog_enabled, faq_enabled, testimonials_enabled, lead_capture_enabled (bool)
  is_template(bool)   # marca el "tenant plantilla" usado por clone_tenant

Domain        tenant→, host(unique), is_primary, is_verified, ssl_status

ThemeSettings (1:1 Tenant)   preset(enum: tema validado), logo, ajustes acotados del preset

SiteContent   (1:1 Tenant)   nombre_comercial, razon_social, nit,
              contacto(whatsapp, whatsapp_message, email, phone, working_hours, redes),
              hero_title, hero_subtitle, hero_cta_label, hero_image, about_body,
              onboarding_steps, legal_* (inyectados en plantillas legales)

SeoSettings   (1:1 Tenant)   default_title, default_description, default_og_image,
              robots_extra, ga_id, gsc_token, tag_manager_id

PageSeo       tenant→, page_key(home/about/services/contact/faq/legal-*),
              title, description, og_image, noindex   # overrides por página sobre SeoSettings

Service       tenant→, slug, title, summary, body, image, order, is_published, seo_*
FAQ           tenant→, question, answer, order
Testimonial   tenant→, author, role, quote, avatar, order, is_published
Lead          tenant→, name, email, phone, message, service_interest, consent, status, created_at
Post          tenant→, slug, title, excerpt, body, cover, category, published_at, status, seo_*

AuditLog      tenant→(null), actor→User, action, entity, entity_id, created_at   # ver Auditoría

# GLOBAL (sin tenant)
EconomicIndicator   key, label, value, validity, source, updated_at   # edición manual
```

### Decisiones de modelado

- **No existe modelo `Page` genérico.** Las páginas son fijas en código; lo editable son campos con nombre (`SiteContent`), su tema (`ThemeSettings`) y su SEO (`SeoSettings` + `PageSeo`). Evita la "sopa JSON" y preserva validación/SEO.
- **Separación en tres 1:1** (`SiteContent`, `SeoSettings`, `ThemeSettings`): cada uno mapea a un área distinta del dashboard y del admin; mantiene formularios simples. Para un operador único, tres tablas 1:1 son triviales y más limpias que un modelo monolítico.
- **Indicadores económicos globales**, edición manual (cambian ~1 vez/año; no se hace scraping de entes oficiales por ser frágil).
- **Páginas legales**: plantillas fijas que inyectan datos legales del tenant desde `SiteContent`.

### Diagrama conceptual (textual)

```
                          ┌──────────────┐
                          │   Tenant     │ (is_published, is_active, feature flags, is_template)
                          └──────┬───────┘
   1:1 ┌──────────────┬──────────┼──────────────┬───────────────┬───────────────┐
 ┌─────▼─────┐ ┌──────▼─────┐ ┌──▼─────────┐ ┌──▼────┐ ┌────────▼───┐ ┌──────────▼┐
 │ThemeSettings││SiteContent │ │SeoSettings │ │Domain │ │  Service   │ │   Post    │
 └────────────┘ └────────────┘ └─────┬──────┘ └───────┘ └─────┬──────┘ └───────────┘
                                  1:N │                    1:N │
                               ┌──────▼─────┐         ┌────────▼──┐ ┌───────────┐ ┌────────┐
                               │  PageSeo   │         │    FAQ    │ │Testimonial│ │  Lead  │
                               └────────────┘         └───────────┘ └───────────┘ └────────┘

   User 1:1 Tenant (owner)   AuditLog N:1 Tenant/User   ── GLOBAL ── EconomicIndicator
```

---

## Feature Flags

Permiten **activar/desactivar funcionalidades por tenant sin duplicar código**.

### Modelo de datos

BooleanFields directamente en `Tenant` (no un motor de flags; innecesario para esta escala):

- `blog_enabled` — sección/rutas de blog.
- `faq_enabled` — página y bloque FAQ.
- `testimonials_enabled` — bloque de testimonios.
- `lead_capture_enabled` — formulario de contacto / captación de leads.

**Relación con la visibilidad por contenido:** el flag es el **interruptor maestro** (controla nav, rutas y disponibilidad). *Dentro* de una feature activada, una sección igualmente se oculta si no tiene contenido ("vacío = oculto"). Así, `faq_enabled=True` con cero FAQs no rompe el diseño.

### Uso en templates

```django
{% if tenant.faq_enabled and faqs %}
  {% include "components/faq.html" %}
{% endif %}
```

### Uso en navegación

El navbar (`tenant_base.html`) construye los ítems condicionalmente: el enlace a Blog solo aparece si `blog_enabled`; el de FAQ si `faq_enabled`.

### Uso en rutas

No basta con ocultar enlaces: las vistas de una feature desactivada devuelven **404**. Un decorador `@feature_required("blog_enabled")` protege las vistas de blog y el endpoint del formulario (`lead_capture_enabled`).

---

## SEO

Prioridad absoluta, implementado **por tenant** y **por página**.

- **Meta tags dinámicos:** `components`/`base.html` reciben `seo` con cascada: `PageSeo` → `SeoSettings` (defaults) → plataforma.
- **Canonical:** siempre sobre el **dominio primario**; los secundarios hacen **301** al primario.
- **Open Graph / Twitter Cards:** parametrizados por página; `og:site_name` = nombre del tenant, `og:locale = es_CO`.
- **Schema.org / JSON-LD:** módulo Python (port de `structuredData.ts`): `AccountingService` (NIT, dirección, teléfono, tarjeta profesional), `WebSite`, `BreadcrumbList`, `Service`, `FAQPage`, `BlogPosting`. Render con `json_script`.
- **`sitemap.xml` por tenant:** `django.contrib.sitemaps` filtrado por `request.tenant`, con `lastmod`. Test de aislamiento.
- **`robots.txt` por tenant:** apunta al sitemap del dominio; `Disallow: /` mientras `is_published=False`.
- **URLs amigables** en español con slugs.
- **Analítica:** `SeoSettings` guarda `ga_id`/`gsc_token`/`tag_manager_id` por tenant.
- **Core Web Vitals:** preload del hero; imágenes WebP/AVIF con `srcset` y dimensiones; media por S3/CloudFront (nunca por Django); CSS purgado; JS mínimo; fuentes con `preconnect` + `font-display: swap`.
- **Migración sin pérdida de ranking:** redirects 301 de URLs antiguas; conservar slugs.

---

## Dominios

- **Modelo `Domain`:** un tenant puede tener varios dominios (apex + `www` + antiguos); uno `is_primary` (define canonical), los demás 301 al primario.
- **SSL — Caddy On-Demand TLS:** certificados Let's Encrypt automáticos por dominio en el primer request. Wildcard (DNS-01) para `*.<plataforma>` provisionales.
- **Validación (endpoint `ask`):** Caddy consulta si el dominio está en `Domain` y habilitado antes de emitir; **allowlist desde BD + rate limit**.
- **Persistencia de certificados:** `/data` de Caddy en **volumen persistente** (evita re-emisión y rate limits de Let's Encrypt).

**Flujo de alta de dominio:** registrar en superadmin (`is_verified=False`) → cliente crea DNS (A/AAAA o CNAME) → primer request emite cert vía Caddy (validado por `ask`) → marcar `is_verified=True`, `ssl_status=active` → publicar (`is_published=True`). Los clientes conservan su DNS y solo añaden registros; la agencia **no** crea hosted zones por cliente.

---

## Panel Cliente

### Decisión: dashboard custom mínimo (no se expone el admin de Django)

El admin nativo se descarta para el cliente (mala UX para no técnicos, riesgo de exponer estructura). Con **un solo editor no técnico** y un conjunto pequeño y fijo de cosas editables, se construye un **dashboard custom mínimo** que garantiza la separación contenido/estructura.

**Entrega escalonada:** para los primeros clientes puede usarse **white-glove** (la agencia edita vía admin); el dashboard mínimo es el objetivo de la Fase 3.

### Inventario de contenido editable (qué puede editar el cliente)

| Página | Componente | Campos editables por el cliente | Modelo |
|---|---|---|---|
| Global | Navbar/Footer | (estructura fija; solo logo y datos de contacto) | ThemeSettings / SiteContent |
| Home | Hero | título, subtítulo, imagen, etiqueta CTA | SiteContent |
| Home | Indicadores económicos | **no editable** (dato global) | EconomicIndicator |
| Home | Onboarding (pasos) | textos de los pasos | SiteContent |
| Home | Servicios / Testimonios / CTA | vía sus modelos | Service / Testimonial / SiteContent |
| Nosotros | Hero + cuerpo | título, subtítulo, biografía/cuerpo | SiteContent |
| Servicios | Lista + detalle | CRUD: título, resumen, cuerpo, imagen, orden, publicado | Service |
| FAQ | Acordeón | CRUD: pregunta, respuesta, orden | FAQ |
| Contacto | Datos + formulario | whatsapp, email, teléfono, horarios, redes; ver leads | SiteContent / Lead |
| Blog | Artículos | CRUD: título, extracto, cuerpo, portada, categoría, estado | Post |
| Legales | Texto legal | datos legales (razón social, NIT, responsable) | SiteContent |
| SEO | Por página | title, description, imagen social, noindex | PageSeo |

El cliente **no** edita: layout, componentes, navegación, tema/colores (preset elegido por la agencia), dominios ni feature flags.

### Pantallas (dashboard mínimo)

1. Login en el dominio propio + recuperación de contraseña.
2. Resumen: estado del sitio, métricas básicas, leads recientes.
3. Contenido y servicios (textos de `SiteContent` + CRUD de `Service`).
4. FAQ y testimonios (CRUD con orden).
5. Datos de contacto.
6. Bandeja de leads (ver, marcar gestionado, exportar).

**UX:** previsualización, validación inline, límites de longitud, imágenes normalizadas server-side a los ratios del diseño, lenguaje no técnico.

---

## Superadmin

### Decisión: Django admin + acciones custom

La agencia es técnica; el admin aporta el 90% gratis. No se invierte en estética sino en **acciones** que ahorran tiempo.

**Funcionalidades:** listado de tenants (estado, dominio primario, SSL); **crear cliente** (`clone_tenant`, ver Operaciones); gestión de dominios; gestión de usuarios; **toggles de feature flags**; edición de contenido de cualquier tenant (white-glove); indicadores económicos globales; export lógico por tenant; estado del sistema y errores. **Acceso restringido:** host `admin.<plataforma>`, solo `is_staff`, con **2FA** (TOTP).

---

## Operaciones de Plataforma

### Clonación de Tenants (`clone_tenant`)

Crear un cliente nuevo en pocos minutos copiando un **tenant plantilla** (`is_template=True`).

**Copia (allowlist estricta):** `ThemeSettings`, `SiteContent` (placeholders), `SeoSettings`, `PageSeo`, `Service`, `FAQ`, `Testimonial`, estructura/estado inicial y feature flags por defecto.

**Nunca copia:** `Lead`, `User`/credenciales, `Domain`, `AuditLog`. Esta allowlist es la mitigación del riesgo principal (arrastrar datos de otro cliente).

**Flujo:** seleccionar tenant plantilla → `clone_tenant(source, nombre_nuevo)` → crea `Tenant` (`is_template=False`, `is_published=False`), copia las entidades permitidas, crea `Domain` provisional `<cliente>.<plataforma>` y `User` owner con email de bienvenida.

**Implementación recomendada:** función transaccional (`transaction.atomic`) expuesta como **acción de admin** y como **management command** (`manage.py clone_tenant`). Iterar por modelos de la allowlist, `pk=None` + reasignar `tenant`, preservando `order`/slugs.

**Riesgos y mitigación:** copiar datos sensibles → allowlist explícita testeada; clon a medias → transacción atómica; colisión de slugs → únicos por tenant (no hay colisión entre tenants).

**Criterio de aceptación:** *"Creo un cliente nuevo, editable y listo para configurar dominio, en < 5 minutos."*

### Staging

Entorno para **validar cambios antes de producción**.

- **Infraestructura:** réplica del patrón de producción, dimensionada al mínimo. Para un operador único: una instancia pequeña **apagable** (se enciende solo al validar, para ahorrar coste) + **base de datos separada** (nunca la de producción).
- **Dominios:** `staging.<plataforma>` (con su wildcard) para previsualizar tenants; tenants de staging siempre `noindex` + `robots Disallow`.
- **Flujo de despliegue:** `git push` → deploy a staging → smoke test (go-live checklist abreviada) → promover la misma imagen/commit a producción. Migraciones se prueban primero en staging.

**Criterio de aceptación:** *"Puedo validar un cambio en staging con datos no productivos antes de tocar producción."*

### Backups y Recuperación

**PostgreSQL:**
- **Frecuencia:** backups automáticos diarios de la BD gestionada + **PITR** (point-in-time recovery) por retención de WAL.
- **Retención:** 7–14 días automáticos; snapshot manual mensual conservado más tiempo.
- **Restauración:** restore de instancia desde snapshot/PITR para recuperación total.

**Archivos Media (S3):**
- **Frecuencia/almacenamiento:** **versionado de bucket** activado (cada cambio conserva versión anterior) + regla de ciclo de vida; opción de replicación a un segundo bucket/región.

**Recuperación granular por tenant:**
- Como PITR restaura la BD completa, se complementa con **export lógico por tenant** (`manage.py export_tenant <id>` → `dumpdata` filtrado + manifiesto de su prefijo S3). Sirve también para portabilidad y derecho de supresión (Ley 1581).

**Procedimiento de recuperación (total):** elegir snapshot/PITR → restaurar instancia → re-apuntar la app → verificar (go-live checklist) → la media persiste en S3.

**Procedimiento de recuperación (un tenant):** `import_tenant` desde su export más reciente → restaurar sus objetos S3 desde versionado.

**Criterio de aceptación:** *"Puedo restaurar un tenant completo desde backup."*

### Auditoría

Trazabilidad mínima de cambios (Fase 3). Modelo `AuditLog(actor, action, entity, entity_id, tenant, created_at)`.

- **Qué se registra:** mutaciones sobre entidades clave del dashboard y del admin: editar servicio, eliminar FAQ, cambiar SEO, editar contenido, publicar/despublicar.
- **Cómo:** helper `log_action(actor, action, instance)` invocado desde vistas del dashboard y señales del admin. Right-sized: sin almacenar diffs al inicio (solo quién/qué/cuándo/entidad); el diff se añade solo si surge la necesidad.
- **Complemento:** tag `tenant` en logs de aplicación y Sentry para depuración.

**Criterio de aceptación:** *"Puedo saber quién cambió qué y cuándo en un tenant."*

### Analytics básicos

Métricas **operativas** por tenant (Fase 3). Sin construir una plataforma de analítica.

- **Derivadas de BD (gratis):** formularios enviados y leads generados = consultas sobre `Lead`; mostradas en el resumen del dashboard.
- **Visitas:** se **integra analítica externa ligera** por tenant (campos `ga_id`/script Plausible en `SeoSettings`); **no** se construye un tracker propio (sería sobreingeniería).

**Criterio de aceptación:** *"El cliente ve sus leads y formularios; las visitas vienen de su analítica externa."*

### Checklist de publicación de un nuevo cliente (Go-Live)

Checklist operativa real a ejecutar antes de marcar `is_published=True`:

- [ ] **Dominio configurado** (DNS apunta a la plataforma; `Domain` con `is_primary`).
- [ ] **SSL activo** (Caddy emitió el certificado; `ssl_status=active`).
- [ ] **Sitemap funcionando** (`/sitemap.xml` lista solo URLs de este tenant).
- [ ] **Robots funcionando** (`/robots.txt` correcto; sin `Disallow: /` al publicar).
- [ ] **Canonical correcto** (apunta al dominio primario).
- [ ] **SEO básico configurado** (`SeoSettings` + `PageSeo` de home/servicios/contacto; GA/GSC si aplica).
- [ ] **Usuario cliente creado** (owner con acceso y contraseña entregada).
- [ ] **Backup verificado** (export del tenant generado y validado).
- [ ] **Formulario probado** (envío crea `Lead` y `lead_capture_enabled` correcto).
- [ ] **Emails probados** (notificación de lead llega al correo del contador desde SES).

---

## Seguridad

- **Aislamiento entre tenants:** scoping explícito + tests de aislamiento en CI (red de seguridad principal).
- **Autenticación:** `User` custom (email); validadores fuertes; **2FA superadmin**; rate-limit y bloqueo por intentos.
- **Autorización:** regla única `is_staff or user.tenant_id == request.tenant_id`; mixins de vista.
- **Sesiones/cookies:** `Secure`, `HttpOnly`, `SameSite`; **host-only** (login en dominio propio) → aislamiento de sesión automático.
- **CSRF:** POST same-origin validados por `Origin`/`Referer` contra `Host`; sin POST cross-origin.
- **Formularios públicos (anti-spam):** honeypot + rate limit + Cloudflare Turnstile.
- **Subida de archivos:** validar tipo/tamaño, renombrar, prefijo `tenant_<id>/` en S3.
- **Headers:** HSTS, CSP, X-Content-Type-Options, Referrer-Policy.
- **Datos personales (Ley 1581):** consentimiento en `Lead`; export y borrado por tenant.
- **Trazabilidad:** `AuditLog` + tag `tenant` en logs/Sentry.
- **Secrets:** variables de entorno / AWS Secrets Manager; nunca en el repo.

**Riesgos priorizados:** (1) fuga entre tenants por query sin filtrar; (2) `clone_tenant` arrastrando datos sensibles; (3) emisión SSL abusiva; (4) media accesible cross-tenant; (5) spam en formularios.

---

## AWS

Prioridad: simplicidad, bajo coste, mantenimiento fácil por una persona.

### Arquitectura

```
DNS de clientes ──► IP elástica
                       │
                ┌──────▼───────────────────────────┐
                │ EC2 / Lightsail (1 instancia prod)│
                │  Caddy (TLS) ─► Gunicorn/Django    │
                │  estáticos vía WhiteNoise          │
                └──────┬─────────────────────────────┘
                       │
            ┌──────────▼──────────┐      ┌──────────────┐
            │ PostgreSQL gestionada│      │      S3       │ media (tenant_<id>/) + versionado
            │ (RDS / Lightsail DB) │      └──────┬───────┘
            │ backups + PITR       │             │ (opcional)
            └──────────────────────┘      ┌──────▼───────┐
                                          │  CloudFront   │
                                          └──────────────┘
      Staging: instancia pequeña apagable + BD separada (staging.<plataforma>)
      correo ──► SES (desde dominio de plataforma)
```

### Decisiones

- **Hosting:** una instancia de producción (escala vertical primero). SPOF aceptable porque los **datos viven en BD gestionada** y la infra es reproducible (Docker Compose).
- **Base de datos:** **gestionada desde el día 1** (RDS o Lightsail Managed DB) por backups automáticos + PITR.
- **Estáticos:** WhiteNoise. **Media:** S3 (`django-storages`, prefijo `tenant_<id>/`, versionado). Nunca servida por Django.
- **CDN:** CloudFront opcional.
- **SSL:** Caddy (no ACM).
- **Correo:** SES; salir del sandbox; notificaciones desde el dominio de plataforma.
- **Staging:** instancia pequeña **apagable** + BD separada (se enciende para validar).

### Trampas de coste evitadas

- **No usar NAT Gateway** (~$32/mes): app en subred pública con IP elástica.
- **No crear hosted zone Route 53 por cliente** ($0.50/zona): los clientes conservan su DNS.

### Estimación de costos (infraestructura, us-east-1, aprox.)

**Escenario A — Lean (Lightsail), 10–30 clientes:**

| Recurso | Especificación | USD/mes |
|---|---|---|
| Lightsail instancia | 4 GB / 2 vCPU | $24 |
| Lightsail Managed DB | 1 GB, backups incl. | $15 |
| S3 (media + versionado) | 5–10 GB | $1–2 |
| Salida de datos | tráfico bajo | $0–3 |
| SES | leads | <$1 |
| Route 53 | 1 zona | $0.50 |
| Snapshots | mensuales | $1–2 |
| **Total** | | **≈ $43–48/mes** (≈ $1.5/cliente a 30) |

> Staging apagado: ~$0. Encendido puntual: + ~$5–12/mes prorrateado.

**Escenario B — Resiliente (EC2 + RDS), 30–100 clientes:**

| Recurso | Especificación | USD/mes |
|---|---|---|
| EC2 app | t4g.medium (ARM) | $24 (≈$15 reservado) |
| EBS gp3 | 40 GB | $3 |
| RDS Postgres | db.t4g.small Single-AZ + 30 GB | $30 (≈$20 reservado) |
| S3 (media + versionado) | 20–40 GB | $2–4 |
| CloudFront | 100–300 GB egress | $5–15 |
| SES | miles de correos | $1–2 |
| Route 53 | 1–3 zonas propias | $1–2 |
| CloudWatch | básico | $2–4 |
| Staging | instancia pequeña apagable + BD | $5–20 (según uso) |
| **Total** | | **≈ $73–115/mes** (≈ $0.7–1.1/cliente a 100) |

**Alta disponibilidad (futuro):** RDS Multi-AZ (+~$30) y/o segunda instancia + ALB (+~$30–40). Solo cuando la facturación lo justifique.

> Excluye: tiempo de la agencia, registro de dominios (lo paga el cliente) y correo corporativo de los clientes.

---

## MVP

Objetivo: **vender sitios, gestionar clientes, permitir edición de contenido y soportar múltiples dominios con SSL**, sin funcionalidades innecesarias.

**Incluye:** modelos `Tenant`/`Domain`/`User`/`ThemeSettings`/`SiteContent`/`SeoSettings`/`PageSeo`/`Service`/`FAQ`/`Lead`/`EconomicIndicator`; middleware de tenant + context processor; plantillas migradas (`base`/`tenant_base`/componentes/páginas) con temas preestablecidos; feature flags; SEO por tenant (meta, canonical, JSON-LD, sitemap, robots); formulario → `Lead` durable + notificación + anti-spam; Caddy on-demand TLS con un dominio real; superadmin con `clone_tenant`, dominios e indicadores; edición por el cliente (white-glove o dashboard mínimo); backups verificados; deploy 1 instancia + BD gestionada + S3.

**Excluido del MVP:** blog, dashboard completo, auditoría, analytics, staging permanente, CloudFront, alta disponibilidad, caché.

---

## Roadmap por fases

> Estimaciones para 1 desarrollador.

### Fase -1 — Diseño funcional y modelado del producto (2–4 días)

- **Objetivo:** congelar las decisiones funcionales **antes de escribir código**.
- **Entregables (se producen y congelan):**
  - **Mapa del sitio:** Home · Nosotros · Servicios (lista + detalle) · FAQ · Contacto · Blog (opcional) · Legales (ver §Arquitectura de Templates).
  - **Inventario de componentes:** Navbar · Hero · Service Cards · FAQ · Testimonios · Indicadores económicos · CTA · Footer · Contact Form · Blog Cards (ver §Arquitectura de Templates).
  - **Inventario de contenido editable:** por página y por componente (ver tabla en §Panel Cliente).
  - **Definición de entidades:** Tenant, Domain, User, ThemeSettings, SiteContent, SeoSettings, PageSeo, Service, FAQ, Testimonial, Lead, Post, AuditLog, EconomicIndicator (ver §Modelo de Datos).
  - **Roles:** Superadmin (agencia) y Cliente.
  - **Matriz de permisos** (abajo).
- **Matriz de permisos:**

  | Acción | Superadmin | Cliente |
  |---|---|---|
  | Crear/clonar tenants | ✅ | ❌ |
  | Gestionar dominios y SSL | ✅ | ❌ |
  | Gestionar usuarios | ✅ | ❌ |
  | Activar/desactivar feature flags | ✅ | ❌ |
  | Elegir/cambiar tema (preset) | ✅ | ❌ |
  | Editar contenido (textos, servicios, FAQ, testimonios) | ✅ (cualquiera) | ✅ (solo el suyo) |
  | Editar SEO básico por página | ✅ | ✅ (solo el suyo) |
  | Ver/gestionar leads | ✅ | ✅ (solo el suyo) |
  | Editar layout/plantillas/navegación | ✅ (código) | ❌ |
  | Backups / export / restore | ✅ | ❌ |
  | Ver auditoría | ✅ | ❌ |

- **Criterio de aceptación:** **no se escribe código hasta que esta fase esté cerrada y aprobada.**
- **Dependencias:** ninguna. **Riesgos:** contenido/diseño no congelados → retrabajo en fases siguientes.

### Fase 0 — Fundaciones Django (3–5 días)

- **Objetivo:** esqueleto sólido y decisiones irreversibles tomadas.
- **Alcance:** proyecto con settings por entorno (dev/staging/prod); `User` custom (login email); Postgres; apps `tenants`/`content`/`dashboard`; Tailwind CLI; `base.html` con tokens; CI con linter + placeholder de test de aislamiento.
- **Criterios:** tests verdes; `User` custom operativo; settings split.
- **Riesgos:** olvidar `User` custom (bloquea para siempre) → primero.

### Fase 1 — Migración Astro + Templates + Multi-Tenant (5–8 días)

- **Objetivo:** Contaluz servido desde Django, multi-tenant, con paridad visual (Opción B de migración).
- **Alcance:** `Tenant`/`Domain`/`ThemeSettings`/`SiteContent`/`SeoSettings`/`PageSeo`; middleware + context processor; `TenantContentMixin`; migrar páginas; temas; port de JS y JSON-LD.
- **Entregable obligatorio:** **Documento de arquitectura de templates** (`base.html` → `tenant_base.html` → componentes → páginas) con responsabilidades, herencia, reutilización y estrategia de mantenimiento (ver §Arquitectura de Templates).
- **Criterios:** paridad visual; head SEO correcto; cambiar de tema cambia el sitio; **test de aislamiento real (2 tenants) en CI**.
- **Riesgos:** divergencia visual; fugas → mixin + tests.

### Fase 2 — Contenido editable + SEO + Dominios + SSL + Backups + Clonado + Staging (7–11 días)

- **Objetivo:** sitio vendible y administrable + operación reproducible.
- **Alcance:** CRUD de `Service`/`FAQ`/`SiteContent`/`SeoSettings`; **feature flags** operativos (templates, nav, rutas con `@feature_required`); `sitemap`/`robots` por tenant; canonical multi-dominio; formulario → `Lead` durable + cron `notify_new_leads` + anti-spam; Caddy on-demand TLS + endpoint `ask`; superadmin con **`clone_tenant`** y gestión de dominios; **backups** (PITR + versionado S3 + export por tenant); **staging** (`staging.<plataforma>`); deploy AWS.
- **Entregables:** 2 tenants en 2 dominios con HTTPS; clonado funcional; backups verificados; staging operativo. **A partir de aquí se puede vender.**
- **Criterios:** cada sitemap lista solo su tenant; SSL automático; ningún lead se pierde ante fallo de email; **"puedo restaurar un tenant completo desde backup"**; **"creo un cliente en < 5 min"**; preview con `noindex`.
- **Riesgos:** DNS/SSL (probar pronto); `/data` de Caddy persistente; `clone_tenant` (allowlist testeada).

### Fase 3 — Dashboard Cliente + Auditoría + Métricas básicas (5–8 días)

- **Objetivo:** UX para el editor no técnico + trazabilidad y métricas operativas.
- **Alcance:** dashboard mínimo (5 pantallas, login en dominio propio, previsualización); **auditoría** (`AuditLog` de mutaciones clave); **analytics básicos** (leads/formularios desde BD + integración de analítica externa por tenant).
- **Criterios:** un no técnico edita sin tocar estructura; acceso scoped; **"sé quién cambió qué y cuándo"**; el cliente ve leads y formularios.
- **Riesgos:** scope creep → ceñirse a 5 pantallas.

### Fase 4 — Blog opcional + Exportación (3–5 días)

- **Objetivo:** blog activable por flag y portabilidad.
- **Alcance:** `Post` + `BlogPosting` JSON-LD; `blog_enabled` (nav + rutas + índice; 404 si off); export lógico por tenant consolidado.
- **Criterios:** blog 404 si flag off; export reproducible.

### Fase 5 — Hardening + Rendimiento + Escalabilidad (continuo, bajo demanda)

- **Objetivo:** Core Web Vitals, seguridad y resiliencia según tracción.
- **Alcance:** CloudFront + pipeline de imágenes; caché de página por tenant **solo si las métricas lo exigen**; CSP/HSTS; monitorización; alta disponibilidad (RDS Multi-AZ, segunda instancia + ALB).

---

## Riesgos

| # | Riesgo | Impacto | Mitigación |
|---|---|---|---|
| 1 | Fuga de datos entre tenants (query sin filtrar) | Crítico | Scoping explícito + tests de aislamiento en CI |
| 2 | `clone_tenant` arrastra datos sensibles (leads/usuarios/dominios) | Crítico | Allowlist estricta testeada; transacción atómica |
| 3 | Pérdida de datos por SPOF / disco efímero | Crítico | BD gestionada + PITR; infra reproducible; export por tenant |
| 4 | Pérdida de leads por email síncrono | Alto | Persistir `Lead` antes de notificar; envío por cron |
| 5 | Re-emisión de certificados y rate limit de Let's Encrypt | Alto | Volumen persistente para `/data` de Caddy; `ask` con allowlist |
| 6 | Spam en formularios públicos en N dominios | Alto | Honeypot + Turnstile + rate limit |
| 7 | Cambio roto desplegado a producción | Alto | Staging obligatorio + go-live checklist |
| 8 | Tenant en preview indexado por Google | Medio | `noindex` + `robots Disallow` mientras `is_published=False` |
| 9 | Contenido duplicado entre dominios del tenant | Medio | Canonical al primario + 301 de secundarios |
| 10 | Drift de diseño Astro ↔ Django | Medio | Congelar Astro; Django única fuente de verdad |
| 11 | Coste AWS desbordado | Medio | Sin NAT Gateway; sin hosted zone por cliente; staging apagable |
| 12 | Sobreingeniería (features prematuras) | Medio | Principio de resistir; flags como BooleanFields; analytics externos |
| 13 | Incidente del producto tumba el canal de ventas | Medio | Corporativo como deploy estático independiente |

---

## Decisiones Arquitectónicas

Reversibilidad: **[I]** Irreversible/muy costosa (antes de codificar) · **[C]** Costosa pero migrable · **[F]** Flexible.

| # | Decisión | Rev. |
|---|---|---|
| 1 | Multi-tenancy row-level con `tenant_id` | I |
| 2 | Migración Astro = **Opción B** (multi-tenant desde el inicio, 1 tenant) | I |
| 3 | `User` custom (`AbstractUser`, login email) desde el inicio | I |
| 4 | `TenantOwnedModel` + scoping **explícito** (sin manager mágico) | I |
| 5 | PK `BigAutoField` + slugs públicos (no UUID) | C |
| 6 | Slugs únicos **por tenant** | I |
| 7 | Test de aislamiento entre 2 tenants en CI desde el día 1 | I |
| 8 | Un editor por sitio → `User.tenant` FK, sin roles ni Membership | I |
| 9 | Login del cliente en su dominio propio (cookies host-only) | C |
| 10 | Sin modelo `Page`; contenido en `SiteContent`/`SeoSettings`/`ThemeSettings`/`PageSeo` | C |
| 11 | Feature flags por tenant como BooleanFields + visibilidad por contenido | F |
| 12 | Jerarquía de templates `base` → `tenant_base` → páginas + componentes | C |
| 13 | Una plantilla, temas preestablecidos (sin color picker ni variantes) | F |
| 14 | Resolución de tenant por `Host` sin cache | F |
| 15 | Caddy On-Demand TLS + wildcard provisional + `/data` persistente | C |
| 16 | Canonical y SEO anclados al dominio primario | C |
| 17 | `sitemap.xml`/`robots.txt` por tenant | C |
| 18 | Media en S3 (prefijo + versionado); estáticos por WhiteNoise | C |
| 19 | BD gestionada desde el día 1 (datos nunca en disco efímero) | C |
| 20 | Sin NAT Gateway y sin hosted zone Route 53 por cliente | F |
| 21 | Indicadores económicos = dato global, edición manual | F |
| 22 | Corporativo = deploy estático independiente (no es tenant) | C |
| 23 | Superadmin = Django admin; panel cliente = dashboard custom mínimo | F |
| 24 | Alta de cliente vía `clone_tenant` desde tenant plantilla con **allowlist** | F |
| 25 | Leads persistidos antes de notificar; notificación por cron (sin Celery) | F |
| 26 | Staging apagable con BD separada | F |
| 27 | Auditoría mínima (quién/qué/cuándo/entidad), sin diffs al inicio | F |
| 28 | Analytics: métricas de BD + analítica externa (no tracker propio) | F |
| 29 | Sin caché distribuida hasta que las métricas lo exijan | F |

**Decidir obligatoriamente antes de escribir código:** 1, 2, 3, 4, 6, 7, 8 (y el patrón de 9, 18, 19).

---

## Evolución Futura

> Clasificación: Impacto (Alto/Medio/Bajo) · Complejidad (Alta/Media/Baja) · Prioridad (P1 inminente / P2 medio plazo / P3 largo plazo).

### Producto y negocio
- **Verticalización a otros nichos** (abogados, dentistas, psicólogos): mismo motor, cambia el tenant plantilla, los temas y el schema.org. *Alto · Media · P2.* **Mayor palanca de negocio.**
- **Planes/suscripciones con Stripe** (feature flags como upsell). *Alto · Media · P2.*
- **Más temas preestablecidos.** *Medio · Media · P3.*

### SEO y contenido
- **Schema.org enriquecido** (LocalBusiness con geo, AggregateRating de reseñas). *Alto · Baja · P1.*
- **Blog con calendario tributario** y plantillas de artículos. *Alto · Media · P2.*
- **Páginas SEO locales programáticas** ("contador en {ciudad}"). *Alto · Media · P2.*
- **Generación automática de OG images.** *Medio · Media · P3.*

### Automatización e IA
- **Notificaciones de leads en tiempo real** (WhatsApp/Telegram). *Alto · Baja · P1.*
- **Integración CRM / Google Sheets / webhooks.** *Alto · Baja · P2.*
- **Health checks de dominios/SSL con alertas.** *Medio · Media · P2.*
- **Generación asistida de contenido** desde el briefing del cliente. *Alto · Media · P2.*
- **Chatbot por tenant** entrenado en servicios/FAQ. *Medio · Alta · P3.*

### Escalabilidad e infraestructura
- **Alta disponibilidad** (RDS Multi-AZ + ALB) cuando la facturación lo justifique. *Medio · Media · P3.*
- **Caché de página por tenant** invalidada al guardar, solo si las métricas lo exigen. *Bajo · Media · P3.*

---

*Fin del documento.*

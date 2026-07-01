# Resumen de Implementacion - Fase 4

Se implemento la base de la Fase 4: blog opcional por tenant, `BlogPosting` JSON-LD, rutas publicas protegidas por feature flag, dashboard de blog y export logico consolidado.

## Pulido Previo de Fase 3

- Se agregaron metricas de leads por rango de fechas en el dashboard.
- El resumen del dashboard ahora permite filtrar por fecha inicial y fecha final.
- Se muestran leads totales, nuevos y gestionados dentro del rango seleccionado.

## Funcionalidades Implementadas

- Modelo `Post` tenant-scoped con slug unico por tenant.
- Estados de articulo: borrador y publicado.
- Admin de `Post` con filtros, busqueda y prepopulated slug.
- `PostForm` para dashboard.
- Seccion de blog en dashboard si `tenant.blog_enabled` esta activo.
- Listado, creacion y edicion de articulos desde dashboard.
- Rutas publicas `/blog` y `/blog/<slug>`.
- 404 automatico para blog si `blog_enabled=False`.
- Listado publico de posts publicados.
- Detalle publico de post publicado.
- Exclusión de borradores en rutas publicas.
- `BlogPosting` JSON-LD para el detalle del articulo.
- Enlace de blog en navbar desktop y movil cuando el flag esta activo.
- Posts publicados incluidos en `sitemap.xml`.
- `export_tenant` ahora incluye `Post`.
- `clone_tenant` ahora copia posts desde el tenant plantilla.
- Tests agregados para blog, dashboard, sitemap, export y metricas por rango.

## Validacion Ejecutada

- `python manage.py check` -> OK.
- `python -m ruff check .` -> OK.
- `npm run build:css` -> OK.
- Diagnosticos del IDE -> sin errores.

## Nota Sobre Tests

Se intento ejecutar `python manage.py test`, pero la base local PostgreSQL en `localhost:5432` dejo de responder con timeout durante la creacion de la base de test. Se confirmo con una conexion directa usando `psycopg` y `connect_timeout=5`, que tambien fallo por timeout.

Cuando PostgreSQL vuelva a estar disponible, ejecutar:

```powershell
python manage.py test
```

## Nota Sobre Marcadores

El codigo manual nuevo o modificado durante esta implementacion fue marcado con el comentario `cambio fase 4` en los formatos compatibles de cada archivo. La migracion `apps/content/migrations/0004_post.py` fue creada manualmente porque `makemigrations` quedo colgado sin salida; no se marco linea por linea para mantenerla limpia como archivo de migracion.

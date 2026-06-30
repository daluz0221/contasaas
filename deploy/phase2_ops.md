# Operacion Fase 2

<!-- cambios fase 2 -->

## Staging

<!-- cambios fase 2 -->

- Usar `DJANGO_SETTINGS_MODULE=config.settings.staging`. <!-- cambios fase 2 -->
- Usar BD separada de produccion. <!-- cambios fase 2 -->
- Apuntar `staging.<plataforma>` al mismo patron Caddy/Gunicorn. <!-- cambios fase 2 -->
- Mantener tenants de staging con `is_published=False` para `noindex` y `robots Disallow`. <!-- cambios fase 2 -->

## Backups

<!-- cambios fase 2 -->

- Activar PITR/backups automaticos en la BD gestionada. <!-- cambios fase 2 -->
- Activar versionado del bucket S3 de media. <!-- cambios fase 2 -->
- Ejecutar `python manage.py export_tenant <slug>` para export logico granular. <!-- cambios fase 2 -->

## Go-Live

<!-- cambios fase 2 -->

- Validar dominio primario y secundarios en `Domain`. <!-- cambios fase 2 -->
- Confirmar que `/sitemap.xml` solo lista URLs del tenant actual. <!-- cambios fase 2 -->
- Confirmar que `/robots.txt` permite indexar solo cuando `is_published=True`. <!-- cambios fase 2 -->
- Probar envio de formulario y luego `python manage.py notify_new_leads`. <!-- cambios fase 2 -->

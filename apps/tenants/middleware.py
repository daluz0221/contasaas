from django.conf import settings
from django.http import Http404

from .models import Domain, Tenant, normalize_host


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.tenant = self.resolve_tenant(request)
        return self.get_response(request)

    def resolve_tenant(self, request):
        host = normalize_host(request.get_host())

        # El admin de Django gestiona su propia autenticación (login + is_staff),
        # por lo que no debe depender de la resolución de tenant ni quedar
        # bloqueado por el dominio. Esto no expone datos: sigue exigiendo credenciales.
        admin_url = getattr(settings, "ADMIN_URL", "admin/")
        admin_prefix = "/" + admin_url.strip("/") + "/"
        if request.path.startswith(admin_prefix):
            return None

        admin_host = getattr(settings, "PLATFORM_ADMIN_HOST", "")
        if admin_host and host == normalize_host(admin_host):
            return None

        local_hosts = getattr(settings, "PLATFORM_LOCAL_HOSTS", set())
        default_slug = getattr(settings, "DEFAULT_TENANT_SLUG", "")
        if host in local_hosts and default_slug:
            tenant = Tenant.objects.filter(slug=default_slug, is_active=True).first()
            if tenant:
                return tenant

        domain = (
            Domain.objects.select_related("tenant")
            .filter(host=host, tenant__is_active=True)
            .first()
        )
        
        if domain:
            return domain.tenant

        raise Http404("Tenant no encontrado para este dominio.")

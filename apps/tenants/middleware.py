from django.conf import settings
from django.http import Http404, HttpResponsePermanentRedirect  # cambios fase 2

from .models import Domain, Tenant, normalize_host


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.tenant_domain = None  # cambios fase 2
        request.tenant = self.resolve_tenant(request)
        redirect_response = self.redirect_secondary_domain(request)  # cambios fase 2
        if redirect_response:  # cambios fase 2
            return redirect_response  # cambios fase 2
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
        if request.path == "/_caddy/ask":  # cambios fase 2
            return None  # cambios fase 2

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
            request.tenant_domain = domain  # cambios fase 2
            return domain.tenant

        raise Http404("Tenant no encontrado para este dominio.")

    def redirect_secondary_domain(self, request):  # cambios fase 2
        domain = getattr(request, "tenant_domain", None)  # cambios fase 2
        if request.method not in {"GET", "HEAD"} or domain is None or domain.is_primary:  # cambios fase 2
            return None  # cambios fase 2
        primary_domain = request.tenant.primary_domain  # cambios fase 2
        if primary_domain is None or primary_domain.host == domain.host:  # cambios fase 2
            return None  # cambios fase 2
        scheme = "https" if request.is_secure() else "http"  # cambios fase 2
        return HttpResponsePermanentRedirect(f"{scheme}://{primary_domain.host}{request.get_full_path()}")  # cambios fase 2

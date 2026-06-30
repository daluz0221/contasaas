def tenant_context(request):
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        return {}

    return {
        "tenant": tenant,
        "site_content": getattr(tenant, "site_content", None),
        "theme": getattr(tenant, "theme_settings", None),
        "seo_settings": getattr(tenant, "seo_settings", None),
    }

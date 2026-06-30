def build_site_dict(tenant):
    content = tenant.site_content
    theme = tenant.theme_settings
    seo = tenant.seo_settings

    return {
        "branding": {
            "name": content.commercial_name,
            "legal_name": content.legal_name,
            "logo_url": theme.logo.url if theme.logo else "img/favicon.svg",
            "primary_color": theme.primary_color,
            "secondary_color": theme.secondary_color,
        },
        "professional": {
            "full_name": content.professional_name,
            "title": content.professional_title,
            "tarjeta_jcc": content.professional_license,
            "years_of_experience": content.years_of_experience,
            "location": {
                "city": content.city,
                "country": content.country,
                "address_line": content.address_line,
            },
        },
        "contact": {
            "whatsapp": content.whatsapp,
            "whatsapp_message": content.whatsapp_message,
            "email": content.email,
            "phone": content.phone,
            "working_hours": content.working_hours,
        },
        "seo": {
            "site_name": content.commercial_name,
            "meta_title": seo.default_title,
            "meta_description": seo.default_description,
            "keywords": seo.keywords,
            "og_image": seo.default_og_image,
            "canonical": canonical_base_url(tenant),
        },
        "sectors": content.sectors,
    }


def canonical_base_url(tenant):
    domain = tenant.primary_domain
    if domain is None:
        return ""
    return f"https://{domain.host}"

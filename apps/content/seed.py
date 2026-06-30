from apps.tenants.models import Domain, PageSeo, SeoSettings, SiteContent, Tenant, ThemeSettings

from .data import ECONOMIC_INDICATORS, LEGAL_LAST_UPDATED, ONBOARDING_STEPS, SERVICES, SITE, TESTIMONIALS
from .models import FAQ, EconomicIndicator, Service, Testimonial


def seed_contaluz(hosts=None):
    hosts = hosts or ["localhost", "127.0.0.1", "testserver", "contaluz.test"]
    tenant, _ = Tenant.objects.update_or_create(
        slug="contaluz",
        defaults={
            "name": "Contaluz",
            "is_active": True,
            "is_published": True,
            "is_template": True,
            "blog_enabled": False,
            "faq_enabled": True,
            "testimonials_enabled": True,
            "lead_capture_enabled": True,
        },
    )

    ThemeSettings.objects.update_or_create(
        tenant=tenant,
        defaults={
            "preset": ThemeSettings.PRESET_CONTALUZ,
            "primary_color": SITE["branding"]["primary_color"],
            "secondary_color": SITE["branding"]["secondary_color"],
        },
    )
    SiteContent.objects.update_or_create(
        tenant=tenant,
        defaults={
            "commercial_name": SITE["branding"]["name"],
            "legal_name": SITE["branding"]["legal_name"],
            "professional_name": SITE["professional"]["full_name"],
            "professional_title": SITE["professional"]["title"],
            "professional_license": SITE["professional"]["tarjeta_jcc"],
            "years_of_experience": SITE["professional"]["years_of_experience"],
            "city": SITE["professional"]["location"]["city"],
            "country": SITE["professional"]["location"]["country"],
            "address_line": SITE["professional"]["location"]["address_line"],
            "whatsapp": SITE["contact"]["whatsapp"],
            "whatsapp_message": SITE["contact"]["whatsapp_message"],
            "email": SITE["contact"]["email"],
            "phone": SITE["contact"]["phone"],
            "working_hours": SITE["contact"]["working_hours"],
            "hero_title": "Asesoria Contable y Tributaria con Rigor Profesional",
            "hero_subtitle": (
                "Tranquilidad financiera para su pyme o perfil personal en Colombia. "
                "Cumplimiento normativo con cercania y experiencia."
            ),
            "hero_cta_label": "Contactar por WhatsApp",
            "hero_image_url": "https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=1600&q=80",
            "about_body": (
                "Con mas de 15 anos de experiencia liderando la estrategia financiera de empresas "
                "colombianas. Mi enfoque combina rigor tecnico con una vision humana."
            ),
            "sectors": SITE["sectors"],
            "onboarding_steps": ONBOARDING_STEPS,
            "legal_last_updated": LEGAL_LAST_UPDATED,
        },
    )
    SeoSettings.objects.update_or_create(
        tenant=tenant,
        defaults={
            "default_title": SITE["seo"]["meta_title"],
            "default_description": SITE["seo"]["meta_description"],
            "default_og_image": SITE["seo"]["og_image"],
            "keywords": SITE["seo"]["keywords"],
        },
    )

    for index, host in enumerate(hosts):
        Domain.objects.update_or_create(
            host=host,
            defaults={
                "tenant": tenant,
                "is_primary": index == 0,
                "is_verified": True,
                "ssl_status": Domain.SSL_ACTIVE,
            },
        )

    for page_key in ["home", "about", "services", "contact", "privacidad", "terminos", "tratamiento-datos", "cookies"]:
        PageSeo.objects.get_or_create(tenant=tenant, page_key=page_key)

    for order, service in enumerate(SERVICES):
        Service.objects.update_or_create(
            tenant=tenant,
            slug=service["slug"],
            defaults={
                "title": service["title"],
                "short_title": service["short_title"],
                "summary": service["summary"],
                "description": service["description"],
                "subtitle": service["subtitle"],
                "audience": service["audience"],
                "filters": service["filters"],
                "order": order,
                "is_published": True,
            },
        )

    for order, faq in enumerate(
        [
            {
                "question": "Con cuanta anterioridad debo iniciar el proceso?",
                "answer": "Idealmente entre 4 y 6 semanas antes del vencimiento para garantizar analisis completo.",
            },
            {
                "question": "Que sucede si tengo una sancion pendiente con la DIAN?",
                "answer": "Disenamos un plan de regularizacion y estrategia de mitigacion de impactos con enfoque legal.",
            },
        ]
    ):
        FAQ.objects.update_or_create(tenant=tenant, question=faq["question"], defaults={"answer": faq["answer"], "order": order})

    for order, testimonial in enumerate(TESTIMONIALS):
        Testimonial.objects.update_or_create(
            tenant=tenant,
            author=testimonial["author"],
            defaults={
                "role": testimonial["role"],
                "quote": testimonial["quote"],
                "order": order,
                "is_published": True,
            },
        )

    for order, indicator in enumerate(ECONOMIC_INDICATORS):
        EconomicIndicator.objects.update_or_create(
            key=indicator["label"].lower().replace(" ", "-"),
            defaults={
                "label": indicator["label"],
                "value": indicator["value"],
                "validity": indicator["validity"],
                "source": indicator["source"],
                "order": order,
            },
        )

    return tenant

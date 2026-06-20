from django.http import Http404
from django.shortcuts import render
from django.utils.http import urlencode

from .data import (
    ECONOMIC_INDICATORS,
    FOOTER_INDICATORS,
    HOME_SERVICES,
    LEGAL_LAST_UPDATED,
    ONBOARDING_STEPS,
    SERVICE_FAQS,
    SERVICES,
    SITE,
    TESTIMONIALS,
)
from .seo import breadcrumb_schema, faq_page_schema, serialize_json_ld, service_schema


def whatsapp_url(message=None):
    text = message or SITE["contact"]["whatsapp_message"]
    return f"https://wa.me/{SITE['contact']['whatsapp']}?{urlencode({'text': text})}"


def base_context(**kwargs):
    context = {
        "site": SITE,
        "footer_indicators": FOOTER_INDICATORS,
        "whatsapp_url": whatsapp_url(),
        "body_class": "bg-[#F8F9FA]",
        "active_nav": "home",
        "page_title": SITE["seo"]["meta_title"],
        "page_description": SITE["seo"]["meta_description"],
        "canonical_path": "/",
        "og_image": SITE["seo"]["og_image"],
        "og_type": "website",
        "structured_data": [],
    }
    context.update(kwargs)
    context["canonical_url"] = f"{SITE['seo']['canonical']}{context['canonical_path']}"
    context["keywords"] = ", ".join(SITE["seo"]["keywords"])
    context["phone_href"] = SITE["contact"]["phone"].replace(" ", "")
    context["json_ld"] = serialize_json_ld(context["structured_data"])
    return context


def home(request):
    hero_image = "https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=1600&q=80"
    return render(
        request,
        "pages/home.html",
        base_context(
            active_nav="home",
            canonical_path="/",
            preload_image=hero_image,
            hero_image=hero_image,
            economic_indicators=ECONOMIC_INDICATORS,
            onboarding_steps=ONBOARDING_STEPS,
            services=HOME_SERVICES,
            testimonials=TESTIMONIALS,
            structured_data=breadcrumb_schema([{"name": "Inicio", "path": "/"}]),
        ),
    )


def about(request):
    return render(
        request,
        "pages/about.html",
        base_context(
            active_nav="about",
            canonical_path="/about",
            page_title="Sobre Contaluz | Experiencia contable y tributaria",
            page_description="Conozca la trayectoria, metodologia y principios de trabajo de Contaluz para acompanar empresas y personas naturales en Colombia.",
            structured_data=breadcrumb_schema(
                [
                    {"name": "Inicio", "path": "/"},
                    {"name": "Sobre mi", "path": "/about"},
                ]
            ),
            onboarding_steps=ONBOARDING_STEPS,
        ),
    )


def services(request):
    return render(
        request,
        "pages/services.html",
        base_context(
            active_nav="services",
            canonical_path="/services",
            page_title="Servicios contables y tributarios | Contaluz",
            page_description="Servicios de asesoria tributaria, contabilidad para pymes, NIIF, nomina, renta y auditoria financiera para empresas y personas en Colombia.",
            structured_data=[
                breadcrumb_schema(
                    [
                        {"name": "Inicio", "path": "/"},
                        {"name": "Servicios", "path": "/services"},
                    ]
                ),
                *[service_schema(service) for service in SERVICES],
            ],
            services=SERVICES,
        ),
    )


def service_detail(request, slug):
    service = next((item for item in SERVICES if item["slug"] == slug), None)
    if service is None:
        raise Http404("Servicio no encontrado")

    return render(
        request,
        "pages/service_detail.html",
        base_context(
            active_nav="services",
            canonical_path=f"/services/{slug}",
            page_title=f"{service['title']} | Contaluz",
            page_description=service["subtitle"],
            structured_data=[
                breadcrumb_schema(
                    [
                        {"name": "Inicio", "path": "/"},
                        {"name": "Servicios", "path": "/services"},
                        {"name": service["title"], "path": f"/services/{slug}"},
                    ]
                ),
                service_schema(service),
                faq_page_schema(SERVICE_FAQS),
            ],
            service=service,
            services=SERVICES,
            service_faqs=SERVICE_FAQS,
            service_whatsapp_url=whatsapp_url(f"Hola, quiero agendar una consultoria sobre {service['title']}."),
        ),
    )


def contact(request):
    return render(
        request,
        "pages/contact.html",
        base_context(
            active_nav="contact",
            canonical_path="/contact",
            page_title="Contacto | Agenda asesoria contable con Contaluz",
            page_description="Agende una consultoria contable o tributaria con Contaluz por WhatsApp, telefono o correo. Atencion para pymes y personas naturales en Colombia.",
            structured_data=breadcrumb_schema(
                [
                    {"name": "Inicio", "path": "/"},
                    {"name": "Contacto", "path": "/contact"},
                ]
            ),
        ),
    )


def legal_page(request, page_key):
    pages = {
        "privacidad": {
            "template": "legal/privacy.html",
            "title": "Politica de privacidad | Contaluz",
            "description": "Politica de privacidad de Contaluz conforme a la Ley 1581 de 2012, el Decreto 1074 de 2015 y demas normas concordantes vigentes en Colombia.",
            "heading": "Politica de privacidad",
            "breadcrumb": "Politica de privacidad",
        },
        "terminos": {
            "template": "legal/terms.html",
            "title": "Terminos y condiciones de uso | Contaluz",
            "description": "Terminos y condiciones de uso del sitio web de Contaluz, conformes a la legislacion colombiana vigente.",
            "heading": "Terminos y condiciones de uso",
            "breadcrumb": "Terminos y condiciones",
        },
        "tratamiento-datos": {
            "template": "legal/data_processing.html",
            "title": "Politica de tratamiento de datos personales | Contaluz",
            "description": "Politica de tratamiento de datos personales de Contaluz conforme a la Ley 1581 de 2012 y el Decreto Unico 1074 de 2015.",
            "heading": "Politica de tratamiento de datos personales",
            "breadcrumb": "Tratamiento de datos",
        },
        "cookies": {
            "template": "legal/cookies.html",
            "title": "Politica de cookies | Contaluz",
            "description": "Politica de cookies de Contaluz conforme a la Ley 1581 de 2012, los lineamientos de la SIC y el Estatuto del Consumidor.",
            "heading": "Politica de cookies",
            "breadcrumb": "Cookies",
        },
    }
    page = pages.get(page_key)
    if page is None:
        raise Http404("Documento legal no encontrado")

    return render(
        request,
        page["template"],
        base_context(
            active_nav="none",
            canonical_path=f"/{page_key}",
            page_title=page["title"],
            page_description=page["description"],
            legal_heading=page["heading"],
            legal_last_updated=LEGAL_LAST_UPDATED,
            structured_data=breadcrumb_schema(
                [
                    {"name": "Inicio", "path": "/"},
                    {"name": page["breadcrumb"], "path": f"/{page_key}"},
                ]
            ),
        ),
    )

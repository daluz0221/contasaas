from django.http import Http404, HttpResponse  # cambios fase 2
from django.shortcuts import redirect, render  # cambios fase 2
from django.utils.http import urlencode
from django.views.decorators.http import require_POST  # cambios fase 2

from apps.tenants.models import Domain, PageSeo, normalize_host  # cambios fase 2

from .features import feature_required  # cambios fase 2
from .forms import LeadForm  # cambios fase 2
from .models import FAQ, EconomicIndicator, Service, Testimonial
from .seo import breadcrumb_schema, faq_page_schema, serialize_json_ld, service_schema
from .site_context import build_site_dict


def current_tenant(request):
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        raise Http404("Tenant no encontrado.")
    return tenant


def whatsapp_url(site, message=None):
    text = message or site["contact"]["whatsapp_message"]
    return f"https://wa.me/{site['contact']['whatsapp']}?{urlencode({'text': text})}"


def published_services(tenant):
    return Service.objects.for_tenant(tenant).filter(is_published=True)


def published_faqs(tenant):
    return FAQ.objects.for_tenant(tenant).filter(is_published=True)


def page_seo(tenant, page_key):
    return PageSeo.objects.for_tenant(tenant).filter(page_key=page_key).first()


def base_context(request, page_key="home", canonical_path="/", **kwargs):
    tenant = current_tenant(request)
    site = build_site_dict(tenant)
    seo = page_seo(tenant, page_key)
    page_title = seo.title if seo and seo.title else site["seo"]["meta_title"]
    page_description = seo.description if seo and seo.description else site["seo"]["meta_description"]
    og_image = seo.og_image if seo and seo.og_image else site["seo"]["og_image"]
    noindex = bool(seo and seo.noindex) or not tenant.is_published
    context = {
        "site": site,
        "footer_indicators": EconomicIndicator.objects.all()[:3],
        "whatsapp_url": whatsapp_url(site),
        "body_class": "bg-[#F8F9FA]",
        "active_nav": "home",
        "page_title": page_title,
        "page_description": page_description,
        "canonical_path": canonical_path,
        "og_image": og_image,
        "og_type": "website",
        "robots_content": "noindex, nofollow" if noindex else "index, follow, max-image-preview:large",
        "lead_form": LeadForm(),  # cambios fase 2
        "structured_data": [],
    }
    context.update(kwargs)
    context["canonical_url"] = f"{site['seo']['canonical']}{context['canonical_path']}"
    context["keywords"] = ", ".join(site["seo"]["keywords"])
    context["phone_href"] = site["contact"]["phone"].replace(" ", "")
    context["json_ld"] = serialize_json_ld(site, context["structured_data"])
    return context


def home(request):
    tenant = current_tenant(request)
    content = tenant.site_content
    site = build_site_dict(tenant)
    default_hero = "https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=1600&q=80"
    return render(
        request,
        "pages/home.html",
        base_context(
            request,
            page_key="home",
            active_nav="home",
            canonical_path="/",
            preload_image=content.hero_image_url or default_hero,
            hero_image=content.hero_image_url or default_hero,
            economic_indicators=EconomicIndicator.objects.all(),
            onboarding_steps=content.onboarding_steps,
            services=published_services(tenant)[:4],
            testimonials=Testimonial.objects.for_tenant(tenant).filter(is_published=True)
            if tenant.testimonials_enabled
            else [],
            structured_data=breadcrumb_schema(site, [{"name": "Inicio", "path": "/"}]),
        ),
    )


def about(request):
    tenant = current_tenant(request)
    content = tenant.site_content
    site = build_site_dict(tenant)
    return render(
        request,
        "pages/about.html",
        base_context(
            request,
            page_key="about",
            active_nav="about",
            canonical_path="/about",
            structured_data=breadcrumb_schema(
                site,
                [
                    {"name": "Inicio", "path": "/"},
                    {"name": "Sobre mi", "path": "/about"},
                ],
            ),
            onboarding_steps=content.onboarding_steps,
        ),
    )


def services(request):
    tenant = current_tenant(request)
    site = build_site_dict(tenant)
    services_qs = published_services(tenant)
    return render(
        request,
        "pages/services.html",
        base_context(
            request,
            page_key="services",
            active_nav="services",
            canonical_path="/services",
            structured_data=[
                breadcrumb_schema(
                    site,
                    [
                        {"name": "Inicio", "path": "/"},
                        {"name": "Servicios", "path": "/services"},
                    ],
                ),
                *[service_schema(site, service) for service in services_qs],
            ],
            services=services_qs,
        ),
    )


def service_detail(request, slug):
    tenant = current_tenant(request)
    site = build_site_dict(tenant)
    service = published_services(tenant).filter(slug=slug).first()
    if not service:
        raise Http404("Servicio no encontrado")

    faqs = published_faqs(tenant) if tenant.faq_enabled else []
    return render(
        request,
        "pages/service_detail.html",
        base_context(
            request,
            page_key=f"service:{slug}",
            active_nav="services",
            canonical_path=f"/services/{slug}",
            page_title=f"{service.title} | {site['branding']['name']}",
            page_description=service.seo_description or service.subtitle or service.summary,
            structured_data=[
                breadcrumb_schema(
                    site,
                    [
                        {"name": "Inicio", "path": "/"},
                        {"name": "Servicios", "path": "/services"},
                        {"name": service.title, "path": f"/services/{slug}"},
                    ],
                ),
                service_schema(site, service),
                faq_page_schema(faqs),
            ],
            service=service,
            services=published_services(tenant),
            service_faqs=faqs,
            service_whatsapp_url=whatsapp_url(site, f"Hola, quiero agendar una consultoria sobre {service.title}."),
        ),
    )


def contact(request):
    tenant = current_tenant(request)
    site = build_site_dict(tenant)
    return render(
        request,
        "pages/contact.html",
        base_context(
            request,
            page_key="contact",
            active_nav="contact",
            canonical_path="/contact",
            lead_form=LeadForm(),  # cambios fase 2
            structured_data=breadcrumb_schema(
                site,
                [
                    {"name": "Inicio", "path": "/"},
                    {"name": "Contacto", "path": "/contact"},
                ],
            ),
        ),
    )


@require_POST  # cambios fase 2
@feature_required("lead_capture_enabled")  # cambios fase 2
def submit_lead(request):  # cambios fase 2
    tenant = current_tenant(request)  # cambios fase 2
    form = LeadForm(request.POST)  # cambios fase 2
    if form.is_valid():  # cambios fase 2
        lead = form.save(commit=False)  # cambios fase 2
        lead.tenant = tenant  # cambios fase 2
        lead.consent = True  # cambios fase 2
        lead.save()  # cambios fase 2
        return redirect(f"{request.META.get('HTTP_REFERER', '/contact')}?lead=sent")  # cambios fase 2
    return render(  # cambios fase 2
        request,  # cambios fase 2
        "pages/contact.html",  # cambios fase 2
        base_context(request, page_key="contact", active_nav="contact", canonical_path="/contact", lead_form=form),  # cambios fase 2
        status=400,  # cambios fase 2
    )  # cambios fase 2


def legal_page(request, page_key):
    tenant = current_tenant(request)
    site = build_site_dict(tenant)
    pages = {
        "privacidad": {
            "template": "legal/privacy.html",
            "title": f"Politica de privacidad | {site['branding']['name']}",
            "description": f"Politica de privacidad de {site['branding']['name']} conforme a la legislacion colombiana vigente.",
            "heading": "Politica de privacidad",
            "breadcrumb": "Politica de privacidad",
        },
        "terminos": {
            "template": "legal/terms.html",
            "title": f"Terminos y condiciones de uso | {site['branding']['name']}",
            "description": f"Terminos y condiciones de uso del sitio web de {site['branding']['name']}.",
            "heading": "Terminos y condiciones de uso",
            "breadcrumb": "Terminos y condiciones",
        },
        "tratamiento-datos": {
            "template": "legal/data_processing.html",
            "title": f"Politica de tratamiento de datos personales | {site['branding']['name']}",
            "description": f"Politica de tratamiento de datos personales de {site['branding']['name']} conforme a la Ley 1581 de 2012.",
            "heading": "Politica de tratamiento de datos personales",
            "breadcrumb": "Tratamiento de datos",
        },
        "cookies": {
            "template": "legal/cookies.html",
            "title": f"Politica de cookies | {site['branding']['name']}",
            "description": f"Politica de cookies de {site['branding']['name']} conforme a la legislacion colombiana vigente.",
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
            request,
            page_key=page_key,
            active_nav="none",
            canonical_path=f"/{page_key}",
            page_title=page["title"],
            page_description=page["description"],
            legal_heading=page["heading"],
            legal_last_updated=tenant.site_content.legal_last_updated,
            structured_data=breadcrumb_schema(
                site,
                [
                    {"name": "Inicio", "path": "/"},
                    {"name": page["breadcrumb"], "path": f"/{page_key}"},
                ],
            ),
        ),
    )


def sitemap_xml(request):  # cambios fase 2
    tenant = current_tenant(request)  # cambios fase 2
    site = build_site_dict(tenant)  # cambios fase 2
    paths = ["/", "/about", "/services", "/contact", "/privacidad", "/terminos", "/tratamiento-datos", "/cookies"]  # cambios fase 2
    paths.extend(f"/services/{service.slug}" for service in published_services(tenant))  # cambios fase 2
    body = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']  # cambios fase 2
    body.extend(f"<url><loc>{site['seo']['canonical']}{path}</loc></url>" for path in paths)  # cambios fase 2
    body.append("</urlset>")  # cambios fase 2
    return HttpResponse("\n".join(body), content_type="application/xml")  # cambios fase 2


def robots_txt(request):  # cambios fase 2
    tenant = current_tenant(request)  # cambios fase 2
    site = build_site_dict(tenant)  # cambios fase 2
    if not tenant.is_published:  # cambios fase 2
        lines = ["User-agent: *", "Disallow: /"]  # cambios fase 2
    else:  # cambios fase 2
        lines = ["User-agent: *", "Allow: /", f"Sitemap: {site['seo']['canonical']}/sitemap.xml"]  # cambios fase 2
    if tenant.seo_settings.robots_extra:  # cambios fase 2
        lines.append(tenant.seo_settings.robots_extra)  # cambios fase 2
    return HttpResponse("\n".join(lines), content_type="text/plain")  # cambios fase 2


def caddy_ask(request):  # cambios fase 2
    host = normalize_host(request.GET.get("domain", ""))  # cambios fase 2
    allowed = Domain.objects.filter(host=host, tenant__is_active=True, is_verified=True).exists()  # cambios fase 2
    status = 200 if allowed else 404  # cambios fase 2
    return HttpResponse("ok" if allowed else "not found", status=status, content_type="text/plain")  # cambios fase 2

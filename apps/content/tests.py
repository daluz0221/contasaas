from django.test import TestCase, override_settings
from django.urls import reverse

from apps.tenants.models import Domain, SeoSettings, SiteContent, Tenant, ThemeSettings

from .models import EconomicIndicator, Service
from .seed import seed_contaluz


def create_tenant(slug, host, service_slug):
    tenant = Tenant.objects.create(name=slug.title(), slug=slug, is_active=True, is_published=True)
    Domain.objects.create(tenant=tenant, host=host, is_primary=True, is_verified=True, ssl_status=Domain.SSL_ACTIVE)
    ThemeSettings.objects.create(tenant=tenant, primary_color="#111111", secondary_color="#222222")
    SiteContent.objects.create(
        tenant=tenant,
        commercial_name=slug.title(),
        legal_name=f"{slug.title()} SAS",
        professional_name="Persona Demo",
        professional_title="Contador Publico",
        professional_license="T.P. 0000-T",
        years_of_experience=5,
        city="Medellin",
        address_line="Medellin, Antioquia",
        whatsapp="573001112233",
        whatsapp_message="Hola",
        email=f"hola@{host}",
        phone="+57 300 111 2233",
        working_hours="Lunes a viernes",
        hero_title=f"Hero {slug}",
        hero_subtitle=f"Subtitulo {slug}",
        hero_cta_label="Contactar",
        about_body=f"Acerca de {slug}",
        sectors=["Pymes"],
        onboarding_steps=[{"number": "01", "title": "Diagnostico", "badge": "Inicio", "description": "Demo"}],
        legal_last_updated="Junio de 2026",
    )
    SeoSettings.objects.create(
        tenant=tenant,
        default_title=f"{slug.title()} | SEO",
        default_description=f"Descripcion {slug}",
        default_og_image="https://example.com/og.jpg",
        keywords=["contador"],
    )
    Service.objects.create(
        tenant=tenant,
        slug=service_slug,
        title=f"Servicio {slug}",
        short_title=slug,
        summary=f"Resumen {slug}",
        description=f"Descripcion servicio {slug}",
        subtitle=f"Subtitulo servicio {slug}",
        audience="Pyme",
        filters=["pyme"],
    )
    return tenant


@override_settings(ALLOWED_HOSTS=["testserver", "contaluz.test", "tenant-a.test", "tenant-b.test"])
class PublicPageSmokeTests(TestCase):
    def setUp(self):
        seed_contaluz(hosts=["testserver", "contaluz.test"])

    def test_home_page_renders(self):
        response = self.client.get(reverse("content:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Contaluz")

    def test_services_page_renders(self):
        response = self.client.get(reverse("content:services"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Servicios")

    def test_unknown_service_returns_404(self):
        response = self.client.get(reverse("content:service_detail", kwargs={"slug": "no-existe"}))

        self.assertEqual(response.status_code, 404)

    def test_service_detail_is_scoped_to_request_tenant(self):
        create_tenant("tenant-a", "tenant-a.test", "servicio-a")
        create_tenant("tenant-b", "tenant-b.test", "servicio-b")

        response = self.client.get(
            reverse("content:service_detail", kwargs={"slug": "servicio-b"}),
            HTTP_HOST="tenant-a.test",
        )

        self.assertEqual(response.status_code, 404)

    def test_canonical_uses_tenant_primary_domain(self):
        create_tenant("tenant-a", "tenant-a.test", "servicio-a")

        response = self.client.get(reverse("content:home"), HTTP_HOST="tenant-a.test")

        self.assertContains(response, 'rel="canonical" href="https://tenant-a.test/"')

    def test_unknown_host_returns_404(self):
        response = self.client.get(reverse("content:home"), HTTP_HOST="tenant-b.test")

        self.assertEqual(response.status_code, 404)

    def test_unpublished_tenant_is_noindex(self):
        tenant = create_tenant("tenant-a", "tenant-a.test", "servicio-a")
        tenant.is_published = False
        tenant.save()
        EconomicIndicator.objects.get_or_create(key="uvt", defaults={"label": "UVT", "value": "$1"})

        response = self.client.get(reverse("content:home"), HTTP_HOST="tenant-a.test")

        self.assertContains(response, 'name="robots" content="noindex, nofollow"')

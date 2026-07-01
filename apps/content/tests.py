from pathlib import Path  # cambios fase 2
from tempfile import TemporaryDirectory  # cambios fase 2

from django.core import mail  # cambios fase 2
from django.core.management import call_command  # cambios fase 2
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone  # cambio fase 4

from apps.tenants.models import Domain, SeoSettings, SiteContent, Tenant, ThemeSettings
from apps.tenants.services import clone_tenant as clone_tenant_service  # cambios fase 2

from .models import EconomicIndicator, Lead, Post, Service  # cambio fase 4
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


@override_settings(ALLOWED_HOSTS=["testserver", "contaluz.test", "tenant-a.test", "www.tenant-a.test", "tenant-b.test"])  # cambios fase 2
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

    def test_lead_form_persists_before_notification(self):  # cambios fase 2
        create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambios fase 2
        response = self.client.post(  # cambios fase 2
            reverse("content:submit_lead"),  # cambios fase 2
            {"name": "Ana", "email": "ana@example.com", "phone": "300", "message": "Necesito ayuda", "consent": "on"},  # cambios fase 2
            HTTP_HOST="tenant-a.test",  # cambios fase 2
        )  # cambios fase 2

        self.assertEqual(response.status_code, 302)  # cambios fase 2
        self.assertEqual(Lead.objects.for_tenant(Tenant.objects.get(slug="tenant-a")).count(), 1)  # cambios fase 2

    def test_lead_feature_disabled_returns_404(self):  # cambios fase 2
        tenant = create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambios fase 2
        tenant.lead_capture_enabled = False  # cambios fase 2
        tenant.save(update_fields=["lead_capture_enabled"])  # cambios fase 2
        response = self.client.post(  # cambios fase 2
            reverse("content:submit_lead"),  # cambios fase 2
            {"name": "Ana", "message": "Necesito ayuda", "consent": "on"},  # cambios fase 2
            HTTP_HOST="tenant-a.test",  # cambios fase 2
        )  # cambios fase 2

        self.assertEqual(response.status_code, 404)  # cambios fase 2

    def test_sitemap_is_scoped_to_current_tenant(self):  # cambios fase 2
        create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambios fase 2
        create_tenant("tenant-b", "tenant-b.test", "servicio-b")  # cambios fase 2
        response = self.client.get(reverse("content:sitemap"), HTTP_HOST="tenant-a.test")  # cambios fase 2

        self.assertContains(response, "https://tenant-a.test/services/servicio-a")  # cambios fase 2
        self.assertNotContains(response, "servicio-b")  # cambios fase 2

    def test_robots_disallows_unpublished_tenant(self):  # cambios fase 2
        tenant = create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambios fase 2
        tenant.is_published = False  # cambios fase 2
        tenant.save(update_fields=["is_published"])  # cambios fase 2
        response = self.client.get(reverse("content:robots"), HTTP_HOST="tenant-a.test")  # cambios fase 2

        self.assertContains(response, "Disallow: /")  # cambios fase 2

    def test_secondary_domain_redirects_to_primary(self):  # cambios fase 2
        tenant = create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambios fase 2
        Domain.objects.create(tenant=tenant, host="www.tenant-a.test", is_primary=False, is_verified=True)  # cambios fase 2
        response = self.client.get(reverse("content:home"), HTTP_HOST="www.tenant-a.test")  # cambios fase 2

        self.assertEqual(response.status_code, 301)  # cambios fase 2
        self.assertEqual(response["Location"], "http://tenant-a.test/")  # cambios fase 2

    def test_caddy_ask_allows_verified_domain(self):  # cambios fase 2
        create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambios fase 2
        response = self.client.get(reverse("content:caddy_ask"), {"domain": "tenant-a.test"})  # cambios fase 2

        self.assertEqual(response.status_code, 200)  # cambios fase 2

    def test_clone_tenant_does_not_copy_leads_or_domains(self):  # cambios fase 2
        source = Tenant.objects.get(slug="contaluz")  # cambios fase 2
        Lead.objects.create(tenant=source, name="Lead fuente", message="No copiar", consent=True)  # cambios fase 2
        cloned = clone_tenant_service(source, "Cliente Nuevo", provisional_host="cliente.test")  # cambios fase 2

        self.assertEqual(Lead.objects.for_tenant(cloned).count(), 0)  # cambios fase 2
        self.assertEqual(cloned.domains.count(), 1)  # cambios fase 2
        self.assertTrue(Service.objects.for_tenant(cloned).exists())  # cambios fase 2

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", DEFAULT_FROM_EMAIL="test@example.com")  # cambios fase 2
    def test_notify_new_leads_marks_lead_as_notified(self):  # cambios fase 2
        tenant = create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambios fase 2
        lead = Lead.objects.create(tenant=tenant, name="Ana", email="ana@example.com", message="Hola", consent=True)  # cambios fase 2
        call_command("notify_new_leads")  # cambios fase 2
        lead.refresh_from_db()  # cambios fase 2

        self.assertEqual(lead.status, Lead.STATUS_NOTIFIED)  # cambios fase 2
        self.assertEqual(len(mail.outbox), 1)  # cambios fase 2

    def test_export_tenant_writes_manifest(self):  # cambios fase 2
        create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambios fase 2
        with TemporaryDirectory() as output:  # cambios fase 2
            call_command("export_tenant", "tenant-a", "--output", output)  # cambios fase 2
            manifest = Path(output) / "tenant-a" / "manifest.json"  # cambios fase 2

            with open(manifest, encoding="utf-8") as file:  # cambios fase 2
                self.assertIn('"tenant": "tenant-a"', file.read())  # cambios fase 2

    def test_blog_returns_404_when_flag_is_off(self):  # cambio fase 4
        create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambio fase 4
        response = self.client.get(reverse("content:blog_index"), HTTP_HOST="tenant-a.test")  # cambio fase 4

        self.assertEqual(response.status_code, 404)  # cambio fase 4

    def test_blog_is_scoped_to_current_tenant(self):  # cambio fase 4
        tenant_a = create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambio fase 4
        tenant_b = create_tenant("tenant-b", "tenant-b.test", "servicio-b")  # cambio fase 4
        tenant_a.blog_enabled = True  # cambio fase 4
        tenant_b.blog_enabled = True  # cambio fase 4
        tenant_a.save(update_fields=["blog_enabled"])  # cambio fase 4
        tenant_b.save(update_fields=["blog_enabled"])  # cambio fase 4
        Post.objects.create(tenant=tenant_a, slug="post-a", title="Post A", excerpt="A", body="A", status=Post.STATUS_PUBLISHED, published_at=timezone.now())  # cambio fase 4
        Post.objects.create(tenant=tenant_b, slug="post-b", title="Post B", excerpt="B", body="B", status=Post.STATUS_PUBLISHED, published_at=timezone.now())  # cambio fase 4
        response = self.client.get(reverse("content:blog_index"), HTTP_HOST="tenant-a.test")  # cambio fase 4

        self.assertContains(response, "Post A")  # cambio fase 4
        self.assertNotContains(response, "Post B")  # cambio fase 4

    def test_blog_detail_excludes_drafts_and_other_tenants(self):  # cambio fase 4
        tenant_a = create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambio fase 4
        tenant_a.blog_enabled = True  # cambio fase 4
        tenant_a.save(update_fields=["blog_enabled"])  # cambio fase 4
        Post.objects.create(tenant=tenant_a, slug="draft", title="Draft", body="Borrador", status=Post.STATUS_DRAFT)  # cambio fase 4
        response = self.client.get(reverse("content:blog_detail", kwargs={"slug": "draft"}), HTTP_HOST="tenant-a.test")  # cambio fase 4

        self.assertEqual(response.status_code, 404)  # cambio fase 4

    def test_sitemap_includes_only_published_blog_posts(self):  # cambio fase 4
        tenant = create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambio fase 4
        tenant.blog_enabled = True  # cambio fase 4
        tenant.save(update_fields=["blog_enabled"])  # cambio fase 4
        Post.objects.create(tenant=tenant, slug="publicado", title="Publicado", body="Body", status=Post.STATUS_PUBLISHED, published_at=timezone.now())  # cambio fase 4
        Post.objects.create(tenant=tenant, slug="borrador", title="Borrador", body="Body", status=Post.STATUS_DRAFT)  # cambio fase 4
        response = self.client.get(reverse("content:sitemap"), HTTP_HOST="tenant-a.test")  # cambio fase 4

        self.assertContains(response, "https://tenant-a.test/blog/publicado")  # cambio fase 4
        self.assertNotContains(response, "borrador")  # cambio fase 4

    def test_export_tenant_includes_blog_posts(self):  # cambio fase 4
        tenant = create_tenant("tenant-a", "tenant-a.test", "servicio-a")  # cambio fase 4
        Post.objects.create(tenant=tenant, slug="exportable", title="Exportable", body="Body")  # cambio fase 4
        with TemporaryDirectory() as output:  # cambio fase 4
            call_command("export_tenant", "tenant-a", "--output", output)  # cambio fase 4
            data_path = Path(output) / "tenant-a" / "data.json"  # cambio fase 4

            with open(data_path, encoding="utf-8") as file:  # cambio fase 4
                self.assertIn("exportable", file.read())  # cambio fase 4

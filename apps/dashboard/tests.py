from datetime import timedelta  # cambio fase 4

from django.contrib.auth import get_user_model  # cambio fase 3
from django.test import TestCase, override_settings  # cambio fase 3
from django.urls import reverse  # cambio fase 3
from django.utils import timezone  # cambio fase 4

from apps.content.models import AuditLog, Lead, Post, Service  # cambio fase 4
from apps.tenants.models import Domain, SeoSettings, SiteContent, Tenant, ThemeSettings  # cambio fase 3


def create_dashboard_tenant(slug, host):  # cambio fase 3
    tenant = Tenant.objects.create(name=slug.title(), slug=slug, is_active=True, is_published=True)  # cambio fase 3
    Domain.objects.create(tenant=tenant, host=host, is_primary=True, is_verified=True)  # cambio fase 3
    ThemeSettings.objects.create(tenant=tenant)  # cambio fase 3
    SiteContent.objects.create(  # cambio fase 3
        tenant=tenant,  # cambio fase 3
        commercial_name=slug.title(),  # cambio fase 3
        legal_name=f"{slug.title()} SAS",  # cambio fase 3
        professional_name="Cliente Demo",  # cambio fase 3
        hero_title="Hero",  # cambio fase 3
        hero_subtitle="Subtitulo",  # cambio fase 3
    )  # cambio fase 3
    SeoSettings.objects.create(tenant=tenant, default_title="Titulo", default_description="Descripcion")  # cambio fase 3
    return tenant  # cambio fase 3


@override_settings(ALLOWED_HOSTS=["tenant-a.test", "tenant-b.test"])  # cambio fase 3
class DashboardAccessTests(TestCase):  # cambio fase 3
    def setUp(self):  # cambio fase 3
        self.tenant_a = create_dashboard_tenant("tenant-a", "tenant-a.test")  # cambio fase 3
        self.tenant_b = create_dashboard_tenant("tenant-b", "tenant-b.test")  # cambio fase 3
        self.user = get_user_model().objects.create_user("cliente@tenant-a.test", "password", tenant=self.tenant_a)  # cambio fase 3
        self.client.force_login(self.user)  # cambio fase 3

    def test_client_can_open_own_dashboard(self):  # cambio fase 3
        response = self.client.get(reverse("dashboard:overview"), HTTP_HOST="tenant-a.test")  # cambio fase 3

        self.assertEqual(response.status_code, 200)  # cambio fase 3
        self.assertContains(response, "Resumen del sitio")  # cambio fase 3

    def test_client_cannot_open_other_tenant_dashboard(self):  # cambio fase 3
        response = self.client.get(reverse("dashboard:overview"), HTTP_HOST="tenant-b.test")  # cambio fase 3

        self.assertEqual(response.status_code, 404)  # cambio fase 3

    def test_service_save_creates_audit_log(self):  # cambio fase 3
        response = self.client.post(  # cambio fase 3
            reverse("dashboard:service_create"),  # cambio fase 3
            {  # cambio fase 3
                "title": "Renta",  # cambio fase 3
                "slug": "renta",  # cambio fase 3
                "short_title": "Renta",  # cambio fase 3
                "summary": "Declaracion de renta",  # cambio fase 3
                "description": "Servicio",  # cambio fase 3
                "subtitle": "Subtitulo",  # cambio fase 3
                "audience": "Persona",  # cambio fase 3
                "order": "1",  # cambio fase 3
                "is_published": "on",  # cambio fase 3
            },  # cambio fase 3
            HTTP_HOST="tenant-a.test",  # cambio fase 3
        )  # cambio fase 3

        self.assertEqual(response.status_code, 302)  # cambio fase 3
        self.assertTrue(Service.objects.for_tenant(self.tenant_a).filter(slug="renta").exists())  # cambio fase 3
        self.assertTrue(AuditLog.objects.for_tenant(self.tenant_a).filter(action="save_service").exists())  # cambio fase 3

    def test_leads_are_tenant_scoped(self):  # cambio fase 3
        Lead.objects.create(tenant=self.tenant_a, name="Ana", message="A", consent=True)  # cambio fase 3
        Lead.objects.create(tenant=self.tenant_b, name="Beto", message="B", consent=True)  # cambio fase 3
        response = self.client.get(reverse("dashboard:leads"), HTTP_HOST="tenant-a.test")  # cambio fase 3

        self.assertContains(response, "Ana")  # cambio fase 3
        self.assertNotContains(response, "Beto")  # cambio fase 3

    def test_mark_lead_managed_logs_action(self):  # cambio fase 3
        lead = Lead.objects.create(tenant=self.tenant_a, name="Ana", message="A", consent=True)  # cambio fase 3
        response = self.client.post(reverse("dashboard:lead_managed", kwargs={"pk": lead.pk}), HTTP_HOST="tenant-a.test")  # cambio fase 3
        lead.refresh_from_db()  # cambio fase 3

        self.assertEqual(response.status_code, 302)  # cambio fase 3
        self.assertEqual(lead.status, Lead.STATUS_MANAGED)  # cambio fase 3
        self.assertTrue(AuditLog.objects.for_tenant(self.tenant_a).filter(action="mark_lead_managed").exists())  # cambio fase 3

    def test_overview_filters_metrics_by_date_range(self):  # cambio fase 4
        old_lead = Lead.objects.create(tenant=self.tenant_a, name="Viejo", message="A", consent=True)  # cambio fase 4
        Lead.objects.create(tenant=self.tenant_a, name="Nuevo", message="B", consent=True)  # cambio fase 4
        old_lead.created_at = timezone.now() - timedelta(days=60)  # cambio fase 4
        old_lead.save(update_fields=["created_at"])  # cambio fase 4
        today = timezone.localdate().strftime("%Y-%m-%d")  # cambio fase 4
        response = self.client.get(reverse("dashboard:overview"), {"start": today, "end": today}, HTTP_HOST="tenant-a.test")  # cambio fase 4

        self.assertContains(response, "Leads en rango")  # cambio fase 4
        self.assertContains(response, ">1</p>")  # cambio fase 4

    def test_dashboard_blog_requires_flag(self):  # cambio fase 4
        response = self.client.get(reverse("dashboard:posts"), HTTP_HOST="tenant-a.test")  # cambio fase 4

        self.assertEqual(response.status_code, 404)  # cambio fase 4

    def test_dashboard_blog_save_creates_audit_log(self):  # cambio fase 4
        self.tenant_a.blog_enabled = True  # cambio fase 4
        self.tenant_a.save(update_fields=["blog_enabled"])  # cambio fase 4
        response = self.client.post(  # cambio fase 4
            reverse("dashboard:post_create"),  # cambio fase 4
            {  # cambio fase 4
                "title": "Articulo",  # cambio fase 4
                "slug": "articulo",  # cambio fase 4
                "excerpt": "Extracto",  # cambio fase 4
                "body": "Contenido",  # cambio fase 4
                "cover_url": "",  # cambio fase 4
                "category": "Tributario",  # cambio fase 4
                "published_at": "",  # cambio fase 4
                "status": Post.STATUS_PUBLISHED,  # cambio fase 4
                "seo_title": "",  # cambio fase 4
                "seo_description": "",  # cambio fase 4
            },  # cambio fase 4
            HTTP_HOST="tenant-a.test",  # cambio fase 4
        )  # cambio fase 4

        self.assertEqual(response.status_code, 302)  # cambio fase 4
        self.assertTrue(Post.objects.for_tenant(self.tenant_a).filter(slug="articulo").exists())  # cambio fase 4
        self.assertTrue(AuditLog.objects.for_tenant(self.tenant_a).filter(action="save_post").exists())  # cambio fase 4

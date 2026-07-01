import json  # cambios fase 2
from pathlib import Path  # cambios fase 2

from django.core import serializers  # cambios fase 2
from django.core.management.base import BaseCommand, CommandError  # cambios fase 2

from apps.content.models import FAQ, Lead, Post, Service, Testimonial  # cambio fase 4
from apps.tenants.models import Domain, PageSeo, SeoSettings, SiteContent, Tenant, ThemeSettings  # cambios fase 2


class Command(BaseCommand):  # cambios fase 2
    help = "Exporta datos logicos de un tenant para backup granular."  # cambios fase 2

    def add_arguments(self, parser):  # cambios fase 2
        parser.add_argument("tenant_slug")  # cambios fase 2
        parser.add_argument("--output", default="exports")  # cambios fase 2

    def handle(self, *args, **options):  # cambios fase 2
        tenant = Tenant.objects.filter(slug=options["tenant_slug"]).first()  # cambios fase 2
        if tenant is None:  # cambios fase 2
            raise CommandError("Tenant no encontrado.")  # cambios fase 2
        output_dir = Path(options["output"]) / tenant.slug  # cambios fase 2
        output_dir.mkdir(parents=True, exist_ok=True)  # cambios fase 2
        objects = collect_tenant_objects(tenant)  # cambios fase 2
        data_path = output_dir / "data.json"  # cambios fase 2
        data_path.write_text(serializers.serialize("json", objects, indent=2), encoding="utf-8")  # cambios fase 2
        manifest_path = output_dir / "manifest.json"  # cambios fase 2
        manifest_path.write_text(json.dumps(build_manifest(tenant, objects), indent=2, ensure_ascii=False), encoding="utf-8")  # cambios fase 2
        self.stdout.write(self.style.SUCCESS(f"Export generado en {output_dir}"))  # cambios fase 2


def collect_tenant_objects(tenant):  # cambios fase 2
    objects = [tenant]  # cambios fase 2
    objects.extend(Domain.objects.for_tenant(tenant))  # cambios fase 2
    objects.extend(ThemeSettings.objects.filter(tenant=tenant))  # cambios fase 2
    objects.extend(SiteContent.objects.filter(tenant=tenant))  # cambios fase 2
    objects.extend(SeoSettings.objects.filter(tenant=tenant))  # cambios fase 2
    objects.extend(PageSeo.objects.for_tenant(tenant))  # cambios fase 2
    objects.extend(Service.objects.for_tenant(tenant))  # cambios fase 2
    objects.extend(Post.objects.for_tenant(tenant))  # cambio fase 4
    objects.extend(FAQ.objects.for_tenant(tenant))  # cambios fase 2
    objects.extend(Testimonial.objects.for_tenant(tenant))  # cambios fase 2
    objects.extend(Lead.objects.for_tenant(tenant))  # cambios fase 2
    return objects  # cambios fase 2


def build_manifest(tenant, objects):  # cambios fase 2
    return {  # cambios fase 2
        "tenant": tenant.slug,  # cambios fase 2
        "object_count": len(objects),  # cambios fase 2
        "media_prefix": f"tenant_{tenant.pk}/",  # cambios fase 2
        "notes": "Complementar con versionado/restauracion de S3 en produccion.",  # cambios fase 2
    }  # cambios fase 2

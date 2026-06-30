from django.core.management.base import BaseCommand, CommandError  # cambios fase 2

from apps.tenants.models import Tenant  # cambios fase 2
from apps.tenants.services import clone_tenant  # cambios fase 2


class Command(BaseCommand):  # cambios fase 2
    help = "Clona un tenant plantilla usando la allowlist de fase 2."  # cambios fase 2

    def add_arguments(self, parser):  # cambios fase 2
        parser.add_argument("source_slug")  # cambios fase 2
        parser.add_argument("name")  # cambios fase 2
        parser.add_argument("--owner-email", dest="owner_email")  # cambios fase 2
        parser.add_argument("--host", dest="provisional_host")  # cambios fase 2

    def handle(self, *args, **options):  # cambios fase 2
        source = Tenant.objects.filter(slug=options["source_slug"], is_template=True).first()  # cambios fase 2
        if source is None:  # cambios fase 2
            raise CommandError("Tenant plantilla no encontrado.")  # cambios fase 2
        tenant = clone_tenant(  # cambios fase 2
            source,  # cambios fase 2
            options["name"],  # cambios fase 2
            owner_email=options["owner_email"],  # cambios fase 2
            provisional_host=options["provisional_host"],  # cambios fase 2
        )  # cambios fase 2
        self.stdout.write(self.style.SUCCESS(f"Tenant creado: {tenant.name} ({tenant.slug})"))  # cambios fase 2

from django.core.management.base import BaseCommand

from apps.content.seed import seed_contaluz


class Command(BaseCommand):
    help = "Crea o actualiza el tenant inicial Contaluz con datos migrados."

    def add_arguments(self, parser):
        parser.add_argument(
            "--host",
            action="append",
            dest="hosts",
            help="Dominio a asociar al tenant. Puede repetirse.",
        )

    def handle(self, *args, **options):
        tenant = seed_contaluz(hosts=options["hosts"])
        self.stdout.write(self.style.SUCCESS(f"Tenant sembrado: {tenant.name} ({tenant.slug})"))

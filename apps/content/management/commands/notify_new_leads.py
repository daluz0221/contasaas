from django.conf import settings  # cambios fase 2
from django.core.mail import send_mail  # cambios fase 2
from django.core.management.base import BaseCommand  # cambios fase 2
from django.utils import timezone  # cambios fase 2

from apps.content.models import Lead  # cambios fase 2


class Command(BaseCommand):  # cambios fase 2
    help = "Notifica leads pendientes sin depender del request del formulario."  # cambios fase 2

    def add_arguments(self, parser):  # cambios fase 2
        parser.add_argument("--limit", type=int, default=50)  # cambios fase 2

    def handle(self, *args, **options):  # cambios fase 2
        leads = Lead.objects.select_related("tenant__site_content").filter(status__in=[Lead.STATUS_NEW, Lead.STATUS_FAILED])[: options["limit"]]  # cambios fase 2
        sent = 0  # cambios fase 2
        for lead in leads:  # cambios fase 2
            recipient = lead.tenant.site_content.email  # cambios fase 2
            try:  # cambios fase 2
                send_mail(  # cambios fase 2
                    subject=f"Nuevo lead de {lead.tenant.name}",  # cambios fase 2
                    message=build_message(lead),  # cambios fase 2
                    from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),  # cambios fase 2
                    recipient_list=[recipient],  # cambios fase 2
                    fail_silently=False,  # cambios fase 2
                )  # cambios fase 2
            except Exception as exc:  # cambios fase 2
                lead.status = Lead.STATUS_FAILED  # cambios fase 2
                lead.notification_error = str(exc)  # cambios fase 2
                lead.save(update_fields=["status", "notification_error", "updated_at"])  # cambios fase 2
            else:  # cambios fase 2
                lead.status = Lead.STATUS_NOTIFIED  # cambios fase 2
                lead.notified_at = timezone.now()  # cambios fase 2
                lead.notification_error = ""  # cambios fase 2
                lead.save(update_fields=["status", "notified_at", "notification_error", "updated_at"])  # cambios fase 2
                sent += 1  # cambios fase 2
        self.stdout.write(self.style.SUCCESS(f"Leads notificados: {sent}"))  # cambios fase 2


def build_message(lead):  # cambios fase 2
    return "\n".join(  # cambios fase 2
        [  # cambios fase 2
            f"Nombre: {lead.name}",  # cambios fase 2
            f"Email: {lead.email}",  # cambios fase 2
            f"Telefono: {lead.phone}",  # cambios fase 2
            f"Mensaje: {lead.message}",  # cambios fase 2
        ]  # cambios fase 2
    )  # cambios fase 2

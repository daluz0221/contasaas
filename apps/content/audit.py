from .models import AuditLog  # cambio fase 3


def log_action(actor, action, instance):  # cambio fase 3
    tenant = getattr(instance, "tenant", None)  # cambio fase 3
    if tenant is None:  # cambio fase 3
        tenant = getattr(instance, "tenant_id", None)  # cambio fase 3
    if tenant is None:  # cambio fase 3
        return None  # cambio fase 3
    return AuditLog.objects.create(  # cambio fase 3
        tenant=instance.tenant,  # cambio fase 3
        actor=actor if getattr(actor, "is_authenticated", False) else None,  # cambio fase 3
        action=action,  # cambio fase 3
        entity=instance.__class__.__name__,  # cambio fase 3
        entity_id=str(instance.pk or ""),  # cambio fase 3
    )  # cambio fase 3

from django.contrib import admin

from .models import FAQ, AuditLog, EconomicIndicator, Lead, Post, Service, Testimonial  # cambio fase 4


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "tenant", "slug", "order", "is_published")
    list_filter = ("tenant", "is_published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "summary", "tenant__name")


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "tenant", "order", "is_published")
    list_filter = ("tenant", "is_published")
    search_fields = ("question", "answer", "tenant__name")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("author", "tenant", "role", "order", "is_published")
    list_filter = ("tenant", "is_published")
    search_fields = ("author", "role", "quote", "tenant__name")


@admin.register(Lead)  # cambios fase 2
class LeadAdmin(admin.ModelAdmin):  # cambios fase 2
    list_display = ("name", "tenant", "email", "phone", "status", "created_at")  # cambios fase 2
    list_filter = ("tenant", "status", "consent")  # cambios fase 2
    readonly_fields = ("created_at", "updated_at", "notified_at", "notification_error")  # cambios fase 2
    search_fields = ("name", "email", "phone", "message", "tenant__name")  # cambios fase 2


@admin.register(AuditLog)  # cambio fase 3
class AuditLogAdmin(admin.ModelAdmin):  # cambio fase 3
    list_display = ("action", "entity", "entity_id", "tenant", "actor", "created_at")  # cambio fase 3
    list_filter = ("tenant", "action", "entity")  # cambio fase 3
    readonly_fields = ("tenant", "actor", "action", "entity", "entity_id", "created_at")  # cambio fase 3
    search_fields = ("action", "entity", "entity_id", "tenant__name", "actor__email")  # cambio fase 3


@admin.register(Post)  # cambio fase 4
class PostAdmin(admin.ModelAdmin):  # cambio fase 4
    list_display = ("title", "tenant", "status", "category", "published_at")  # cambio fase 4
    list_filter = ("tenant", "status", "category")  # cambio fase 4
    prepopulated_fields = {"slug": ("title",)}  # cambio fase 4
    search_fields = ("title", "excerpt", "body", "tenant__name")  # cambio fase 4


@admin.register(EconomicIndicator)
class EconomicIndicatorAdmin(admin.ModelAdmin):
    list_display = ("label", "key", "value", "validity", "order")
    prepopulated_fields = {"key": ("label",)}
    search_fields = ("label", "value", "source")

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Domain, PageSeo, SeoSettings, SiteContent, Tenant, ThemeSettings, User
from .services import clone_tenant  # cambios fase 2


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "owner",
        "is_active",
        "is_published",
        "is_template",
        "created_at",
    )
    list_filter = ("is_active", "is_published", "is_template", "blog_enabled", "faq_enabled")
    search_fields = ("name", "slug", "owner__email")
    prepopulated_fields = {"slug": ("name",)}
    actions = ("clone_template_tenant",)  # cambios fase 2

    @admin.action(description="Clonar tenant plantilla")  # cambios fase 2
    def clone_template_tenant(self, request, queryset):  # cambios fase 2
        created = 0  # cambios fase 2
        for tenant in queryset.filter(is_template=True):  # cambios fase 2
            clone_tenant(tenant, f"{tenant.name} copia")  # cambios fase 2
            created += 1  # cambios fase 2
        self.message_user(request, f"Tenants clonados: {created}")  # cambios fase 2


@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    list_display = ("host", "tenant", "is_primary", "is_verified", "ssl_status")
    list_filter = ("is_primary", "is_verified", "ssl_status")
    search_fields = ("host", "tenant__name", "tenant__slug")


@admin.register(ThemeSettings)
class ThemeSettingsAdmin(admin.ModelAdmin):
    list_display = ("tenant", "preset", "primary_color", "secondary_color")
    list_filter = ("preset",)
    search_fields = ("tenant__name", "tenant__slug")


@admin.register(SiteContent)
class SiteContentAdmin(admin.ModelAdmin):
    list_display = ("commercial_name", "tenant", "email", "phone")
    search_fields = ("commercial_name", "legal_name", "tenant__name", "email")


@admin.register(SeoSettings)
class SeoSettingsAdmin(admin.ModelAdmin):
    list_display = ("tenant", "default_title", "ga_id", "tag_manager_id")
    search_fields = ("tenant__name", "default_title")


@admin.register(PageSeo)
class PageSeoAdmin(admin.ModelAdmin):
    list_display = ("tenant", "page_key", "title", "noindex")
    list_filter = ("page_key", "noindex")
    search_fields = ("tenant__name", "page_key", "title")


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("email", "tenant", "is_staff", "is_active")
    list_filter = ("is_staff", "is_superuser", "is_active")
    ordering = ("email",)
    search_fields = ("email", "first_name", "last_name")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Datos personales", {"fields": ("first_name", "last_name", "tenant")}),
        (
            "Permisos",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Fechas importantes", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                    "tenant",
                    "is_staff",
                    "is_active",
                ),
            },
        ),
    )

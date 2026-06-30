from django.contrib import admin

from .models import FAQ, EconomicIndicator, Service, Testimonial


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


@admin.register(EconomicIndicator)
class EconomicIndicatorAdmin(admin.ModelAdmin):
    list_display = ("label", "key", "value", "validity", "order")
    prepopulated_fields = {"key": ("label",)}
    search_fields = ("label", "value", "source")

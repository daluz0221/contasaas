from django.db import models

from apps.tenants.models import TenantOwnedModel


class Service(TenantOwnedModel):
    slug = models.SlugField(max_length=180)
    title = models.CharField(max_length=180)
    short_title = models.CharField(max_length=80, blank=True)
    summary = models.CharField(max_length=240)
    description = models.TextField(blank=True)
    subtitle = models.TextField(blank=True)
    body = models.TextField(blank=True)
    image_url = models.URLField(blank=True)
    audience = models.CharField(max_length=120, blank=True)
    filters = models.JSONField(default=list, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    seo_title = models.CharField(max_length=180, blank=True)
    seo_description = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "slug"], name="unique_service_slug_per_tenant"),
        ]

    def __str__(self):
        return self.title


class FAQ(TenantOwnedModel):
    question = models.CharField(max_length=240)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "question"]

    def __str__(self):
        return self.question


class Testimonial(TenantOwnedModel):
    author = models.CharField(max_length=160)
    role = models.CharField(max_length=160, blank=True)
    quote = models.TextField()
    avatar_url = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "author"]

    def __str__(self):
        return self.author


class EconomicIndicator(models.Model):
    key = models.SlugField(max_length=80, unique=True)
    label = models.CharField(max_length=120)
    value = models.CharField(max_length=80)
    validity = models.CharField(max_length=120, blank=True)
    source = models.CharField(max_length=160, blank=True)
    order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "label"]

    def __str__(self):
        return self.label

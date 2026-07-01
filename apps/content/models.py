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


class Lead(TenantOwnedModel):  # cambios fase 2
    STATUS_NEW = "new"  # cambios fase 2
    STATUS_NOTIFIED = "notified"  # cambios fase 2
    STATUS_MANAGED = "managed"  # cambios fase 2
    STATUS_FAILED = "failed"  # cambios fase 2
    STATUS_CHOICES = [  # cambios fase 2
        (STATUS_NEW, "Nuevo"),  # cambios fase 2
        (STATUS_NOTIFIED, "Notificado"),  # cambios fase 2
        (STATUS_MANAGED, "Gestionado"),  # cambios fase 2
        (STATUS_FAILED, "Fallo de notificacion"),  # cambios fase 2
    ]  # cambios fase 2
    name = models.CharField(max_length=160)  # cambios fase 2
    email = models.EmailField(blank=True)  # cambios fase 2
    phone = models.CharField(max_length=40, blank=True)  # cambios fase 2
    message = models.TextField()  # cambios fase 2
    service_interest = models.CharField(max_length=180, blank=True)  # cambios fase 2
    consent = models.BooleanField(default=False)  # cambios fase 2
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)  # cambios fase 2
    notification_error = models.TextField(blank=True)  # cambios fase 2
    notified_at = models.DateTimeField(null=True, blank=True)  # cambios fase 2
    created_at = models.DateTimeField(auto_now_add=True)  # cambios fase 2
    updated_at = models.DateTimeField(auto_now=True)  # cambios fase 2

    class Meta:  # cambios fase 2
        ordering = ["-created_at"]  # cambios fase 2

    def __str__(self):  # cambios fase 2
        return f"{self.name} / {self.tenant}"  # cambios fase 2


class AuditLog(TenantOwnedModel):  # cambio fase 3
    actor = models.ForeignKey("tenants.User", on_delete=models.SET_NULL, null=True, blank=True)  # cambio fase 3
    action = models.CharField(max_length=120)  # cambio fase 3
    entity = models.CharField(max_length=120)  # cambio fase 3
    entity_id = models.CharField(max_length=80, blank=True)  # cambio fase 3
    created_at = models.DateTimeField(auto_now_add=True)  # cambio fase 3

    class Meta:  # cambio fase 3
        ordering = ["-created_at"]  # cambio fase 3

    def __str__(self):  # cambio fase 3
        return f"{self.action} / {self.entity}"  # cambio fase 3


class Post(TenantOwnedModel):  # cambio fase 4
    STATUS_DRAFT = "draft"  # cambio fase 4
    STATUS_PUBLISHED = "published"  # cambio fase 4
    STATUS_CHOICES = [(STATUS_DRAFT, "Borrador"), (STATUS_PUBLISHED, "Publicado")]  # cambio fase 4
    slug = models.SlugField(max_length=180)  # cambio fase 4
    title = models.CharField(max_length=180)  # cambio fase 4
    excerpt = models.CharField(max_length=260, blank=True)  # cambio fase 4
    body = models.TextField()  # cambio fase 4
    cover_url = models.URLField(blank=True)  # cambio fase 4
    category = models.CharField(max_length=120, blank=True)  # cambio fase 4
    published_at = models.DateTimeField(null=True, blank=True)  # cambio fase 4
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT)  # cambio fase 4
    seo_title = models.CharField(max_length=180, blank=True)  # cambio fase 4
    seo_description = models.TextField(blank=True)  # cambio fase 4
    updated_at = models.DateTimeField(auto_now=True)  # cambio fase 4

    class Meta:  # cambio fase 4
        ordering = ["-published_at", "-updated_at"]  # cambio fase 4
        constraints = [models.UniqueConstraint(fields=["tenant", "slug"], name="unique_post_slug_per_tenant")]  # cambio fase 4

    def __str__(self):  # cambio fase 4
        return self.title  # cambio fase 4

    @property  # cambio fase 4
    def is_published(self):  # cambio fase 4
        return self.status == self.STATUS_PUBLISHED  # cambio fase 4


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

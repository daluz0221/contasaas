from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.text import slugify


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("El email es obligatorio.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("El superusuario debe tener is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("El superusuario debe tener is_superuser=True.")

        return self._create_user(email, password, **extra_fields)


class Tenant(models.Model):
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    owner = models.OneToOneField(
        "tenants.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="owned_tenant",
    )
    is_active = models.BooleanField(default=True)
    is_published = models.BooleanField(default=False)
    is_template = models.BooleanField(default=False)
    blog_enabled = models.BooleanField(default=False)
    faq_enabled = models.BooleanField(default=True)
    testimonials_enabled = models.BooleanField(default=True)
    lead_capture_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def primary_domain(self):
        return self.domains.filter(is_primary=True).first() or self.domains.first()


class TenantQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        return self.filter(tenant=tenant)


class TenantOwnedModel(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="%(class)ss")

    objects = TenantQuerySet.as_manager()

    class Meta:
        abstract = True


class Domain(TenantOwnedModel):
    SSL_PENDING = "pending"
    SSL_ACTIVE = "active"
    SSL_FAILED = "failed"

    SSL_STATUS_CHOICES = [
        (SSL_PENDING, "Pendiente"),
        (SSL_ACTIVE, "Activo"),
        (SSL_FAILED, "Fallido"),
    ]

    host = models.CharField(max_length=255, unique=True)
    is_primary = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    ssl_status = models.CharField(max_length=20, choices=SSL_STATUS_CHOICES, default=SSL_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["host"]

    def __str__(self):
        return self.host

    def save(self, *args, **kwargs):
        self.host = normalize_host(self.host)
        super().save(*args, **kwargs)


class ThemeSettings(models.Model):
    PRESET_CONTALUZ = "contaluz"
    PRESET_CHOICES = [
        (PRESET_CONTALUZ, "Contaluz"),
    ]

    tenant = models.OneToOneField(Tenant, on_delete=models.CASCADE, related_name="theme_settings")
    preset = models.CharField(max_length=40, choices=PRESET_CHOICES, default=PRESET_CONTALUZ)
    logo = models.ImageField(upload_to="tenant_logos/", blank=True)
    primary_color = models.CharField(max_length=7, default="#002366")
    secondary_color = models.CharField(max_length=7, default="#C5A021")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "theme settings"
        verbose_name_plural = "theme settings"

    def __str__(self):
        return f"Tema de {self.tenant}"


class SiteContent(models.Model):
    tenant = models.OneToOneField(Tenant, on_delete=models.CASCADE, related_name="site_content")
    commercial_name = models.CharField(max_length=160)
    legal_name = models.CharField(max_length=180)
    nit = models.CharField(max_length=40, blank=True)
    professional_name = models.CharField(max_length=160)
    professional_title = models.CharField(max_length=120, blank=True)
    professional_license = models.CharField(max_length=80, blank=True)
    years_of_experience = models.PositiveSmallIntegerField(default=0)
    city = models.CharField(max_length=120, blank=True)
    country = models.CharField(max_length=120, default="Colombia")
    address_line = models.CharField(max_length=180, blank=True)
    whatsapp = models.CharField(max_length=30, blank=True)
    whatsapp_message = models.CharField(max_length=240, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    working_hours = models.CharField(max_length=160, blank=True)
    social_links = models.JSONField(default=dict, blank=True)
    hero_title = models.CharField(max_length=180)
    hero_subtitle = models.TextField(blank=True)
    hero_cta_label = models.CharField(max_length=80, default="Contactar por WhatsApp")
    hero_image_url = models.URLField(blank=True)
    about_body = models.TextField(blank=True)
    sectors = models.JSONField(default=list, blank=True)
    onboarding_steps = models.JSONField(default=list, blank=True)
    legal_last_updated = models.CharField(max_length=80, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "site content"
        verbose_name_plural = "site content"

    def __str__(self):
        return f"Contenido de {self.commercial_name}"


class SeoSettings(models.Model):
    tenant = models.OneToOneField(Tenant, on_delete=models.CASCADE, related_name="seo_settings")
    default_title = models.CharField(max_length=180)
    default_description = models.TextField()
    default_og_image = models.URLField(blank=True)
    keywords = models.JSONField(default=list, blank=True)
    robots_extra = models.TextField(blank=True)
    ga_id = models.CharField(max_length=40, blank=True)
    gsc_token = models.CharField(max_length=120, blank=True)
    tag_manager_id = models.CharField(max_length=40, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "SEO settings"
        verbose_name_plural = "SEO settings"

    def __str__(self):
        return f"SEO de {self.tenant}"


class PageSeo(TenantOwnedModel):
    page_key = models.CharField(max_length=80)
    title = models.CharField(max_length=180, blank=True)
    description = models.TextField(blank=True)
    og_image = models.URLField(blank=True)
    noindex = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["page_key"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "page_key"], name="unique_page_seo_per_tenant"),
        ]

    def __str__(self):
        return f"{self.tenant} / {self.page_key}"


def normalize_host(host):
    return host.split(":")[0].strip().lower().rstrip(".")


class User(AbstractUser):
    username = None
    email = models.EmailField("email", unique=True)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email

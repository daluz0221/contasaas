import copy  # cambios fase 2

from django.contrib.auth import get_user_model  # cambios fase 2
from django.db import transaction  # cambios fase 2
from django.utils.text import slugify  # cambios fase 2

from apps.content.models import FAQ, Post, Service, Testimonial  # cambio fase 4

from .models import Domain, PageSeo, Tenant  # cambios fase 2


@transaction.atomic  # cambios fase 2
def clone_tenant(source, name, owner_email=None, provisional_host=None):  # cambios fase 2
    slug = unique_tenant_slug(name)  # cambios fase 2
    owner = create_owner(owner_email) if owner_email else None  # cambios fase 2
    tenant = Tenant.objects.create(  # cambios fase 2
        name=name,  # cambios fase 2
        slug=slug,  # cambios fase 2
        owner=owner,  # cambios fase 2
        is_active=True,  # cambios fase 2
        is_published=False,  # cambios fase 2
        is_template=False,  # cambios fase 2
        blog_enabled=source.blog_enabled,  # cambios fase 2
        faq_enabled=source.faq_enabled,  # cambios fase 2
        testimonials_enabled=source.testimonials_enabled,  # cambios fase 2
        lead_capture_enabled=source.lead_capture_enabled,  # cambios fase 2
    )  # cambios fase 2
    if owner:  # cambios fase 2
        owner.tenant = tenant  # cambios fase 2
        owner.save(update_fields=["tenant"])  # cambios fase 2
    clone_one_to_one(source.theme_settings, tenant, "tenant")  # cambios fase 2
    clone_one_to_one(source.site_content, tenant, "tenant", commercial_name=name)  # cambios fase 2
    clone_one_to_one(source.seo_settings, tenant, "tenant")  # cambios fase 2
    clone_collection(PageSeo.objects.for_tenant(source), tenant)  # cambios fase 2
    clone_collection(Service.objects.for_tenant(source), tenant)  # cambios fase 2
    clone_collection(Post.objects.for_tenant(source), tenant)  # cambio fase 4
    clone_collection(FAQ.objects.for_tenant(source), tenant)  # cambios fase 2
    clone_collection(Testimonial.objects.for_tenant(source), tenant)  # cambios fase 2
    if provisional_host:  # cambios fase 2
        Domain.objects.create(tenant=tenant, host=provisional_host, is_primary=True, is_verified=True)  # cambios fase 2
    return tenant  # cambios fase 2


def clone_one_to_one(instance, tenant, tenant_field, **overrides):  # cambios fase 2
    instance = copy.copy(instance)  # cambios fase 2
    instance.pk = None  # cambios fase 2
    setattr(instance, tenant_field, tenant)  # cambios fase 2
    for field, value in overrides.items():  # cambios fase 2
        setattr(instance, field, value)  # cambios fase 2
    instance.save()  # cambios fase 2
    return instance  # cambios fase 2


def clone_collection(queryset, tenant):  # cambios fase 2
    for instance in queryset:  # cambios fase 2
        instance = copy.copy(instance)  # cambios fase 2
        instance.pk = None  # cambios fase 2
        instance.tenant = tenant  # cambios fase 2
        instance.save()  # cambios fase 2


def unique_tenant_slug(name):  # cambios fase 2
    base = slugify(name) or "tenant"  # cambios fase 2
    slug = base  # cambios fase 2
    index = 2  # cambios fase 2
    while Tenant.objects.filter(slug=slug).exists():  # cambios fase 2
        slug = f"{base}-{index}"  # cambios fase 2
        index += 1  # cambios fase 2
    return slug  # cambios fase 2


def create_owner(email):  # cambios fase 2
    User = get_user_model()  # cambios fase 2
    user, _ = User.objects.get_or_create(email=email, defaults={"is_staff": False, "is_active": True})  # cambios fase 2
    return user  # cambios fase 2

from django import forms  # cambio fase 3

from apps.content.models import FAQ, Post, Service, Testimonial  # cambio fase 4
from apps.tenants.models import PageSeo, SiteContent  # cambio fase 3


class SiteContentForm(forms.ModelForm):  # cambio fase 3
    class Meta:  # cambio fase 3
        model = SiteContent  # cambio fase 3
        fields = [  # cambio fase 3
            "commercial_name",  # cambio fase 3
            "legal_name",  # cambio fase 3
            "professional_name",  # cambio fase 3
            "professional_title",  # cambio fase 3
            "professional_license",  # cambio fase 3
            "phone",  # cambio fase 3
            "email",  # cambio fase 3
            "whatsapp",  # cambio fase 3
            "working_hours",  # cambio fase 3
            "hero_title",  # cambio fase 3
            "hero_subtitle",  # cambio fase 3
            "hero_cta_label",  # cambio fase 3
            "about_body",  # cambio fase 3
            "legal_last_updated",  # cambio fase 3
        ]  # cambio fase 3


class ServiceForm(forms.ModelForm):  # cambio fase 3
    class Meta:  # cambio fase 3
        model = Service  # cambio fase 3
        fields = ["title", "slug", "short_title", "summary", "description", "subtitle", "audience", "order", "is_published"]  # cambio fase 3


class FAQForm(forms.ModelForm):  # cambio fase 3
    class Meta:  # cambio fase 3
        model = FAQ  # cambio fase 3
        fields = ["question", "answer", "order", "is_published"]  # cambio fase 3


class TestimonialForm(forms.ModelForm):  # cambio fase 3
    class Meta:  # cambio fase 3
        model = Testimonial  # cambio fase 3
        fields = ["author", "role", "quote", "order", "is_published"]  # cambio fase 3


class PageSeoForm(forms.ModelForm):  # cambio fase 3
    class Meta:  # cambio fase 3
        model = PageSeo  # cambio fase 3
        fields = ["title", "description", "og_image", "noindex"]  # cambio fase 3


class PostForm(forms.ModelForm):  # cambio fase 4
    class Meta:  # cambio fase 4
        model = Post  # cambio fase 4
        fields = ["title", "slug", "excerpt", "body", "cover_url", "category", "published_at", "status", "seo_title", "seo_description"]  # cambio fase 4

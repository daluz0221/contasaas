from datetime import datetime, timedelta  # cambio fase 4

from django.contrib import messages  # cambio fase 3
from django.contrib.auth.decorators import login_required  # cambio fase 3
from django.http import Http404  # cambio fase 3
from django.shortcuts import get_object_or_404, redirect, render  # cambio fase 3
from django.utils import timezone  # cambio fase 4
from django.views.decorators.http import require_POST  # cambio fase 3

from apps.content.audit import log_action  # cambio fase 3
from apps.content.models import FAQ, AuditLog, Lead, Post, Service, Testimonial  # cambio fase 4
from apps.tenants.models import PageSeo  # cambio fase 3

from .forms import FAQForm, PageSeoForm, PostForm, ServiceForm, SiteContentForm, TestimonialForm  # cambio fase 4


def dashboard_tenant(request):  # cambio fase 3
    tenant = getattr(request, "tenant", None)  # cambio fase 3
    if tenant is None:  # cambio fase 3
        raise Http404("Dashboard sin tenant.")  # cambio fase 3
    if request.user.is_staff or request.user.tenant_id == tenant.id:  # cambio fase 3
        return tenant  # cambio fase 3
    raise Http404("No autorizado para este tenant.")  # cambio fase 3


def dashboard_context(request, **kwargs):  # cambio fase 3
    context = {"tenant": dashboard_tenant(request), "section": "overview"}  # cambio fase 3
    context.update(kwargs)  # cambio fase 3
    return context  # cambio fase 3


@login_required  # cambio fase 3
def overview(request):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    leads = Lead.objects.for_tenant(tenant)  # cambio fase 3
    start_date, end_date = metric_range(request)  # cambio fase 4
    ranged_leads = leads.filter(created_at__date__gte=start_date, created_at__date__lte=end_date)  # cambio fase 4
    context = dashboard_context(  # cambio fase 3
        request,  # cambio fase 3
        section="overview",  # cambio fase 3
        total_leads=leads.count(),  # cambio fase 3
        new_leads=leads.filter(status=Lead.STATUS_NEW).count(),  # cambio fase 3
        managed_leads=leads.filter(status=Lead.STATUS_MANAGED).count(),  # cambio fase 3
        range_start=start_date,  # cambio fase 4
        range_end=end_date,  # cambio fase 4
        range_total_leads=ranged_leads.count(),  # cambio fase 4
        range_new_leads=ranged_leads.filter(status=Lead.STATUS_NEW).count(),  # cambio fase 4
        range_managed_leads=ranged_leads.filter(status=Lead.STATUS_MANAGED).count(),  # cambio fase 4
        recent_leads=leads[:5],  # cambio fase 3
        services_count=Service.objects.for_tenant(tenant).count(),  # cambio fase 3
        audit_logs=AuditLog.objects.for_tenant(tenant)[:5],  # cambio fase 3
    )  # cambio fase 3
    return render(request, "dashboard/overview.html", context)  # cambio fase 3


def metric_range(request):  # cambio fase 4
    today = timezone.localdate()  # cambio fase 4
    default_start = today - timedelta(days=30)  # cambio fase 4
    start_date = parse_date_or_default(request.GET.get("start"), default_start)  # cambio fase 4
    end_date = parse_date_or_default(request.GET.get("end"), today)  # cambio fase 4
    return start_date, end_date  # cambio fase 4


def parse_date_or_default(value, default):  # cambio fase 4
    try:  # cambio fase 4
        return datetime.strptime(value, "%Y-%m-%d").date() if value else default  # cambio fase 4
    except ValueError:  # cambio fase 4
        return default  # cambio fase 4


@login_required  # cambio fase 3
def content_settings(request):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    form = SiteContentForm(request.POST or None, instance=tenant.site_content)  # cambio fase 3
    if request.method == "POST" and form.is_valid():  # cambio fase 3
        instance = form.save()  # cambio fase 3
        log_action(request.user, "update_site_content", instance)  # cambio fase 3
        messages.success(request, "Contenido actualizado.")  # cambio fase 3
        return redirect("dashboard:content")  # cambio fase 3
    return render(request, "dashboard/form.html", dashboard_context(request, section="content", title="Contenido", form=form))  # cambio fase 3


@login_required  # cambio fase 3
def service_list(request):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    services = Service.objects.for_tenant(tenant)  # cambio fase 3
    return render(request, "dashboard/services.html", dashboard_context(request, section="services", services=services))  # cambio fase 3


@login_required  # cambio fase 3
def service_edit(request, pk=None):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    instance = get_object_or_404(Service.objects.for_tenant(tenant), pk=pk) if pk else Service(tenant=tenant)  # cambio fase 3
    form = ServiceForm(request.POST or None, instance=instance)  # cambio fase 3
    if request.method == "POST" and form.is_valid():  # cambio fase 3
        service = form.save(commit=False)  # cambio fase 3
        service.tenant = tenant  # cambio fase 3
        service.save()  # cambio fase 3
        log_action(request.user, "save_service", service)  # cambio fase 3
        messages.success(request, "Servicio guardado.")  # cambio fase 3
        return redirect("dashboard:services")  # cambio fase 3
    return render(request, "dashboard/form.html", dashboard_context(request, section="services", title="Servicio", form=form))  # cambio fase 3


@login_required  # cambio fase 4
def post_list(request):  # cambio fase 4
    tenant = dashboard_tenant(request)  # cambio fase 4
    if not tenant.blog_enabled:  # cambio fase 4
        raise Http404("Blog no disponible.")  # cambio fase 4
    posts = Post.objects.for_tenant(tenant)  # cambio fase 4
    return render(request, "dashboard/posts.html", dashboard_context(request, section="posts", posts=posts))  # cambio fase 4


@login_required  # cambio fase 4
def post_edit(request, pk=None):  # cambio fase 4
    tenant = dashboard_tenant(request)  # cambio fase 4
    if not tenant.blog_enabled:  # cambio fase 4
        raise Http404("Blog no disponible.")  # cambio fase 4
    instance = get_object_or_404(Post.objects.for_tenant(tenant), pk=pk) if pk else Post(tenant=tenant)  # cambio fase 4
    form = PostForm(request.POST or None, instance=instance)  # cambio fase 4
    if request.method == "POST" and form.is_valid():  # cambio fase 4
        post = form.save(commit=False)  # cambio fase 4
        post.tenant = tenant  # cambio fase 4
        post.save()  # cambio fase 4
        log_action(request.user, "save_post", post)  # cambio fase 4
        messages.success(request, "Articulo guardado.")  # cambio fase 4
        return redirect("dashboard:posts")  # cambio fase 4
    return render(request, "dashboard/form.html", dashboard_context(request, section="posts", title="Articulo", form=form))  # cambio fase 4


@login_required  # cambio fase 3
def faq_list(request):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    faqs = FAQ.objects.for_tenant(tenant)  # cambio fase 3
    return render(request, "dashboard/faqs.html", dashboard_context(request, section="faqs", faqs=faqs))  # cambio fase 3


@login_required  # cambio fase 3
def faq_edit(request, pk=None):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    instance = get_object_or_404(FAQ.objects.for_tenant(tenant), pk=pk) if pk else FAQ(tenant=tenant)  # cambio fase 3
    form = FAQForm(request.POST or None, instance=instance)  # cambio fase 3
    if request.method == "POST" and form.is_valid():  # cambio fase 3
        faq = form.save(commit=False)  # cambio fase 3
        faq.tenant = tenant  # cambio fase 3
        faq.save()  # cambio fase 3
        log_action(request.user, "save_faq", faq)  # cambio fase 3
        messages.success(request, "FAQ guardada.")  # cambio fase 3
        return redirect("dashboard:faqs")  # cambio fase 3
    return render(request, "dashboard/form.html", dashboard_context(request, section="faqs", title="FAQ", form=form))  # cambio fase 3


@login_required  # cambio fase 3
def testimonial_list(request):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    testimonials = Testimonial.objects.for_tenant(tenant)  # cambio fase 3
    return render(request, "dashboard/testimonials.html", dashboard_context(request, section="testimonials", testimonials=testimonials))  # cambio fase 3


@login_required  # cambio fase 3
def testimonial_edit(request, pk=None):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    instance = get_object_or_404(Testimonial.objects.for_tenant(tenant), pk=pk) if pk else Testimonial(tenant=tenant)  # cambio fase 3
    form = TestimonialForm(request.POST or None, instance=instance)  # cambio fase 3
    if request.method == "POST" and form.is_valid():  # cambio fase 3
        testimonial = form.save(commit=False)  # cambio fase 3
        testimonial.tenant = tenant  # cambio fase 3
        testimonial.save()  # cambio fase 3
        log_action(request.user, "save_testimonial", testimonial)  # cambio fase 3
        messages.success(request, "Testimonio guardado.")  # cambio fase 3
        return redirect("dashboard:testimonials")  # cambio fase 3
    return render(request, "dashboard/form.html", dashboard_context(request, section="testimonials", title="Testimonio", form=form))  # cambio fase 3


@login_required  # cambio fase 3
def lead_list(request):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    leads = Lead.objects.for_tenant(tenant)  # cambio fase 3
    return render(request, "dashboard/leads.html", dashboard_context(request, section="leads", leads=leads))  # cambio fase 3


@login_required  # cambio fase 3
@require_POST  # cambio fase 3
def mark_lead_managed(request, pk):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    lead = get_object_or_404(Lead.objects.for_tenant(tenant), pk=pk)  # cambio fase 3
    lead.status = Lead.STATUS_MANAGED  # cambio fase 3
    lead.save(update_fields=["status", "updated_at"])  # cambio fase 3
    log_action(request.user, "mark_lead_managed", lead)  # cambio fase 3
    messages.success(request, "Lead marcado como gestionado.")  # cambio fase 3
    return redirect("dashboard:leads")  # cambio fase 3


@login_required  # cambio fase 3
def seo_settings(request):  # cambio fase 3
    tenant = dashboard_tenant(request)  # cambio fase 3
    page_key = request.GET.get("page", "home")  # cambio fase 3
    page, _ = PageSeo.objects.get_or_create(tenant=tenant, page_key=page_key)  # cambio fase 3
    form = PageSeoForm(request.POST or None, instance=page)  # cambio fase 3
    if request.method == "POST" and form.is_valid():  # cambio fase 3
        page = form.save()  # cambio fase 3
        log_action(request.user, "update_page_seo", page)  # cambio fase 3
        messages.success(request, "SEO actualizado.")  # cambio fase 3
        return redirect(f"{request.path}?page={page.page_key}")  # cambio fase 3
    pages = ["home", "about", "services", "contact", "privacidad", "terminos", "tratamiento-datos", "cookies"]  # cambio fase 3
    return render(request, "dashboard/seo.html", dashboard_context(request, section="seo", form=form, pages=pages, page_key=page_key))  # cambio fase 3

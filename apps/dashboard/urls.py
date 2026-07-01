from django.urls import path  # cambio fase 3

from . import views  # cambio fase 3

app_name = "dashboard"  # cambio fase 3

urlpatterns = [  # cambio fase 3
    path("", views.overview, name="overview"),  # cambio fase 3
    path("contenido/", views.content_settings, name="content"),  # cambio fase 3
    path("servicios/", views.service_list, name="services"),  # cambio fase 3
    path("servicios/nuevo/", views.service_edit, name="service_create"),  # cambio fase 3
    path("servicios/<int:pk>/", views.service_edit, name="service_edit"),  # cambio fase 3
    path("blog/", views.post_list, name="posts"),  # cambio fase 4
    path("blog/nuevo/", views.post_edit, name="post_create"),  # cambio fase 4
    path("blog/<int:pk>/", views.post_edit, name="post_edit"),  # cambio fase 4
    path("faqs/", views.faq_list, name="faqs"),  # cambio fase 3
    path("faqs/nuevo/", views.faq_edit, name="faq_create"),  # cambio fase 3
    path("faqs/<int:pk>/", views.faq_edit, name="faq_edit"),  # cambio fase 3
    path("testimonios/", views.testimonial_list, name="testimonials"),  # cambio fase 3
    path("testimonios/nuevo/", views.testimonial_edit, name="testimonial_create"),  # cambio fase 3
    path("testimonios/<int:pk>/", views.testimonial_edit, name="testimonial_edit"),  # cambio fase 3
    path("leads/", views.lead_list, name="leads"),  # cambio fase 3
    path("leads/<int:pk>/gestionado/", views.mark_lead_managed, name="lead_managed"),  # cambio fase 3
    path("seo/", views.seo_settings, name="seo"),  # cambio fase 3
]  # cambio fase 3

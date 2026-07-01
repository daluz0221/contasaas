from django.urls import path

from . import views

app_name = "content"

urlpatterns = [
    path("", views.home, name="home"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap"),  # cambios fase 2
    path("robots.txt", views.robots_txt, name="robots"),  # cambios fase 2
    path("_caddy/ask", views.caddy_ask, name="caddy_ask"),  # cambios fase 2
    path("about", views.about, name="about"),
    path("services", views.services, name="services"),
    path("services/<slug:slug>", views.service_detail, name="service_detail"),
    path("blog", views.blog_index, name="blog_index"),  # cambio fase 4
    path("blog/<slug:slug>", views.blog_detail, name="blog_detail"),  # cambio fase 4
    path("contact", views.contact, name="contact"),
    path("contact/lead", views.submit_lead, name="submit_lead"),  # cambios fase 2
    path("privacidad", views.legal_page, {"page_key": "privacidad"}, name="privacy"),
    path("terminos", views.legal_page, {"page_key": "terminos"}, name="terms"),
    path("tratamiento-datos", views.legal_page, {"page_key": "tratamiento-datos"}, name="data_processing"),
    path("cookies", views.legal_page, {"page_key": "cookies"}, name="cookies"),
]

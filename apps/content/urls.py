from django.urls import path

from . import views

app_name = "content"

urlpatterns = [
    path("", views.home, name="home"),
    path("about", views.about, name="about"),
    path("services", views.services, name="services"),
    path("services/<slug:slug>", views.service_detail, name="service_detail"),
    path("contact", views.contact, name="contact"),
    path("privacidad", views.legal_page, {"page_key": "privacidad"}, name="privacy"),
    path("terminos", views.legal_page, {"page_key": "terminos"}, name="terms"),
    path("tratamiento-datos", views.legal_page, {"page_key": "tratamiento-datos"}, name="data_processing"),
    path("cookies", views.legal_page, {"page_key": "cookies"}, name="cookies"),
]

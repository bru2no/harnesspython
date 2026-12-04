"""Rotas principais do projeto."""

from django.contrib import admin
from django.urls import path
from django.views.generic import TemplateView

urlpatterns = [
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("ajuda/", TemplateView.as_view(template_name="ajuda.html"), name="ajuda"),
    path("contato/", TemplateView.as_view(template_name="contato.html"), name="contato"),
    path("admin/", admin.site.urls),
]

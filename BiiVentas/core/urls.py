"""Rutas (URLs) de la app core — el "Controller" del patrón MVT.

Cada path conecta una URL con una vista del paquete `views`.
"""
from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    # Ruta principal "/" → muestra los datos de la empresa.
    # empresa_view es la función que vive en core/views/base.py
    path("", views.empresa_view, name="empresa"),
]

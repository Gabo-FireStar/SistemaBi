"""Rutas (URLs) de la app core — el "Controller" del patrón MVT.

Cada path conecta una URL con una vista del paquete `views`.
"""
from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    # Ruta principal "/" → datos de la empresa.
    path("", views.empresa_view, name="empresa"),
    # "/analisis/" → dashboard de análisis (métricas construidas).
    path("analisis/", views.dashboard_view, name="dashboard"),
    # "/ventas/" → ventas reales (transacciones) con rango de fechas modificable.
    path("ventas/", views.ventas_view, name="ventas"),
    # "/clientes/" → clientes potenciales (zonas desatendidas + muestreo).
    path("clientes/", views.clientes_view, name="clientes"),
]

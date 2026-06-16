"""Vista del dashboard de análisis.

Construye indicadores cruzando varios endpoints (vía analytics_service) y los
entrega a la plantilla para graficarlos. NO devuelve el JSON crudo de la API.
"""
from django.shortcuts import render

from core.services.analytics_service import dashboard_data


def dashboard_view(request):
    data = dashboard_data()
    return render(request, 'core/dashboard.html', {'data': data})

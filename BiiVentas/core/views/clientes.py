"""Vista de Clientes potenciales — zonas/grupos desatendidos + muestreo (IC 95%).

Parámetros por querystring (modificables):
  ?desde=YYYY-MM-DD&hasta=YYYY-MM-DD  → período de ventas a comparar
  ?n=1000                              → tamaño de la muestra aleatoria
"""
from datetime import date

from django.shortcuts import render

from core.services.analytics_service import clientes_potenciales
from core.services.api_client import InsoftAPIError


def _norm_fecha(valor, default):
    if not valor:
        return default
    try:
        return date.fromisoformat(valor).isoformat()
    except (ValueError, TypeError):
        return default


def clientes_view(request):
    hoy = date.today()
    desde = _norm_fecha(request.GET.get('desde'), hoy.replace(day=1).isoformat())
    hasta = _norm_fecha(request.GET.get('hasta'), hoy.isoformat())
    try:
        n = int(request.GET.get('n', 1000))
    except (ValueError, TypeError):
        n = 1000
    n = max(100, min(n, 22269))   # acotado a un rango razonable

    data = None
    error = None
    try:
        data = clientes_potenciales(desde, hasta, n)
    except InsoftAPIError as exc:
        error = str(exc)

    return render(request, 'core/clientes.html', {
        'data': data, 'error': error, 'desde': desde, 'hasta': hasta, 'n': n,
    })

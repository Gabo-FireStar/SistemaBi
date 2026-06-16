"""Vista de Ventas (transacciones reales) con rango de fechas MODIFICABLE.

Las fechas llegan por querystring (?desde=YYYY-MM-DD&hasta=YYYY-MM-DD) desde un
formulario. Si no vienen o son inválidas, se usa el mes en curso por defecto.
"""
from datetime import date

from django.shortcuts import render

from core.services.analytics_service import ventas_metrics
from core.services.api_client import InsoftAPIError


def _norm_fecha(valor, default):
    """Valida 'YYYY-MM-DD'; si no es válida devuelve el default."""
    if not valor:
        return default
    try:
        return date.fromisoformat(valor).isoformat()
    except (ValueError, TypeError):
        return default


def ventas_view(request):
    hoy = date.today()
    desde = _norm_fecha(request.GET.get('desde'), hoy.replace(day=1).isoformat())
    hasta = _norm_fecha(request.GET.get('hasta'), hoy.isoformat())

    data = None
    error = None
    try:
        data = ventas_metrics(desde, hasta)
    except InsoftAPIError as exc:
        error = str(exc)

    return render(request, 'core/ventas.html', {
        'data': data, 'error': error, 'desde': desde, 'hasta': hasta,
    })

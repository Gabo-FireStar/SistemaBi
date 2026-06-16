
from django.shortcuts import render

from core.services.api_client import InsoftAPIClient, InsoftAPIError
from core.services.endpoints import InsoftEndpoints


def empresa_view(request):
    """Trae los datos de la empresa desde la API y los muestra en la plantilla."""
    client = InsoftAPIClient()
    empresa = None
    error = None
    try:
        data = client.get(InsoftEndpoints.EMPRESA)
        # La API devuelve una lista [{...}]; tomamos el primer registro.
        empresa = data[0] if isinstance(data, list) and data else data
    except InsoftAPIError as exc:
        error = str(exc)

    return render(request, 'core/empresa.html', {'empresa': empresa, 'error': error})

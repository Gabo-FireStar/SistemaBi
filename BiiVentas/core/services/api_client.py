
from __future__ import annotations

from urllib.parse import urljoin

import requests
from django.conf import settings


class InsoftAPIError(Exception):
    """Se lanza cuando falla la comunicación con la API de Insoft."""


class InsoftAPIClient:
    """Cliente reutilizable para la API de Insoft."""

    def __init__(self, base_url=None, pautorizacion=None, pcod_empresa=None, timeout=None):
        cfg = settings.INSOFT_API
        # Aseguramos que la base termine en "/" para que urljoin funcione bien.
        self.base_url = (base_url or cfg['BASE_URL']).rstrip('/') + '/'
        self.timeout = timeout or cfg['TIMEOUT']
        # Parámetros de autorización que se adjuntan a TODAS las peticiones.
        self.auth_params = {
            'pautorizacion': pautorizacion or cfg['PAUTORIZACION'],
            'pcod_empresa': pcod_empresa or cfg['PCOD_EMPRESA'],
        }

    def get(self, endpoint, params=None):
        url = urljoin(self.base_url, endpoint.lstrip('/'))
        merged_params = {**self.auth_params, **(params or {})}
        try:
            response = requests.get(url, params=merged_params, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise InsoftAPIError(f'Error al consultar {url}: {exc}') from exc

        try:
            return response.json()
        except ValueError as exc:
            raise InsoftAPIError(
                f'La respuesta de {url} no es JSON válido. '
                f'Primeros 200 caracteres: {response.text[:200]!r}'
            ) from exc

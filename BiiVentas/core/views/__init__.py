"""Paquete de vistas (View) de la app core.

Importa aquí cada vista para usarla en urls.py.
"""
from .base import empresa_view
from .dashboard import dashboard_view
from .ventas import ventas_view
from .clientes import clientes_view

__all__ = ['empresa_view', 'dashboard_view', 'ventas_view', 'clientes_view']

"""Servicio de análisis — CONSTRUYE métricas nuevas cruzando endpoints de la API.

La idea NO es mostrar el JSON crudo, sino procesar los datos y generar
indicadores listos para gráficos.

Optimización (para no saturar):
- CACHÉ: cada bloque de métricas se calcula una vez y se guarda en cache con
  un TTL. Mientras esté vigente, NO se vuelve a llamar a la API (clave para
  /cliente, que pesa ~18 MB).
- AGREGACIÓN en el backend: se recorren los registros y se devuelven SOLO los
  resúmenes pequeños que necesitan los gráficos.
- DELIMITACIÓN: los rankings se limitan a TOP_N.
"""
from __future__ import annotations

import math
import random
from collections import Counter, defaultdict

from django.core.cache import cache

from core.services.api_client import InsoftAPIClient, InsoftAPIError
from core.services.endpoints import InsoftEndpoints

RAW_TTL = 60 * 15  # 15 minutos de vida del cache
TOP_N = 10


def _productos_index():
    """Índice {codigoProducto: {nombre, marca, departamento}} para cruzar datos."""
    key = 'insoft:idx:productos'
    idx = cache.get(key)
    if idx is None:
        data = InsoftAPIClient().get(InsoftEndpoints.PRODUCTOS)
        idx = {}
        for p in data:
            idx[p.get('codigoProducto')] = {
                'nombre': p.get('nombreProducto'),
                'marca': p.get('nombreMarcaProducto'),
                'departamento': p.get('nombreDepartamentoProducto'),
            }
        cache.set(key, idx, RAW_TTL)
    return idx


def clientes_metrics():
    """Segmentación de clientes: por provincia y por grupo."""
    key = 'insoft:metrics:clientes'
    m = cache.get(key)
    if m is None:
        data = InsoftAPIClient().get(InsoftEndpoints.CLIENTE)
        por_provincia = Counter()
        por_grupo = Counter()
        total = activos = 0
        for c in data:
            total += 1
            por_provincia[(c.get('provincia') or 'SIN PROVINCIA').strip()] += 1
            por_grupo[(c.get('grupoCliente') or 'SIN GRUPO').strip()] += 1
            if (c.get('estadoCliente') or '').upper() == 'ACT':
                activos += 1
        m = {
            'total': total,
            'activos': activos,
            'por_provincia': dict(por_provincia.most_common(TOP_N)),
            'por_grupo': dict(por_grupo.most_common(TOP_N)),
        }
        cache.set(key, m, RAW_TTL)
    return m


def pedidos_metrics():
    """Demanda construida desde pedidos: tendencia mensual y top productos."""
    key = 'insoft:metrics:pedidos'
    m = cache.get(key)
    if m is None:
        data = InsoftAPIClient().get(InsoftEndpoints.PEDIDOS)
        idx = _productos_index()
        por_mes = defaultdict(float)
        por_producto = defaultdict(float)
        total_cantidad = 0.0
        for r in data:
            cant = r.get('cantidadPedido') or 0
            total_cantidad += cant
            fecha = r.get('fechaPedido')
            if fecha:
                por_mes[fecha[:7]] += cant          # 'YYYY-MM'
            por_producto[r.get('codigoProducto')] += cant
        top = sorted(por_producto.items(), key=lambda kv: kv[1], reverse=True)[:TOP_N]
        m = {
            'total_pedidos': len(data),
            'total_cantidad': round(total_cantidad, 2),
            'por_mes': [{'mes': k, 'cantidad': round(v, 2)} for k, v in sorted(por_mes.items())],
            'top_productos': [
                {'codigo': cod, 'nombre': (idx.get(cod) or {}).get('nombre') or cod, 'cantidad': round(cant, 2)}
                for cod, cant in top
            ],
        }
        cache.set(key, m, RAW_TTL)
    return m


def inventario_metrics():
    """Valor de inventario (invInicial x costo) agregado por departamento."""
    key = 'insoft:metrics:inventario'
    m = cache.get(key)
    if m is None:
        data = InsoftAPIClient().get(InsoftEndpoints.INVENTARIO)
        idx = _productos_index()
        valor_por_depto = defaultdict(float)
        valor_total = unidades = 0.0
        for r in data:
            inv = r.get('invInicial') or 0
            costo = r.get('costo_producto') or 0
            valor = inv * costo
            valor_total += valor
            unidades += inv
            depto = (idx.get(r.get('codigoProducto')) or {}).get('departamento') or 'SIN DEPARTAMENTO'
            valor_por_depto[depto] += valor
        top = sorted(valor_por_depto.items(), key=lambda kv: kv[1], reverse=True)[:TOP_N]
        m = {
            'registros': len(data),
            'unidades': round(unidades, 2),
            'valor_total': round(valor_total, 2),
            'valor_por_departamento': [{'departamento': k, 'valor': round(v, 2)} for k, v in top],
        }
        cache.set(key, m, RAW_TTL)
    return m


def red_metrics():
    """Distribución de la red comercial: sucursales y vendedores por provincia."""
    key = 'insoft:metrics:red'
    m = cache.get(key)
    if m is None:
        client = InsoftAPIClient()
        suc = client.get(InsoftEndpoints.SUCURSALES)
        ven = client.get(InsoftEndpoints.VENDEDOR)
        suc_prov = Counter((s.get('provincia') or 'SIN PROVINCIA') for s in suc)
        ven_prov = Counter((v.get('provincia') or 'SIN PROVINCIA') for v in ven)
        m = {
            'total_sucursales': len(suc),
            'total_vendedores': len(ven),
            'sucursales_por_provincia': dict(suc_prov.most_common(TOP_N)),
            'vendedores_por_provincia': dict(ven_prov.most_common(TOP_N)),
        }
        cache.set(key, m, RAW_TTL)
    return m


def dashboard_data():
    """Une todas las métricas en un solo dict para la vista del dashboard.

    Cada bloque se calcula de forma aislada: si un endpoint falla, los demás
    siguen funcionando y el error se reporta en `errores`.
    """
    errores = []

    def safe(fn, default):
        try:
            return fn()
        except InsoftAPIError as exc:
            errores.append(f'{fn.__name__}: {exc}')
            return default
        except Exception as exc:  # noqa: BLE001
            errores.append(f'{fn.__name__}: {exc}')
            return default

    clientes = safe(clientes_metrics, {})
    pedidos = safe(pedidos_metrics, {})
    inventario = safe(inventario_metrics, {})
    red = safe(red_metrics, {})
    productos_total = len(safe(_productos_index, {}))

    kpis = {
        'clientes': clientes.get('total', 0),
        'clientes_activos': clientes.get('activos', 0),
        'productos': productos_total,
        'vendedores': red.get('total_vendedores', 0),
        'sucursales': red.get('total_sucursales', 0),
        'pedidos': pedidos.get('total_pedidos', 0),
        'valor_inventario': inventario.get('valor_total', 0),
    }
    return {
        'kpis': kpis,
        'clientes': clientes,
        'pedidos': pedidos,
        'inventario': inventario,
        'red': red,
        'errores': errores,
    }


def _vendedores_index():
    """Índice {codigoVendedor: nombreVendedor} para nombrar las ventas."""
    key = 'insoft:idx:vendedores'
    idx = cache.get(key)
    if idx is None:
        data = InsoftAPIClient().get(InsoftEndpoints.VENDEDOR)
        idx = {str(v.get('codigoVendedor')): v.get('nombreVendedor') for v in data}
        cache.set(key, idx, RAW_TTL)
    return idx


def _sucursales_index():
    """Índice {codigoSucursal: nombreSucursal}."""
    key = 'insoft:idx:sucursales'
    idx = cache.get(key)
    if idx is None:
        data = InsoftAPIClient().get(InsoftEndpoints.SUCURSALES)
        idx = {str(s.get('codigoSucursal')): s.get('nombreSucursal') for s in data}
        cache.set(key, idx, RAW_TTL)
    return idx


def _top(contador, nombres=None):
    """Ranking TOP_N: [{clave, nombre, valor}]. `nombres` puede mapear a str o a dict."""
    top = sorted(contador.items(), key=lambda kv: kv[1], reverse=True)[:TOP_N]
    out = []
    for clave, valor in top:
        if nombres is None:
            nombre = clave
        elif isinstance(nombres.get(clave), dict):
            nombre = nombres[clave].get('nombre') or clave
        else:
            nombre = nombres.get(clave) or clave
        out.append({'clave': clave, 'nombre': nombre, 'valor': round(valor, 2)})
    return out


def ventas_metrics(fecha_desde, fecha_hasta):
    """Ventas reales (transacciones) en un rango de fechas MODIFICABLE.

    fecha_desde / fecha_hasta en formato 'YYYY-MM-DD'. Se envían a la API como
    pfecha_desde / pfecha_hasta. La caché distingue cada rango para no mezclar.
    Se usan los campos *Origen (los únicos que traen valores).
    """
    key = f'insoft:metrics:ventas:{fecha_desde}:{fecha_hasta}'
    m = cache.get(key)
    if m is None:
        data = InsoftAPIClient().get(
            InsoftEndpoints.TRANSACCIONES,
            params={'pfecha_desde': fecha_desde, 'pfecha_hasta': fecha_hasta},
        )
        if not isinstance(data, list):
            data = []
        prod = _productos_index()
        vend = _vendedores_index()
        suc = _sucursales_index()

        por_dia = defaultdict(float)
        por_producto = defaultdict(float)
        por_vendedor = defaultdict(float)
        por_sucursal = defaultdict(float)
        por_tipo = Counter()
        total_venta = total_utilidad = total_cantidad = 0.0

        for t in data:
            venta = t.get('ventaNetaOrigen') or 0
            total_venta += venta
            total_utilidad += t.get('utilidadOrigen') or 0
            total_cantidad += t.get('cantidadOrigen') or 0
            fecha = t.get('fechaTransaccion')
            if fecha:
                por_dia[fecha[:10]] += venta
            por_producto[t.get('codigoProducto')] += venta
            por_vendedor[str(t.get('codigoVendedor'))] += venta
            por_sucursal[str(t.get('codigoSucursal'))] += venta
            por_tipo[t.get('tipoDocumento') or 'SIN TIPO'] += 1

        m = {
            'rango': {'desde': fecha_desde, 'hasta': fecha_hasta},
            'total_transacciones': len(data),
            'total_venta': round(total_venta, 2),
            'total_utilidad': round(total_utilidad, 2),
            'total_cantidad': round(total_cantidad, 2),
            'ticket_promedio': round(total_venta / len(data), 2) if data else 0,
            'por_dia': [{'dia': k, 'valor': round(v, 2)} for k, v in sorted(por_dia.items())],
            'top_productos': _top(por_producto, prod),
            'por_vendedor': _top(por_vendedor, vend),
            'por_sucursal': _top(por_sucursal, suc),
            'por_tipo_documento': dict(por_tipo.most_common()),
        }
        cache.set(key, m, RAW_TTL)
    return m


def _clientes_index():
    """Índice ligero {codigoCliente: {provincia, grupo, estado}} para cruzar con ventas."""
    key = 'insoft:idx:clientes'
    idx = cache.get(key)
    if idx is None:
        data = InsoftAPIClient().get(InsoftEndpoints.CLIENTE)
        idx = {
            str(c.get('codigoCliente')): {
                'provincia': (c.get('provincia') or 'SIN PROVINCIA').strip(),
                'grupo': (c.get('grupoCliente') or 'SIN GRUPO').strip(),
                'estado': (c.get('estadoCliente') or '').upper(),
            }
            for c in data
        }
        cache.set(key, idx, RAW_TTL)
    return idx


def _potencial_por(idx, compradores, campo):
    """Ranking de potencial por un campo (provincia/grupo): clientes vs compradores."""
    clientes_seg = Counter(v[campo] for v in idx.values())
    comp_seg = Counter(idx[c][campo] for c in compradores if c in idx)
    filas = []
    for seg, ctot in clientes_seg.items():
        comp = comp_seg.get(seg, 0)
        filas.append({
            'segmento': seg,
            'clientes': ctot,
            'compradores': comp,
            'sin_comprar': ctot - comp,
            'penetracion': round((comp / ctot * 100), 1) if ctot else 0,
        })
    filas.sort(key=lambda x: x['sin_comprar'], reverse=True)
    return filas[:TOP_N]


def clientes_potenciales(fecha_desde, fecha_hasta, sample_n=1000):
    """Detecta zonas/grupos DESATENDIDOS (muchos clientes, pocas ventas) y estima,
    por MUESTREO aleatorio con intervalo de confianza 95%, la proporción de
    clientes que NO han comprado en el período (= clientes potenciales).
    """
    key = f'insoft:metrics:potencial:{fecha_desde}:{fecha_hasta}:{sample_n}'
    m = cache.get(key)
    if m is None:
        idx = _clientes_index()
        total = len(idx)

        trans = InsoftAPIClient().get(
            InsoftEndpoints.TRANSACCIONES,
            params={'pfecha_desde': fecha_desde, 'pfecha_hasta': fecha_hasta},
        )
        if not isinstance(trans, list):
            trans = []
        compradores = {str(t.get('codigoCliente')) for t in trans}

        # --- Sondeo matemático: muestra aleatoria n con IC 95% ---
        n = min(sample_n, total) if total else 0
        sin_comprar_muestra = 0
        if n:
            muestra = random.sample(list(idx.keys()), n)
            sin_comprar_muestra = sum(1 for c in muestra if c not in compradores)
        p = (sin_comprar_muestra / n) if n else 0
        margen = 1.96 * math.sqrt(p * (1 - p) / n) if n else 0

        m = {
            'rango': {'desde': fecha_desde, 'hasta': fecha_hasta},
            'total_clientes': total,
            'compradores': len(compradores & set(idx.keys())),
            'muestra_n': n,
            'p_sin_comprar': round(p * 100, 1),
            'margen_error': round(margen * 100, 2),
            'ic95': [round((p - margen) * 100, 1), round((p + margen) * 100, 1)],
            'estimado_sin_comprar': round(p * total),
            'potencial_por_provincia': _potencial_por(idx, compradores, 'provincia'),
            'potencial_por_grupo': _potencial_por(idx, compradores, 'grupo'),
        }
        cache.set(key, m, RAW_TTL)
    return m

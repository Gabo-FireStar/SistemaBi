class InsoftEndpoints:
    """Endpoints confirmados de la API de Insoft (todos responden 200)."""
    EMPRESA = 'empresa'
    SUCURSALES = 'sucursales'
    CLIENTE = 'cliente'
    PRODUCTOS = 'productos'      # corregido: antes 'producto' daba 404
    VENDEDOR = 'vendedor'
    INVENTARIO = 'inventario'
    PEDIDOS = 'pedidos'
    TRANSACCIONES = 'transacciones'   # ventas reales; requiere pfecha_desde y pfecha_hasta
    # Detectado pero responde 500 con los parámetros probados:
    # VENTAS = 'ventas'

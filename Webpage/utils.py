"""Utilidades para gestión de carrito y validación de stock."""

from decimal import Decimal
from ropa.models import Ropa, StockPorTalle


def validar_stock(producto_id, talle, cantidad):
    """
    Valida si hay stock suficiente para un producto en un talle específico.
    
    Args:
        producto_id (int): ID del producto
        talle (str): Talle del producto
        cantidad (int): Cantidad solicitada
        
    Returns:
        tuple: (bool, str) - (es_válido, mensaje_error)
    """
    try:
        stock = StockPorTalle.objects.get(ropa_id=producto_id, talle=talle)
        
        if not stock.activo:
            return False, f"Talle {talle} no disponible."
        
        if stock.stock < cantidad:
            return False, f"Stock insuficiente. Disponibles: {stock.stock} unidades"
        
        return True, ""
    
    except StockPorTalle.DoesNotExist:
        return False, f"Talle {talle} no disponible para este producto."


def obtener_talles_disponibles(producto_id):
    """
    Obtiene todos los talles disponibles para un producto.
    
    Args:
        producto_id (int): ID del producto
        
    Returns:
        dict: {talle: stock_cantidad}
    """
    stocks = StockPorTalle.objects.filter(
        ropa_id=producto_id,
        activo=True,
        stock__gt=0
    ).values('talle', 'stock')
    
    return {s['talle']: s['stock'] for s in stocks}


def calcular_total_carrito(carrito_items):
    """
    Calcula el total del carrito.
    
    Args:
        carrito_items (list): Lista de ItemCarrito objects o dicts con {producto, cantidad}
        
    Returns:
        Decimal: Total del carrito
    """
    total = Decimal('0.00')
    
    for item in carrito_items:
        if hasattr(item, 'get_subtotal'):
            # Es un objeto ItemCarrito
            total += item.get_subtotal()
        elif isinstance(item, dict):
            # Es un dict con precio y cantidad
            total += Decimal(str(item.get('precio', 0))) * item.get('cantidad', 1)
    
    return total


def calcular_cantidad_total_carrito(carrito_items):
    """
    Calcula la cantidad total de items en el carrito.
    
    Args:
        carrito_items (list): Lista de ItemCarrito objects o dicts
        
    Returns:
        int: Cantidad total
    """
    total = 0
    for item in carrito_items:
        if hasattr(item, 'cantidad'):
            total += item.cantidad
        elif isinstance(item, dict):
            total += item.get('cantidad', 1)
    return total


def limpiar_carrito_sesion(request):
    """
    Limpia el carrito de sesión.
    
    Args:
        request: Request object de Django
    """
    if 'carrito' in request.session:
        del request.session['carrito']
        request.session.modified = True


def obtener_carrito_sesion(request):
    """
    Obtiene el carrito de sesión (formato antiguo, por backwards compatibility).
    
    Args:
        request: Request object de Django
        
    Returns:
        dict: Carrito del usuario
    """
    return request.session.get('carrito', {})


def obtener_detalles_carrito_sesion(request):
    """
    Obtiene detalles completos del carrito de sesión.
    
    Args:
        request: Request object de Django
        
    Returns:
        dict: {
            'productos': [
                {'producto': Ropa, 'cantidad': int, 'talle': str, 'color': str, 'subtotal': Decimal},
                ...
            ],
            'total': Decimal,
            'cantidad_items': int
        }
    """
    carrito = request.session.get('carrito', {})
    productos = []
    total = Decimal('0.00')
    
    for producto_id, item in carrito.items():
        try:
            producto = Ropa.objects.get(pk=producto_id)
            cantidad = int(item.get('cantidad', 1))
            subtotal = Decimal(str(producto.precio)) * cantidad
            
            total += subtotal
            
            productos.append({
                'producto': producto,
                'cantidad': cantidad,
                'talle': item.get('talle', '-'),
                'color': item.get('color', '-'),
                'subtotal': subtotal,
            })
        except Ropa.DoesNotExist:
            # Producto eliminado, ignorar
            pass
    
    return {
        'productos': productos,
        'total': total,
        'cantidad_items': sum(p['cantidad'] for p in productos),
    }


def procesar_compra(request, nombre, apellido, email, telefono, direccion, 
                   codigo_postal, ciudad, metodo_pago, notas=''):
    """
    Procesa una compra: crea Pedido e ItemPedido, decrementa stock.
    
    Args:
        request: Request object de Django
        nombre, apellido, email, telefono, direccion, codigo_postal, ciudad: str
        metodo_pago: str (opciones en Pedido.PAGO_CHOICES)
        notas: str (opcional)
        
    Returns:
        tuple: (Pedido object, mensaje_error o None)
    """
    from .models import Pedido, ItemCarrito, ItemPedido
    from django.contrib.auth.models import User
    from django.utils.crypto import get_random_string
    
    # Obtener carrito
    carrito = obtener_detalles_carrito_sesion(request)
    if not carrito['productos']:
        return None, "Carrito vacío"
    
    # Validar stock antes de procesar
    carrito_sesion = request.session.get('carrito', {})
    for producto_id, item in carrito_sesion.items():
        es_valido, error = validar_stock(
            producto_id,
            item.get('talle', '-'),
            int(item.get('cantidad', 1))
        )
        if not es_valido:
            return None, error
    
    # Obtener o crear usuario
    if request.user.is_authenticated:
        cliente = request.user
    else:
        # Crear usuario guest
        username = f'guest_{get_random_string(6).lower()}'
        cliente = User.objects.create_user(
            username=username,
            password=get_random_string(12),
            email=email
        )
    
    # Crear pedido
    pedido = Pedido.objects.create(
        cliente=cliente,
        nombre=nombre,
        apellido=apellido,
        email=email,
        telefono=telefono,
        direccion=direccion,
        codigo_postal=codigo_postal,
        ciudad=ciudad,
        metodo_pago=metodo_pago,
        notas=notas,
        total=carrito['total'],
        estado='pendiente',
    )
    
    # Crear items del pedido y decrementar stock
    for item in carrito['productos']:
        producto = item['producto']
        cantidad = item['cantidad']
        
        # Crear ItemPedido
        ItemPedido.objects.create(
            pedido=pedido,
            producto=producto,
            cantidad=cantidad,
            talle=item['talle'],
            color=item['color'],
            precio_unitario=producto.precio,
        )
        
        # Decrementar stock
        try:
            stock = StockPorTalle.objects.get(ropa=producto, talle=item['talle'])
            stock.stock -= cantidad
            stock.save(update_fields=['stock', 'fecha_actualizacion'])
        except StockPorTalle.DoesNotExist:
            pass
    
    # Limpiar carrito
    limpiar_carrito_sesion(request)
    
    return pedido, None

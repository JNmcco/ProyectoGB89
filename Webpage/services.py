"""Servicios de negocio para gestión de carrito y compras."""

from decimal import Decimal
from django.contrib.auth.models import User
from django.db.models import Prefetch
from ropa.models import Ropa, StockPorTalle
from .models import ItemCarrito


class CartService:
    """
    Servicio para gestionar carrito de compras.
    Usa ItemCarrito para usuarios autenticados, sesión para anónimos.
    """
    
    def __init__(self, request):
        self.request = request
        self.user = request.user
        self.session = request.session
    
    def is_authenticated(self):
        """Retorna si el usuario está autenticado."""
        return self.user.is_authenticated
    
    def add_item(self, producto_id, cantidad, talle, color=''):
        """
        Agrega item al carrito.
        
        Args:
            producto_id (int): ID del producto
            cantidad (int): Cantidad
            talle (str): Talle (ej: M, L, XL)
            color (str): Color (opcional)
            
        Returns:
            tuple: (bool, str) - (éxito, mensaje)
        """
        # Validar stock
        try:
            stock = StockPorTalle.objects.get(ropa_id=producto_id, talle=talle)
            
            if not stock.activo:
                return False, f"Talle {talle} no disponible"
            
            if stock.stock < cantidad:
                return False, f"Stock insuficiente. Disponibles: {stock.stock}"
        
        except StockPorTalle.DoesNotExist:
            return False, f"Talle {talle} no disponible para este producto"
        
        # Verificar que el producto existe y está activo
        try:
            producto = Ropa.objects.get(pk=producto_id, activo=True)
        except Ropa.DoesNotExist:
            return False, "Producto no disponible"
        
        if self.is_authenticated():
            # Usuario autenticado: usar ItemCarrito
            item, created = ItemCarrito.objects.get_or_create(
                usuario=self.user,
                producto=producto,
                talle=talle,
                color=color,
                defaults={'cantidad': cantidad}
            )
            
            if not created:
                # Actualizar cantidad
                nueva_cantidad = item.cantidad + cantidad
                
                # Validar nueva cantidad
                if stock.stock < nueva_cantidad:
                    return False, f"Stock insuficiente. Máximo disponible: {stock.stock}"
                
                item.cantidad = nueva_cantidad
                item.save()
        else:
            # Usuario anónimo: usar sesión
            carrito = self.session.get('carrito', {})
            producto_key = str(producto_id)
            
            if producto_key in carrito:
                # Verificar cantidad total
                nueva_cantidad = int(carrito[producto_key].get('cantidad', 0)) + cantidad
                if stock.stock < nueva_cantidad:
                    return False, f"Stock insuficiente. Máximo disponible: {stock.stock}"
                carrito[producto_key]['cantidad'] = nueva_cantidad
            else:
                carrito[producto_key] = {
                    'cantidad': cantidad,
                    'talle': talle,
                    'color': color,
                }
            
            self.session['carrito'] = carrito
            self.session.modified = True
        
        return True, f"✅ {producto.nombre} agregado al carrito"
    
    def remove_item(self, producto_id, talle='M', color=''):
        """
        Elimina un item del carrito.
        
        Args:
            producto_id (int): ID del producto
            talle (str): Talle (para ItemCarrito)
            color (str): Color (para ItemCarrito)
            
        Returns:
            bool: True si se eliminó, False si no existía
        """
        if self.is_authenticated():
            try:
                ItemCarrito.objects.get(
                    usuario=self.user,
                    producto_id=producto_id,
                    talle=talle,
                    color=color
                ).delete()
                return True
            except ItemCarrito.DoesNotExist:
                return False
        else:
            carrito = self.session.get('carrito', {})
            if str(producto_id) in carrito:
                del carrito[str(producto_id)]
                self.session['carrito'] = carrito
                self.session.modified = True
                return True
            return False
    
    def update_quantity(self, producto_id, nueva_cantidad, talle='M', color=''):
        """
        Actualiza la cantidad de un item.
        
        Args:
            producto_id (int): ID del producto
            nueva_cantidad (int): Nueva cantidad
            talle (str): Talle
            color (str): Color
            
        Returns:
            tuple: (bool, str) - (éxito, mensaje)
        """
        if nueva_cantidad < 1:
            return self.remove_item(producto_id, talle, color)
        
        # Validar stock
        try:
            stock = StockPorTalle.objects.get(ropa_id=producto_id, talle=talle)
            if stock.stock < nueva_cantidad:
                return False, f"Stock insuficiente. Disponibles: {stock.stock}"
        except StockPorTalle.DoesNotExist:
            return False, "Talle no disponible"
        
        if self.is_authenticated():
            try:
                item = ItemCarrito.objects.get(
                    usuario=self.user,
                    producto_id=producto_id,
                    talle=talle,
                    color=color
                )
                item.cantidad = nueva_cantidad
                item.save()
                return True, "Cantidad actualizada"
            except ItemCarrito.DoesNotExist:
                return False, "Item no encontrado"
        else:
            carrito = self.session.get('carrito', {})
            if str(producto_id) in carrito:
                carrito[str(producto_id)]['cantidad'] = nueva_cantidad
                self.session['carrito'] = carrito
                self.session.modified = True
                return True, "Cantidad actualizada"
            return False, "Item no encontrado"
    
    def get_items(self):
        """
        Retorna todos los items del carrito.
        
        Returns:
            list: Items con detalles {producto, cantidad, talle, color, subtotal, item_id}
        """
        items = []
        
        if self.is_authenticated():
            # Desde ItemCarrito
            carrito_items = ItemCarrito.objects.filter(
                usuario=self.user
            ).select_related('producto').order_by('-agregado')
            
            for item in carrito_items:
                items.append({
                    'item_id': item.id,
                    'producto': item.producto,
                    'cantidad': item.cantidad,
                    'talle': item.talle,
                    'color': item.color,
                    'subtotal': item.get_subtotal(),
                    'carrito_item': item,
                })
        else:
            # Desde sesión
            carrito_sesion = self.session.get('carrito', {})
            
            for producto_id, item_data in carrito_sesion.items():
                try:
                    producto = Ropa.objects.get(pk=producto_id)
                    cantidad = int(item_data.get('cantidad', 1))
                    subtotal = Decimal(str(producto.precio)) * cantidad
                    
                    items.append({
                        'item_id': int(producto_id),
                        'producto': producto,
                        'cantidad': cantidad,
                        'talle': item_data.get('talle', '-'),
                        'color': item_data.get('color', '-'),
                        'subtotal': subtotal,
                        'carrito_item': None,
                    })
                except Ropa.DoesNotExist:
                    # Producto eliminado, ignorar
                    pass
        
        return items
    
    def get_total(self):
        """
        Calcula el total del carrito.
        
        Returns:
            Decimal: Total en pesos
        """
        total = Decimal('0.00')
        for item in self.get_items():
            total += item['subtotal']
        return total
    
    def get_total_items(self):
        """
        Calcula la cantidad total de items.
        
        Returns:
            int: Cantidad total
        """
        total = 0
        for item in self.get_items():
            total += item['cantidad']
        return total
    
    def clear(self):
        """Limpia el carrito completamente."""
        if self.is_authenticated():
            ItemCarrito.objects.filter(usuario=self.user).delete()
        else:
            if 'carrito' in self.session:
                del self.session['carrito']
                self.session.modified = True
    
    def is_empty(self):
        """Retorna si el carrito está vacío."""
        return len(self.get_items()) == 0
    
    def validate_all_stock(self):
        """
        Valida que todo el carrito tenga stock disponible.
        
        Returns:
            tuple: (bool, str) - (es_válido, mensaje_error)
        """
        for item in self.get_items():
            try:
                stock = StockPorTalle.objects.get(
                    ropa_id=item['producto'].id,
                    talle=item['talle']
                )
                
                if not stock.activo or stock.stock < item['cantidad']:
                    return False, f"Stock insuficiente para {item['producto'].nombre} (talle {item['talle']})"
            
            except StockPorTalle.DoesNotExist:
                return False, f"Talle {item['talle']} no disponible para {item['producto'].nombre}"
        
        return True, ""
    
    def get_carrito_dict(self):
        """
        Retorna un diccionario con todos los detalles del carrito.
        Útil para pasar a templates.
        
        Returns:
            dict: {
                'items': [...],
                'total': Decimal,
                'cantidad_items': int,
                'is_empty': bool,
                'es_autenticado': bool
            }
        """
        items = self.get_items()
        return {
            'items': items,
            'total': self.get_total(),
            'cantidad_items': self.get_total_items(),
            'is_empty': len(items) == 0,
            'es_autenticado': self.is_authenticated(),
        }

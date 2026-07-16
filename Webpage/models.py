from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, RegexValidator
from decimal import Decimal


class Pedido(models.Model):
    """Modelo de pedido de compra."""
    
    STATUS_CHOICES = [
        ('pendiente', 'Pendiente de Confirmación'),
        ('confirmado', 'Confirmado'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]
    
    PAGO_CHOICES = [
        ('transferencia', 'Transferencia Bancaria'),
        ('tarjeta', 'Tarjeta de Crédito'),
        ('efectivo', 'Efectivo en Sucursal'),
        ('mercadopago', 'Mercado Pago'),
    ]
    
    cliente = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pedidos',
        help_text="Usuario que realiza la compra"
    )
    nombre = models.CharField(
        max_length=100,
        help_text="Nombre del destinatario"
    )
    apellido = models.CharField(
        max_length=100,
        help_text="Apellido del destinatario"
    )
    email = models.EmailField(
        help_text="Email para notificaciones"
    )
    telefono = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?[0-9\-\s\(\)]{7,20}$',
                message='Ingrese un teléfono válido',
            )
        ],
        help_text="Teléfono de contacto"
    )
    direccion = models.CharField(
        max_length=255,
        help_text="Dirección de envío"
    )
    codigo_postal = models.CharField(
        max_length=10,
        blank=True,
        help_text="Código postal"
    )
    ciudad = models.CharField(
        max_length=100,
        blank=True,
        help_text="Ciudad"
    )
    metodo_pago = models.CharField(
        max_length=20,
        choices=PAGO_CHOICES,
        default='transferencia',
        help_text="Método de pago elegido"
    )
    estado = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pendiente',
        db_index=True,
        help_text="Estado del pedido"
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Monto total del pedido"
    )
    notas = models.TextField(
        blank=True,
        help_text="Notas adicionales del cliente"
    )
    creado = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación del pedido"
    )
    actualizado = models.DateTimeField(
        auto_now=True,
        help_text="Última actualización"
    )

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ['-creado']

    def __str__(self):
        return f'Pedido #{self.pk} - {self.nombre} {self.apellido} ({self.estado})'

    def get_total_cost(self):
        """Calcula el costo total sumando todos los items."""
        return sum(item.get_subtotal() for item in self.items.all())

    def get_total_items(self):
        """Retorna cantidad total de artículos en el pedido."""
        return sum(item.cantidad for item in self.items.all())

    def marcar_como_enviado(self):
        """Cambiar estado a enviado."""
        self.estado = 'enviado'
        self.save(update_fields=['estado', 'actualizado'])

    def marcar_como_entregado(self):
        """Cambiar estado a entregado."""
        self.estado = 'entregado'
        self.save(update_fields=['estado', 'actualizado'])

    def cancelar(self):
        """Cancelar el pedido."""
        self.estado = 'cancelado'
        self.save(update_fields=['estado', 'actualizado'])


class ItemPedido(models.Model):
    """Artículo individual dentro de un pedido."""
    
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='items',
        help_text="Pedido asociado"
    )
    producto = models.ForeignKey(
        'ropa.Ropa',
        on_delete=models.PROTECT,
        help_text="Producto comprado"
    )
    cantidad = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Cantidad de unidades"
    )
    talle = models.CharField(
        max_length=10,
        help_text="Talle seleccionado"
    )
    color = models.CharField(
        max_length=30,
        help_text="Color seleccionado"
    )
    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Precio por unidad al momento de la compra"
    )

    class Meta:
        verbose_name = "Artículo de Pedido"
        verbose_name_plural = "Artículos de Pedido"
        ordering = ['pedido', 'producto']

    def __str__(self):
        return f'{self.producto.nombre} (T:{self.talle}, C:{self.color}) x{self.cantidad}'

    def get_subtotal(self):
        """Calcula el subtotal: precio_unitario * cantidad."""
        return self.precio_unitario * self.cantidad


class ItemCarrito(models.Model):
    """Artículo en carrito de compras persistente (no en sesión)."""
    
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='carrito_items',
        help_text="Usuario dueño del carrito"
    )
    producto = models.ForeignKey(
        'ropa.Ropa',
        on_delete=models.CASCADE,
        help_text="Producto en carrito"
    )
    cantidad = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Cantidad de unidades"
    )
    talle = models.CharField(
        max_length=10,
        help_text="Talle seleccionado"
    )
    color = models.CharField(
        max_length=30,
        blank=True,
        help_text="Color seleccionado"
    )
    agregado = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha cuando fue agregado al carrito"
    )
    actualizado = models.DateTimeField(
        auto_now=True,
        help_text="Última actualización"
    )

    class Meta:
        verbose_name = "Artículo del Carrito"
        verbose_name_plural = "Artículos del Carrito"
        unique_together = ('usuario', 'producto', 'talle', 'color')
        ordering = ['-agregado']

    def __str__(self):
        return f'{self.usuario.username} - {self.producto.nombre} (T:{self.talle}) x{self.cantidad}'

    def get_subtotal(self):
        """Calcula el subtotal: precio producto * cantidad."""
        return self.producto.precio * self.cantidad

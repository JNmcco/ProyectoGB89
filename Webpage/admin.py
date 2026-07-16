from django.contrib import admin
from .models import Pedido, ItemPedido, ItemCarrito


class ItemPedidoInline(admin.TabularInline):
    """Editar artículos de un pedido dentro de PedidoAdmin."""
    model = ItemPedido
    fields = ('producto', 'cantidad', 'talle', 'color', 'precio_unitario', 'subtotal_display')
    readonly_fields = ('subtotal_display',)
    extra = 1
    
    def subtotal_display(self, obj):
        """Mostrar subtotal calculado."""
        return f"${obj.get_subtotal()}"
    subtotal_display.short_description = "Subtotal"


class ItemCarritoInline(admin.TabularInline):
    """Visualizar carritos asociados a un usuario."""
    model = ItemCarrito
    fields = ('producto', 'cantidad', 'talle', 'color', 'agregado')
    readonly_fields = ('agregado', 'actualizado')
    extra = 0
    can_delete = True


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    """Admin customizado para Pedidos."""
    
    list_display = ('id_display', 'cliente_display', 'email', 'estado', 'total', 'metodo_pago', 'creado')
    list_filter = ('estado', 'metodo_pago', 'creado', 'actualizado')
    search_fields = ('nombre', 'apellido', 'email', 'id')
    readonly_fields = ('creado', 'actualizado', 'total_calculado')
    date_hierarchy = 'creado'
    
    fieldsets = (
        ('Información del Cliente', {
            'fields': ('cliente', 'nombre', 'apellido', 'email', 'telefono')
        }),
        ('Dirección de Envío', {
            'fields': ('direccion', 'codigo_postal', 'ciudad')
        }),
        ('Compra', {
            'fields': ('estado', 'metodo_pago', 'total', 'total_calculado', 'notas')
        }),
        ('Timestamps', {
            'fields': ('creado', 'actualizado'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [ItemPedidoInline]
    actions = ['marcar_como_enviado', 'marcar_como_entregado', 'cancelar_pedido']
    
    def id_display(self, obj):
        """Mostrar ID con formato."""
        return f"#{obj.pk}"
    id_display.short_description = "ID Pedido"
    
    def cliente_display(self, obj):
        """Mostrar nombre completo del cliente."""
        return f"{obj.nombre} {obj.apellido}"
    cliente_display.short_description = "Cliente"
    
    def total_calculado(self, obj):
        """Mostrar total calculado desde items."""
        total = obj.get_total_cost()
        items = obj.get_total_items()
        return f"${total} ({items} artículos)"
    total_calculado.short_description = "Total Recalculado"
    
    @admin.action(description="Marcar como Enviado")
    def marcar_como_enviado(self, request, queryset):
        """Action para marcar pedidos como enviados."""
        updated = queryset.filter(estado__in=['pendiente', 'confirmado']).update(estado='enviado')
        self.message_user(request, f"{updated} pedidos marcados como enviados.")
    
    @admin.action(description="Marcar como Entregado")
    def marcar_como_entregado(self, request, queryset):
        """Action para marcar pedidos como entregados."""
        updated = queryset.filter(estado__in=['enviado']).update(estado='entregado')
        self.message_user(request, f"{updated} pedidos marcados como entregados.")
    
    @admin.action(description="Cancelar Pedido")
    def cancelar_pedido(self, request, queryset):
        """Action para cancelar pedidos."""
        updated = queryset.exclude(estado='cancelado').update(estado='cancelado')
        self.message_user(request, f"{updated} pedidos cancelados.")


@admin.register(ItemPedido)
class ItemPedidoAdmin(admin.ModelAdmin):
    """Admin para visualizar items de pedidos."""
    
    list_display = ('pedido', 'producto', 'cantidad', 'talle', 'color', 'precio_unitario', 'subtotal')
    list_filter = ('pedido__estado', 'pedido__creado', 'talle')
    search_fields = ('pedido__id', 'pedido__email', 'producto__nombre')
    readonly_fields = ('subtotal',)
    
    fieldsets = (
        ('Pedido', {
            'fields': ('pedido',)
        }),
        ('Producto', {
            'fields': ('producto', 'talle', 'color')
        }),
        ('Cantidad y Precio', {
            'fields': ('cantidad', 'precio_unitario', 'subtotal')
        }),
    )
    
    def subtotal(self, obj):
        """Mostrar subtotal calculado."""
        return f"${obj.get_subtotal()}"
    subtotal.short_description = "Subtotal"


@admin.register(ItemCarrito)
class ItemCarritoAdmin(admin.ModelAdmin):
    """Admin para gestionar carritos de compra."""
    
    list_display = ('usuario', 'producto', 'cantidad', 'talle', 'color', 'agregado', 'actualizado')
    list_filter = ('usuario', 'agregado', 'actualizado')
    search_fields = ('usuario__username', 'usuario__email', 'producto__nombre')
    readonly_fields = ('agregado', 'actualizado', 'subtotal')
    date_hierarchy = 'agregado'
    
    fieldsets = (
        ('Usuario', {
            'fields': ('usuario',)
        }),
        ('Producto', {
            'fields': ('producto', 'talle', 'color', 'cantidad')
        }),
        ('Totales', {
            'fields': ('subtotal',),
        }),
        ('Timestamps', {
            'fields': ('agregado', 'actualizado'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['limpiar_carritos_viejos']
    
    def subtotal(self, obj):
        """Mostrar subtotal del item."""
        return f"${obj.get_subtotal()}"
    subtotal.short_description = "Subtotal"
    
    @admin.action(description="Limpiar carritos sin actualizar hace 30 días")
    def limpiar_carritos_viejos(self, request, queryset):
        """Action para limpiar carritos viejos."""
        from django.utils import timezone
        from datetime import timedelta
        
        cutoff_date = timezone.now() - timedelta(days=30)
        deleted, _ = ItemCarrito.objects.filter(actualizado__lt=cutoff_date).delete()
        self.message_user(request, f"{deleted} items de carritos viejos eliminados.")

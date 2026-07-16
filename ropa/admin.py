from django.contrib import admin
from .models import Ropa, Abrigo, Remera, Pantalon, Mameluco, StockPorTalle, ImagenProducto


class StockPorTalleInline(admin.TabularInline):
    """Editar stock por talle dentro de RopaAdmin."""
    model = StockPorTalle
    fields = ('talle', 'stock', 'activo', 'fecha_actualizacion')
    readonly_fields = ('fecha_actualizacion',)
    extra = 1
    ordering = ('talle',)


class ImagenProductoInline(admin.TabularInline):
    """Editar imágenes dentro de RopaAdmin."""
    model = ImagenProducto
    fields = ('imagen', 'descripcion', 'es_principal', 'orden', 'activo')
    extra = 3  # Permitir agregar 3 imágenes a la vez
    ordering = ('orden', 'fecha_creacion')


@admin.register(Ropa)
class RopaAdmin(admin.ModelAdmin):
    """Admin customizado para Ropa."""
    
    list_display = ('nombre', 'Nroarticulo', 'categoria', 'precio', 'stock_total_display', 'activo', 'fecha_actualizacion')
    list_filter = ('categoria', 'activo', 'fecha_actualizacion', 'precio')
    search_fields = ('nombre', 'Nroarticulo', 'descripcion')
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion', 'stock_total_display')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'Nroarticulo', 'categoria', 'activo')
        }),
        ('Descripción y Precio', {
            'fields': ('descripcion', 'precio', 'imagen', 'colores_disponibles')
        }),
        ('Timestamps', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [StockPorTalleInline, ImagenProductoInline]
    
    def stock_total_display(self, obj):
        """Mostrar stock total en list_display."""
        total = obj.stock_total()
        return f"{total} unidades" if total else "Sin stock"
    stock_total_display.short_description = "Stock Total"


@admin.register(StockPorTalle)
class StockPorTalleAdmin(admin.ModelAdmin):
    """Admin para visualizar stock por talle."""
    
    list_display = ('ropa', 'talle', 'stock', 'disponible_display', 'fecha_actualizacion')
    list_filter = ('activo', 'talle', 'fecha_actualizacion')
    search_fields = ('ropa__nombre',)
    readonly_fields = ('fecha_actualizacion',)
    
    fieldsets = (
        ('Producto y Talle', {
            'fields': ('ropa', 'talle')
        }),
        ('Stock', {
            'fields': ('stock', 'activo')
        }),
        ('Timestamps', {
            'fields': ('fecha_actualizacion',),
            'classes': ('collapse',)
        }),
    )
    
    def disponible_display(self, obj):
        """Mostrar disponibilidad."""
        if obj.disponible():
            return "✅ Disponible"
        return "❌ No disponible"
    disponible_display.short_description = "Disponibilidad"


# Admin para modelos heredados (Abrigo, Remera, Pantalon, Mameluco)
@admin.register(Abrigo)
class AbrigoAdmin(RopaAdmin):
    """Admin para Abrigos."""
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(categoria='abrigo')


@admin.register(Remera)
class RemeraAdmin(RopaAdmin):
    """Admin para Remeras."""
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(categoria='remera')


@admin.register(Pantalon)
class PantalonAdmin(RopaAdmin):
    """Admin para Pantalones."""
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(categoria='pantalon')


@admin.register(Mameluco)
class MamelucoAdmin(RopaAdmin):
    """Admin para Mamelucos."""
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(categoria='mameluco')


@admin.register(ImagenProducto)
class ImagenProductoAdmin(admin.ModelAdmin):
    """Admin para gestionar galerías de imágenes."""
    
    list_display = ('producto', 'descripcion', 'es_principal', 'orden', 'activo', 'fecha_creacion')
    list_filter = ('es_principal', 'activo', 'fecha_creacion')
    search_fields = ('producto__nombre', 'descripcion')
    readonly_fields = ('fecha_creacion',)
    ordering = ('producto', 'orden')
    
    fieldsets = (
        ('Producto e Imagen', {
            'fields': ('producto', 'imagen')
        }),
        ('Información', {
            'fields': ('descripcion', 'es_principal', 'orden', 'activo')
        }),
        ('Timestamps', {
            'fields': ('fecha_creacion',),
            'classes': ('collapse',)
        }),
    )

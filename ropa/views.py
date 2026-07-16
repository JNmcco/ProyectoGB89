from django.views.generic import ListView, DetailView
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Ropa, StockPorTalle
from .forms import RopaFilterForm, CarritoItemForm


class ProductoListView(ListView):
    """Vista para listar productos con filtrado y búsqueda."""
    
    model = Ropa
    template_name = 'ropa/producto_list.html'
    context_object_name = 'productos'
    paginate_by = 12
    
    def get_queryset(self):
        """Retorna queryset filtrado según búsqueda."""
        queryset = Ropa.objects.filter(activo=True).prefetch_related('stocks')
        
        # Aplicar filtros si hay formulario válido
        form = self.get_form()
        if form.is_valid():
            queryset = form.get_filtered_queryset(queryset)
        
        return queryset.order_by('-fecha_actualizacion')
    
    def get_form(self):
        """Obtener y validar formulario de filtrado."""
        form = RopaFilterForm(self.request.GET or None)
        return form
    
    def get_context_data(self, **kwargs):
        """Agregar formulario al contexto."""
        context = super().get_context_data(**kwargs)
        context['form'] = self.get_form()
        context['total_productos'] = self.get_queryset().count()
        return context


class ProductoDetailView(DetailView):
    """Vista para detalle de producto."""
    
    model = Ropa
    template_name = 'ropa/producto_detail.html'
    context_object_name = 'producto'
    
    def get_queryset(self):
        """Solo mostrar productos activos."""
        return Ropa.objects.filter(activo=True).prefetch_related('stocks')
    
    def get_context_data(self, **kwargs):
        """Agregar stock disponible, imágenes y formulario al contexto."""
        context = super().get_context_data(**kwargs)
        producto = self.get_object()
        
        # Obtener stock por talle
        stock_disponible = StockPorTalle.objects.filter(
            ropa=producto,
            activo=True
        ).values('talle', 'stock').order_by('talle')
        
        # Obtener imágenes activas ordenadas
        imagenes_activas = producto.imagenes.filter(activo=True).order_by('orden', 'fecha_creacion')
        
        context['stock_disponible'] = stock_disponible
        context['imagenes_activas'] = imagenes_activas
        context['form'] = CarritoItemForm(producto=producto)
        context['talles_html'] = self._get_talles_html(stock_disponible)
        
        return context
    
    def _get_talles_html(self, stock_disponible):
        """Generar HTML de talles disponibles."""
        talles = {}
        for item in stock_disponible:
            if item['stock'] > 0:
                talles[item['talle']] = item['stock']
        return talles

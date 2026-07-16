from django.views.generic import TemplateView, CreateView, FormView, View
from django.views.generic.detail import DetailView
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.http import JsonResponse, HttpResponseRedirect
from django.shortcuts import redirect, get_object_or_404, render
from django.urls import reverse_lazy
from django.db.models import Prefetch
from django.contrib import messages

from ropa.models import Ropa, StockPorTalle
from ropa.forms import CarritoItemForm
from .models import Pedido, ItemPedido, ItemCarrito
from .forms import RegistroForm, CheckoutForm, CarritoUpdateForm
from .services import CartService
from .utils import procesar_compra


class HomeView(TemplateView):
    """Vista de inicio/homepage."""
    
    template_name = 'Webpage/home.html'
    
    def get_context_data(self, **kwargs):
        """Agregar productos destacados al contexto."""
        context = super().get_context_data(**kwargs)
        
        # Productos destacados (últimos 3)
        productos_destacados = Ropa.objects.filter(
            activo=True
        ).prefetch_related('stocks').order_by('-fecha_creacion')[:3]
        
        # Categorías
        categorias = [
            {"nombre": "Abrigos", "detalle": "Para el clima y el estilo diario.", "id": "abrigo"},
            {"nombre": "Remeras", "detalle": "Diseños versátiles para cualquier ocasión.", "id": "remera"},
            {"nombre": "Pantalones", "detalle": "Cortes modernos y cómodos.", "id": "pantalon"},
        ]
        
        context['productos_destacados'] = productos_destacados
        context['categorias'] = categorias
        
        return context


# Hereda de ropa.views.ProductoListView
class CatalogoView(TemplateView):
    """Vista de catálogo (redirige a ProductoListView de ropa)."""
    
    template_name = 'Webpage/catalogo.html'
    
    def get_context_data(self, **kwargs):
        """Agregar productos y categorías."""
        context = super().get_context_data(**kwargs)
        
        # Filtro opcional por categoría
        categoria = self.request.GET.get('categoria', '')
        queryset = Ropa.objects.filter(activo=True)
        
        if categoria:
            queryset = queryset.filter(categoria=categoria)
        
        productos = queryset.prefetch_related('stocks').order_by('-fecha_actualizacion')
        
        context['productos'] = productos
        context['categoria_seleccionada'] = categoria
        
        return context


class ProductoDetailView(DetailView):
    """Vista de detalle de producto."""
    
    model = Ropa
    template_name = 'Webpage/producto_detalle.html'
    context_object_name = 'producto'
    
    def get_queryset(self):
        """Solo mostrar productos activos."""
        return Ropa.objects.filter(activo=True).prefetch_related('stocks')
    
    def get_context_data(self, **kwargs):
        """Agregar formulario de carrito y stock disponible."""
        context = super().get_context_data(**kwargs)
        producto = self.get_object()
        
        # Stock disponible por talle
        stocks = StockPorTalle.objects.filter(
            ropa=producto,
            activo=True
        ).values('talle', 'stock').order_by('talle')
        
        context['talles'] = [
            {'talle': s['talle'], 'stock': s['stock']}
            for s in stocks if s['stock'] > 0
        ]
        context['form'] = CarritoItemForm(producto=producto)
        context['colores'] = [
            c.strip() for c in producto.colores_disponibles.split(',')
        ] if producto.colores_disponibles else []
        
        return context


@method_decorator(login_required(login_url='cart:login'), name='dispatch')
class CarritoDetailView(TemplateView):
    """Vista para mostrar carrito del usuario."""
    
    template_name = 'Webpage/carrito.html'
    
    def get_context_data(self, **kwargs):
        """Obtener detalles del carrito desde CartService."""
        context = super().get_context_data(**kwargs)
        cart = CartService(self.request)
        context.update(cart.get_carrito_dict())
        return context


class AgregarAlCarritoView(View):
    """Vista para agregar artículos al carrito."""
    
    def post(self, request, producto_id):
        """Agregar producto al carrito."""
        producto = get_object_or_404(Ropa, pk=producto_id, activo=True)
        
        form = CarritoItemForm(producto=producto, data=request.POST)
        if form.is_valid():
            cantidad = form.cleaned_data['cantidad']
            talle = form.cleaned_data['talle']
            color = form.cleaned_data.get('color', '-')
            
            # Usar CartService
            cart = CartService(request)
            exito, mensaje = cart.add_item(producto_id, cantidad, talle, color)
            
            if exito:
                messages.success(request, mensaje)
                return redirect('cart:carrito')
            else:
                messages.error(request, mensaje)
                return redirect('shop:producto-detail', pk=producto_id)
        
        messages.error(request, "Error en el formulario")
        return redirect('shop:producto-detail', pk=producto_id)


class CheckoutView(FormView):
    """Vista para checkout/compra."""
    
    template_name = 'Webpage/checkout.html'
    form_class = CheckoutForm
    success_url = reverse_lazy('cart:compra-exitosa')
    
    def get_context_data(self, **kwargs):
        """Agregar resumen del carrito."""
        context = super().get_context_data(**kwargs)
        cart = CartService(self.request)
        
        if cart.is_empty():
            messages.warning(self.request, 'Carrito vacío')
        
        context.update(cart.get_carrito_dict())
        context['usuario_autenticado'] = self.request.user.is_authenticated
        
        if self.request.user.is_authenticated:
            context['form'].initial = {
                'email': self.request.user.email,
            }
        
        return context
    
    def form_valid(self, form):
        """Procesar compra cuando formulario es válido."""
        cart = CartService(self.request)
        
        if cart.is_empty():
            messages.error(self.request, 'Carrito vacío')
            return redirect('cart:carrito')
        
        # Validar stock antes de procesar
        es_valido, error = cart.validate_all_stock()
        if not es_valido:
            messages.error(self.request, f"Error: {error}")
            return redirect('cart:carrito')
        
        # Procesar compra
        pedido, error = procesar_compra(
            self.request,
            nombre=form.cleaned_data['nombre'],
            apellido=form.cleaned_data['apellido'],
            email=form.cleaned_data['email'],
            telefono=form.cleaned_data['telefono'],
            direccion=form.cleaned_data['direccion'],
            codigo_postal=form.cleaned_data.get('codigo_postal', ''),
            ciudad=form.cleaned_data.get('ciudad', ''),
            metodo_pago=form.cleaned_data['metodo_pago'],
            notas=form.cleaned_data.get('notas', ''),
        )
        
        if error:
            messages.error(self.request, f"Error: {error}")
            return redirect('cart:checkout')
        
        # Limpiar carrito
        cart.clear()
        
        # Guardar ID de pedido en sesión
        self.request.session['pedido_id'] = pedido.id
        
        return redirect('cart:compra-exitosa')


class CompraExitosaView(TemplateView):
    """Vista de confirmación de compra."""
    
    template_name = 'Webpage/compra_exitosa.html'
    
    def get_context_data(self, **kwargs):
        """Obtener pedido creado."""
        context = super().get_context_data(**kwargs)
        
        pedido_id = self.request.session.get('pedido_id')
        if pedido_id:
            try:
                pedido = Pedido.objects.get(pk=pedido_id)
                context['pedido'] = pedido
                context['items'] = pedido.items.all()
                # Limpiar sesión
                if 'pedido_id' in self.request.session:
                    del self.request.session['pedido_id']
            except Pedido.DoesNotExist:
                pass
        
        return context


class RegistroView(CreateView):
    """Vista para registro de usuario."""
    
    form_class = RegistroForm
    template_name = 'Webpage/registro.html'
    success_url = reverse_lazy('cart:home')
    
    def form_valid(self, form):
        """Usuario registrado y autenticado."""
        user = form.save()
        from django.contrib.auth import login
        login(self.request, user)
        messages.success(self.request, "✅ Registro exitoso!")
        return super().form_valid(form)


class LoginView(DjangoLoginView):
    """Vista para login de usuario."""
    
    template_name = 'Webpage/login.html'
    success_url = reverse_lazy('cart:home')


class LogoutView(View):
    """Vista para logout de usuario."""
    
    def get(self, request):
        """Logout y redirigir."""
        logout(request)
        messages.success(request, "✅ Sesión cerrada")
        return redirect('cart:home')

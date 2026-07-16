from django import forms
from .models import Ropa, StockPorTalle


class RopaFilterForm(forms.Form):
    """Formulario para filtrar y buscar prendas."""
    
    nombre = forms.CharField(
        required=False,
        label="Buscar por nombre",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre del producto',
        })
    )
    
    categoria = forms.ChoiceField(
        required=False,
        label="Categoría",
        choices=[('', '--- Todas las categorías ---')] + Ropa.CATEGORIA_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )
    
    precio_min = forms.DecimalField(
        required=False,
        label="Precio mínimo",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0.00',
            'step': '0.01',
        })
    )
    
    precio_max = forms.DecimalField(
        required=False,
        label="Precio máximo",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '9999.99',
            'step': '0.01',
        })
    )
    
    activo = forms.ChoiceField(
        required=False,
        label="Disponibilidad",
        choices=[
            ('', '--- Todos ---'),
            ('activo', 'Disponibles'),
            ('inactivo', 'No disponibles'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )
    
    ordering = forms.ChoiceField(
        required=False,
        label="Ordenar por",
        choices=[
            ('nombre', 'Nombre (A-Z)'),
            ('-nombre', 'Nombre (Z-A)'),
            ('precio', 'Precio (Menor)'),
            ('-precio', 'Precio (Mayor)'),
            ('-fecha_actualizacion', 'Más Recientes'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )
    
    def get_filtered_queryset(self, queryset=None):
        """Retorna un QuerySet filtrado según los datos del formulario."""
        if queryset is None:
            queryset = Ropa.objects.all()
        
        # Filtro por nombre
        if self.cleaned_data.get('nombre'):
            queryset = queryset.filter(nombre__icontains=self.cleaned_data['nombre'])
        
        # Filtro por categoría
        if self.cleaned_data.get('categoria'):
            queryset = queryset.filter(categoria=self.cleaned_data['categoria'])
        
        # Filtro por rango de precio
        if self.cleaned_data.get('precio_min') is not None:
            queryset = queryset.filter(precio__gte=self.cleaned_data['precio_min'])
        
        if self.cleaned_data.get('precio_max') is not None:
            queryset = queryset.filter(precio__lte=self.cleaned_data['precio_max'])
        
        # Filtro por disponibilidad
        activo_filter = self.cleaned_data.get('activo')
        if activo_filter == 'activo':
            queryset = queryset.filter(activo=True)
        elif activo_filter == 'inactivo':
            queryset = queryset.filter(activo=False)
        
        # Ordenamiento
        ordering = self.cleaned_data.get('ordering')
        if ordering:
            queryset = queryset.order_by(ordering)
        else:
            queryset = queryset.order_by('-fecha_actualizacion')
        
        return queryset


class CarritoItemForm(forms.Form):
    """Formulario para agregar artículos al carrito."""
    
    cantidad = forms.IntegerField(
        min_value=1,
        max_value=100,
        required=True,
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-sm',
            'value': 1,
            'style': 'width: 100px;',
        })
    )
    
    talle = forms.ChoiceField(
        required=True,
        label="Talle",
        widget=forms.Select(attrs={
            'class': 'form-control form-control-sm',
        })
    )
    
    color = forms.CharField(
        required=False,
        label="Color",
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-sm',
            'placeholder': 'Ej: Rojo, Azul, etc.',
        })
    )
    
    def __init__(self, producto=None, *args, **kwargs):
        """Inicializa el formulario con talles disponibles del producto."""
        super().__init__(*args, **kwargs)
        
        if producto:
            # Obtener talles disponibles
            stock_disponible = StockPorTalle.objects.filter(
                ropa=producto,
                stock__gt=0,
                activo=True
            ).values_list('talle', flat=True)
            
            talle_choices = [
                talle
                for talle in StockPorTalle.TALLE_CHOICES
                if talle[0] in stock_disponible
            ]
            
            self.fields['talle'].choices = talle_choices
            
            # Pre-llenar colores disponibles
            if producto.colores_disponibles:
                colores = [c.strip() for c in producto.colores_disponibles.split(',')]
                self.fields['color'].widget.attrs['placeholder'] = f"Ej: {', '.join(colores[:3])}"
    
    def clean(self):
        """Validación adicional del formulario."""
        cleaned_data = super().clean()
        
        # Validar que talle esté seleccionado
        if not cleaned_data.get('talle'):
            raise forms.ValidationError("Debes seleccionar un talle.")
        
        # Validar cantidad
        cantidad = cleaned_data.get('cantidad')
        if cantidad and cantidad > 100:
            raise forms.ValidationError("No puedes agregar más de 100 unidades.")
        
        return cleaned_data

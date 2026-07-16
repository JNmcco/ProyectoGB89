from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Pedido
import re


class RegistroForm(UserCreationForm):
    """Formulario extendido de registro de usuario."""
    email = forms.EmailField(
        required=True,
        label="Email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'tu@email.com',
        })
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de usuario',
            }),
        }
    
    def clean_email(self):
        """Validar que el email no esté registrado."""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Este email ya está registrado.")
        return email
    
    def clean_username(self):
        """Validar longitud mínima de usuario."""
        username = self.cleaned_data.get('username')
        if len(username) < 3:
            raise forms.ValidationError("El usuario debe tener al menos 3 caracteres.")
        return username


class CheckoutForm(forms.ModelForm):
    """Formulario para checkout/compra."""
    
    class Meta:
        model = Pedido
        fields = ('nombre', 'apellido', 'email', 'telefono', 'direccion', 'codigo_postal', 'ciudad', 'metodo_pago', 'notas')
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Juan',
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Pérez',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'juan@email.com',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+54 11 1234-5678',
            }),
            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Calle 123, Piso 4, Depto. A',
            }),
            'codigo_postal': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'C1425',
            }),
            'ciudad': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Buenos Aires',
            }),
            'metodo_pago': forms.Select(attrs={
                'class': 'form-control',
            }),
            'notas': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Notas adicionales (opcional)',
                'rows': 3,
            }),
        }
    
    def clean_nombre(self):
        """Validar que nombre no esté vacío."""
        nombre = self.cleaned_data.get('nombre')
        if not nombre or len(nombre.strip()) < 2:
            raise forms.ValidationError("Nombre debe tener al menos 2 caracteres.")
        return nombre.strip()
    
    def clean_apellido(self):
        """Validar que apellido no esté vacío."""
        apellido = self.cleaned_data.get('apellido')
        if not apellido or len(apellido.strip()) < 2:
            raise forms.ValidationError("Apellido debe tener al menos 2 caracteres.")
        return apellido.strip()
    
    def clean_email(self):
        """Validar formato de email."""
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError("Email es requerido.")
        return email
    
    def clean_telefono(self):
        """Validar formato de teléfono."""
        telefono = self.cleaned_data.get('telefono')
        if not telefono:
            raise forms.ValidationError("Teléfono es requerido.")
        
        # Validar que tenga solo números, espacios, guiones y paréntesis
        if not re.match(r'^\+?[0-9\-\s\(\)]{7,20}$', telefono):
            raise forms.ValidationError("Teléfono inválido. Ej: +54 11 1234-5678")
        
        return telefono
    
    def clean_direccion(self):
        """Validar que dirección no esté vacía."""
        direccion = self.cleaned_data.get('direccion')
        if not direccion or len(direccion.strip()) < 5:
            raise forms.ValidationError("Dirección debe tener al menos 5 caracteres.")
        return direccion.strip()
    
    def clean_codigo_postal(self):
        """Validar código postal (si está presente)."""
        codigo_postal = self.cleaned_data.get('codigo_postal')
        if codigo_postal and not re.match(r'^[0-9A-Za-z\s]{2,10}$', codigo_postal):
            raise forms.ValidationError("Código postal inválido.")
        return codigo_postal
    
    def clean_ciudad(self):
        """Validar ciudad (si está presente)."""
        ciudad = self.cleaned_data.get('ciudad')
        if ciudad and len(ciudad.strip()) < 2:
            raise forms.ValidationError("Ciudad debe tener al menos 2 caracteres.")
        return ciudad.strip() if ciudad else ""


class CarritoUpdateForm(forms.Form):
    """Formulario para actualizar cantidad en carrito."""
    
    cantidad = forms.IntegerField(
        min_value=1,
        max_value=100,
        required=True,
        label="Cantidad",
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-sm',
            'style': 'width: 100px;',
        })
    )
    
    def clean_cantidad(self):
        """Validar cantidad."""
        cantidad = self.cleaned_data.get('cantidad')
        if cantidad < 1 or cantidad > 100:
            raise forms.ValidationError("Cantidad debe estar entre 1 y 100.")
        return cantidad


class CouponForm(forms.Form):
    """Formulario para aplicar cupón de descuento."""
    
    codigo = forms.CharField(
        required=True,
        label="Código de Cupón",
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingresa tu código de cupón',
        })
    )
    
    def clean_codigo(self):
        """Validar que código no esté vacío."""
        codigo = self.cleaned_data.get('codigo')
        if not codigo or len(codigo.strip()) < 2:
            raise forms.ValidationError("Código debe tener al menos 2 caracteres.")
        return codigo.strip().upper()


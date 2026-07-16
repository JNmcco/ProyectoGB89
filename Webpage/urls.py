from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    # Home y catálogo
    path('', views.HomeView.as_view(), name='home'),
    path('catalogo/', views.CatalogoView.as_view(), name='catalogo'),
    
    # Carrito
    path('carrito/', views.CarritoDetailView.as_view(), name='carrito'),
    path('carrito/agregar/<int:producto_id>/', views.AgregarAlCarritoView.as_view(), name='agregar-carrito'),
    
    # Checkout y compra
    path('checkout/', views.CheckoutView.as_view(), name='checkout'),
    path('compra-exitosa/', views.CompraExitosaView.as_view(), name='compra-exitosa'),
    
    # Autenticación
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('registro/', views.RegistroView.as_view(), name='registro'),
]

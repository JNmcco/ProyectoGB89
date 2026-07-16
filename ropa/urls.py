from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    # Listado de productos
    path('', views.ProductoListView.as_view(), name='producto-list'),
    path('productos/', views.ProductoListView.as_view(), name='productos'),
    
    # Detalle de producto
    path('producto/<int:pk>/', views.ProductoDetailView.as_view(), name='producto-detail'),
    path('productos/<int:pk>/', views.ProductoDetailView.as_view(), name='producto'),
]

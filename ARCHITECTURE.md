# 🏗️ Arquitectura del Proyecto ProyectoGB89

## 📋 Tabla de Contenidos
1. [Descripción General](#descripción-general)
2. [Estructura del Proyecto](#estructura-del-proyecto)
3. [Modelos de Datos](#modelos-de-datos)
4. [Aplicaciones](#aplicaciones)
5. [Vistas (CBV)](#vistas-cbv)
6. [URLs y Rutas](#urls-y-rutas)
7. [Formularios](#formularios)
8. [Servicios](#servicios)
9. [Templates](#templates)
10. [Admin Customizado](#admin-customizado)
11. [Flujos Principales](#flujos-principales)
12. [Características Implementadas](#características-implementadas)

---

## Descripción General

**ProyectoGB89** es una plataforma de ecommerce de **ropa** desarrollada con **Django 6.0.5** y **Python 3.14.5**.

### Características Principales:
- ✅ Catálogo de productos con 4 categorías (Abrigo, Remera, Pantalón, Mameluco)
- ✅ Carrito de compras con persistencia en BD y sesión
- ✅ Sistema de autenticación (registro, login, logout)
- ✅ Gestión de talles y colores por producto
- ✅ Galerías de múltiples imágenes por producto
- ✅ Admin customizado con inlines para facilitar gestión
- ✅ Stock desagregado por talle
- ✅ Validación de stock en compra
- ✅ Pedidos con seguimiento de estado

### Stack Tecnológico:
```
Backend:     Django 6.0.5 + Python 3.14.5
BD:          SQLite3 (desarrollo)
Frontend:    Bootstrap 4.5 + Font Awesome 6.0
Env Vars:    python-dotenv
```

---

## Estructura del Proyecto

```
ProyectoGB89/
│
├── proyecto_gb89/              # Configuración central de Django
│   ├── settings.py            # ⚙️ Configuración (BD, apps, middleware)
│   ├── urls.py                # 🔗 Rutas principales (enrutamiento a apps)
│   ├── wsgi.py                # 🌐 WSGI para producción
│   └── asgi.py                # 🌐 ASGI para WebSockets
│
├── ropa/                       # 👕 App de gestión de productos
│   ├── models.py              # 📦 Modelos: Ropa, StockPorTalle, ImagenProducto
│   ├── views.py               # 👀 Vistas: ProductoListView, ProductoDetailView (2 CBVs)
│   ├── forms.py               # 📝 Formularios: RopaFilterForm, CarritoItemForm
│   ├── admin.py               # 🔧 Admin customizado con inlines
│   ├── urls.py                # 🔗 Rutas con namespace 'shop:'
│   ├── apps.py                # ⚙️ Configuración de la app
│   └── migrations/            # 📊 Historial de cambios en BD
│
├── Webpage/                    # 🛒 App de carrito y compra
│   ├── models.py              # 📦 Modelos: Pedido, ItemPedido, ItemCarrito
│   ├── views.py               # 👀 Vistas: 9 CBVs (carrito, checkout, auth)
│   ├── forms.py               # 📝 Formularios: CheckoutForm, RegistroForm
│   ├── services.py            # 🔧 CartService - lógica de carrito
│   ├── utils.py               # 🛠️ Utilidades: procesar_compra()
│   ├── admin.py               # 🔧 Admin customizado
│   ├── urls.py                # 🔗 Rutas con namespace 'cart:'
│   ├── apps.py                # ⚙️ Configuración de la app
│   └── migrations/            # 📊 Historial de cambios en BD
│
├── templates/                  # 📄 Templates HTML
│   ├── base.html              # 🏗️ Plantilla base con navbar y footer
│   ├── Webpage/               # 🛒 Templates de carrito
│   │   ├── home.html          # 🏠 Página de inicio
│   │   ├── carrito.html       # 🛒 Vista del carrito
│   │   ├── checkout.html      # 💳 Formulario de compra
│   │   ├── compra_exitosa.html# ✅ Confirmación
│   │   ├── login.html         # 🔐 Formulario de login
│   │   └── registro.html      # 📝 Formulario de registro
│   └── ropa/                  # 👕 Templates de productos
│       ├── producto_list.html # 📋 Catálogo con filtros
│       └── producto_detail.html# 🔍 Detalle + galería
│
├── static/                     # 🎨 Archivos estáticos
│   └── css/
│       └── style.css          # 🎨 Estilos personalizados
│
├── manage.py                   # 🚀 Herramienta CLI de Django
├── db.sqlite3                  # 📊 Base de datos SQLite
├── .env                        # 🔐 Variables de entorno (NO versionar)
├── .gitignore                  # 🚫 Archivos ignorados por git
├── README.md                   # 📖 Guía de inicio
├── DEVLOG.md                   # 📝 Log de cambios y desarrollo
├── ARCHITECTURE.md             # 🏗️ Este archivo
├── seed_productos.py           # 🌱 Script para crear productos
├── agregar_imagenes_ejemplo.py # 📸 Script para agregar imágenes
└── entities.py / ORM.py        # 📚 Archivos adicionales (sin uso)

```

---

## Modelos de Datos

### 🏛️ Diagrama de Relaciones

```
┌─────────────────┐
│     Ropa        │  ◄── Modelo padre (herencia multi-tabla)
├─────────────────┤
│ - nombre        │
│ - precio        │
│ - stock_total() │
│ - colores       │
│ - imagen        │
└──────┬──────────┘
       │
       ├─────► Abrigo      ◄── Categoría específica
       ├─────► Remera      ◄── Categoría específica
       ├─────► Pantalon    ◄── Categoría específica
       └─────► Mameluco    ◄── Categoría específica

       │
       └─────► StockPorTalle
               ├─ talle (XS-XXXL)
               └─ stock (cantidad por talle)

       │
       └─────► ImagenProducto
               ├─ imagen (archivo)
               ├─ descripcion
               ├─ es_principal (bool)
               └─ orden (para galería)

┌─────────────────┐
│     Usuario     │ (Django auth)
└────────┬────────┘
         │
         └─────► ItemCarrito
                 ├─ producto FK
                 ├─ cantidad
                 ├─ talle
                 └─ color

         │
         └─────► Pedido
                 ├─ estado
                 ├─ pago_tipo
                 └─ get_total_cost()

                 │
                 └─────► ItemPedido
                         ├─ producto FK
                         ├─ cantidad
                         └─ precio_unitario
```

### 📦 Modelo Ropa (ropa/models.py)

```python
class Ropa(models.Model):
    """
    Modelo base para todas las prendas de ropa.
    
    USO:
    - Almacena información general del producto
    - Implementa multi-table inheritance para diferenciar categorías
    - Calcula stock total sumando todos los talles
    
    CAMPOS CLAVE:
    - nombre: Nombre del producto
    - Nroarticulo: ID único del artículo
    - categoria: Abrigo/Remera/Pantalon/Mameluco
    - precio: Precio en ARS
    - imagen: Imagen principal (fallback si no hay galería)
    - colores_disponibles: Listado de colores (ej: "Rojo,Azul,Blanco")
    - activo: bool para ocultar/mostrar en tienda
    - fecha_creacion, fecha_actualizacion: timestamps
    
    MÉTODOS:
    - stock_total(): Retorna suma de stock de todos los talles
    - get_stock_por_talle(): Dict {talle: stock} para disponibilidad
    - get_absolute_url(): URL canónica del producto
    """
```

### 🎯 Modelo StockPorTalle (ropa/models.py)

```python
class StockPorTalle(models.Model):
    """
    Almacena stock desagregado por talle para cada producto.
    
    USO:
    - Cada Ropa tiene múltiples StockPorTalle (uno por talle)
    - Permite validar disponibilidad específica del talle
    - Talles soportados: XS, S, M, L, XL, XXL, XXXL
    
    CAMPOS:
    - ropa: FK a Ropa
    - talle: Elección de talle disponible
    - stock: Cantidad disponible para este talle
    - activo: bool para desactivar un talle sin borrarlo
    
    CONSTRAINT:
    - unique_together('ropa', 'talle'): No duplicar talle x producto
    """
```

### 🖼️ Modelo ImagenProducto (ropa/models.py)

```python
class ImagenProducto(models.Model):
    """
    Galería de múltiples imágenes por producto.
    
    USO:
    - Permite subir hasta N imágenes por producto
    - Primera imagen es "principal" (se usa en catálogo)
    - El resto son secundarias (se ven en galería del detalle)
    
    CAMPOS:
    - producto: FK a Ropa
    - imagen: ImageField con ruta productos/galeria/YYYY/MM/DD/
    - descripcion: Texto descriptivo (ej: "Vista frontal", "Detalle")
    - es_principal: bool (solo 1 por producto)
    - orden: Número para ordenar galería (1, 2, 3...)
    - activo: bool para ocultar sin borrar
    
    LÓGICA EN SAVE():
    - Si se marca como principal, automáticamente desmarca otras
    - Esto asegura solo 1 principal per producto
    """
```

### 🛒 Modelo ItemCarrito (Webpage/models.py)

```python
class ItemCarrito(models.Model):
    """
    Artículos en el carrito del usuario autenticado.
    
    USO:
    - Persiste en BD para usuarios registrados
    - Cada usuario tiene su propio ItemCarrito por producto
    - Permite carrito persistente entre sesiones
    
    CAMPOS:
    - usuario: FK a User (autenticado)
    - producto: FK a Ropa
    - cantidad: Número de unidades
    - talle: Talle elegido (ej: "M")
    - color: Color elegido (opcional)
    - agregado: Timestamp cuando se agregó
    - actualizado: Timestamp de última modificación
    
    CONSTRAINT:
    - unique_together('usuario', 'producto', 'talle', 'color')
    - No permite duplicar mismo producto+talle+color x usuario
    """
```

### 📋 Modelo Pedido (Webpage/models.py)

```python
class Pedido(models.Model):
    """
    Representa una orden de compra.
    
    USO:
    - Almacena datos de quien/qué/cuándo se compró
    - Permite seguimiento de estado de entrega
    - Calcula totales automáticamente
    
    ESTADOS: pendiente → confirmado → enviado → entregado
            (o cancelado en cualquier momento)
    
    CAMPOS CLAVE:
    - usuario: FK a User
    - estado: Estado actual del pedido (db_index para búsqueda rápida)
    - pago_tipo: Forma de pago elegida
    - monto_total: Calculado al crear
    - dirección, teléfono, etc: Datos de envío
    """
```

---

## Aplicaciones

### 👕 App `ropa` - Gestión de Catálogo

**Responsabilidad:** Todo lo relacionado con productos (crear, listar, filtrar, detalles)

#### Modelos:
- `Ropa`: Producto base
- `StockPorTalle`: Stock x talle
- `ImagenProducto`: Galería de imágenes
- `Abrigo`, `Remera`, `Pantalon`, `Mameluco`: Categorías (herencia)

#### Vistas (2 CBVs):
```python
# ProductoListView - Muestra catálogo con filtros
GET /tienda/ 
├─ Filtra por nombre, categoría, precio, disponibilidad
├─ Ordena por nombre, precio, fecha
├─ Pagina resultados (12 por página)
└─ Retorna template con grid de productos

# ProductoDetailView - Muestra un producto específico
GET /tienda/producto/<id>/
├─ Muestra galería de imágenes (con miniaturas)
├─ Lista talles disponibles
├─ Formulario para agregar al carrito
└─ Información de stock por talle
```

#### Formularios:
```python
# RopaFilterForm - Filtrado del catálogo
├─ nombre: Búsqueda por texto
├─ categoria: Dropdown
├─ precio_min/max: Rango
├─ activo: Solo disponibles
└─ ordering: Ordenamiento

# CarritoItemForm - Agregar al carrito
├─ cantidad: 1-100
├─ talle: Dinámico (solo talles con stock)
└─ color: Opcional (pre-llenado con colores del producto)
```

---

### 🛒 App `Webpage` - Carrito y Compra

**Responsabilidad:** Carrito, checkout, pedidos, autenticación

#### Modelos:
- `Pedido`: Orden de compra
- `ItemPedido`: Items en la orden
- `ItemCarrito`: Items en carrito (usuarios autenticados)

#### Vistas (9 CBVs):

```python
# HomeView (TemplateView)
GET /
├─ Muestra hero section
├─ Categorías destacadas
└─ Últimos 3 productos

# CatalogoView (TemplateView)
GET /catalogo/
└─ Redirige a ProductoListView

# CarritoDetailView (DetailView + @login_required)
GET /carrito/
├─ Requiere login
├─ Muestra ItemCarrito del usuario actual
├─ Botones para modificar cantidad
└─ Subtotal y total con impuestos

# AgregarAlCarritoView (View + POST)
POST /carrito/agregar/<id>/
├─ Recibe cantidad, talle, color
├─ Valida stock disponible
├─ Crea/actualiza ItemCarrito
└─ Redirige a producto o carrito

# CheckoutView (FormView)
GET/POST /checkout/
├─ GET: Muestra form de datos de envío + resumen carrito
├─ POST: Valida datos
│   ├─ Valida stock (podría haber cambios)
│   ├─ Crea Pedido + ItemPedidos
│   ├─ Limpia carrito
│   └─ Redirige a compra_exitosa
└─ Campos: nombre, dirección, teléfono, etc

# CompraExitosaView (TemplateView)
GET /compra-exitosa/
├─ Muestra confirmación
├─ Número de pedido
└─ Email enviado

# RegistroView (CreateView)
GET/POST /registro/
├─ GET: Muestra formulario
├─ POST: Crea usuario nuevo
│   ├─ Valida email único
│   ├─ Hashea contraseña
│   └─ Auto-login después
└─ Redirige a home

# LoginView (DjangoLoginView)
GET/POST /login/
├─ GET: Muestra formulario
├─ POST: Autentica usuario
└─ Redirige a home (o next=)

# LogoutView (View + GET)
GET /logout/
├─ Borra sesión
├─ Mensaje de éxito
└─ Redirige a home
```

#### CartService (Webpage/services.py)

```python
class CartService:
    """
    Lógica centralizada para operaciones del carrito.
    
    PROPÓSITO:
    - Abstrae detalles de BD + sesión
    - Permite cambiar implementación sin tocar vistas
    - Valida stock antes de agregar
    
    MÉTODOS:
    
    add_item(producto_id, cantidad, talle, color):
        ├─ Valida que haya stock disponible
        ├─ Si usuario autenticado: crea/actualiza ItemCarrito en BD
        ├─ Si anónimo: guarda en sesión
        └─ Retorna dict con resultado
    
    remove_item(producto_id, talle, color):
        ├─ Borra ItemCarrito o entrada de sesión
        └─ Retorna booleano de éxito
    
    update_quantity(producto_id, cantidad, talle, color):
        ├─ Valida nueva cantidad contra stock
        ├─ Actualiza BD o sesión
        └─ Retorna dict con resultado
    
    get_items():
        ├─ Trae ItemCarrito del usuario (BD)
        ├─ Ordena por fecha de agregación DESC
        └─ Retorna lista de dicts {producto, cantidad, talle, color, subtotal}
    
    get_carrito_dict():
        ├─ Agrupa todo en un dict para templates
        ├─ Calcula subtotal, total con impuestos
        └─ Retorna {items, total, cantidad_items, is_empty, es_autenticado}
    
    validate_all_stock():
        ├─ Verifica cada item tenga stock disponible
        ├─ Usado antes de procesar compra
        └─ Lanza excepción si hay problema
    
    clear():
        ├─ Borra todos los items del carrito
        └─ Usado después de compra exitosa
    """
```

#### Utilidades (Webpage/utils.py)

```python
def procesar_compra(usuario, carrito_dict, datos_form):
    """
    Crea un Pedido y sus ItemPedidos a partir del carrito.
    
    PASOS:
    1. Crea objeto Pedido con datos del usuario
    2. Para cada item en carrito:
       ├─ Crea ItemPedido con cantidad y precio
       ├─ Reduce stock en StockPorTalle
       └─ Registra precio unitario (para historial)
    3. Retorna Pedido creado
    
    VALIDACIÓN:
    - Verifica stock antes de reducir
    - Usa transacciones BD para atomicidad
    """
```

---

## Vistas (CBV)

### ¿Por qué Class-Based Views?

Elegimos **CBVs** sobre FBVs por:

✅ **Reutilización:** Herencia de clases base (ListView, DetailView, CreateView, etc)
✅ **Mixins:** Agregar funcionalidad de forma modular (LoginRequiredMixin)
✅ **Claridad:** Estructura predecible y documentada
✅ **Validación:** Manejo automático de GET/POST en CreateView, FormView

### Mapeo de CBVs

```
APP: ropa
├── ProductoListView (ListView)
│   └─ Hereda de: ListView
│   └─ Qué hace: Lista productos con filtros y paginación
│   └─ URL: GET /tienda/
│   └─ Template: ropa/producto_list.html
│
└── ProductoDetailView (DetailView)
    └─ Hereda de: DetailView
    └─ Qué hace: Muestra un producto + galería + stock
    └─ URL: GET /tienda/producto/<id>/
    └─ Template: ropa/producto_detail.html

APP: Webpage
├── HomeView (TemplateView)
│   └─ Muestra página de inicio
│   └─ URL: GET /
│
├── CarritoDetailView (DetailView + @login_required)
│   └─ Muestra carrito del usuario
│   └─ URL: GET /carrito/
│
├── AgregarAlCarritoView (View)
│   └─ POST handler para agregar item
│   └─ URL: POST /carrito/agregar/<id>/
│
├── CheckoutView (FormView)
│   └─ Form para datos de compra
│   └─ URL: GET/POST /checkout/
│
├── CompraExitosaView (TemplateView)
│   └─ Confirmación post-compra
│   └─ URL: GET /compra-exitosa/
│
├── RegistroView (CreateView)
│   └─ Formulario de registro
│   └─ URL: GET/POST /registro/
│
├── LoginView (DjangoLoginView)
│   └─ Formulario de login
│   └─ URL: GET/POST /login/
│
└── LogoutView (View)
    └─ Cierra sesión
    └─ URL: GET /logout/
```

---

## URLs y Rutas

### Namespacing

Las URLs están organizadas con **namespaces** para evitar conflictos:

```python
# En proyecto_gb89/urls.py

path('tienda/', include('ropa.urls', namespace='shop'))
path('', include('Webpage.urls', namespace='cart'))
```

### Rutas Disponibles

```
TIENDA (namespace='shop:'):
├─ GET  /tienda/                           → shop:producto-list
├─ GET  /tienda/producto/<id>/             → shop:producto-detail

CARRITO (namespace='cart:'):
├─ GET  /                                  → cart:home
├─ GET  /catalogo/                         → cart:catalogo
├─ GET  /carrito/                          → cart:carrito (requiere login)
├─ POST /carrito/agregar/<id>/             → cart:agregar-carrito
├─ GET/POST /checkout/                     → cart:checkout (requiere login)
├─ GET  /compra-exitosa/                   → cart:compra-exitosa
├─ GET  /login/                            → cart:login
├─ GET  /logout/                           → cart:logout
└─ GET/POST /registro/                     → cart:registro

ADMIN:
└─ GET/POST /admin/                        → Django admin

OTRAS:
├─ /media/                                 → Archivos subidos (imágenes)
└─ /static/                                → Archivos estáticos (CSS, JS)
```

### Reverse URL Lookup

En templates usamos `{% url %}` con namespace:

```django
<!-- Ir a catálogo -->
<a href="{% url 'shop:producto-list' %}">Catálogo</a>

<!-- Ir a detalle de producto -->
<a href="{% url 'shop:producto-detail' pk=producto.id %}">{{ producto.nombre }}</a>

<!-- Ir a carrito -->
<a href="{% url 'cart:carrito' %}">Mi Carrito</a>

<!-- Agregar al carrito -->
<form method="post" action="{% url 'cart:agregar-carrito' producto_id=producto.id %}">
```

---

## Formularios

### 📝 Formularios de Producto (ropa/forms.py)

#### RopaFilterForm

```python
class RopaFilterForm(forms.Form):
    """
    Formulario GET para filtrar catálogo.
    
    CAMPOS:
    - nombre: CharField (búsqueda por texto)
    - categoria: ChoiceField (Abrigo/Remera/etc)
    - precio_min/max: DecimalField (rango de precios)
    - activo: ChoiceField (solo disponibles)
    - ordering: ChoiceField (ordenamiento)
    
    MÉTODO:
    - get_filtered_queryset(queryset): Retorna QuerySet filtrado
      ├─ Si nombre está lleno: filtra por __icontains
      ├─ Si categoría: filtra exact
      ├─ Si precio_min: filtra __gte
      ├─ Si precio_max: filtra __lte
      ├─ Si activo: filtra booleano
      └─ Ordena según ordering choice
    """
```

#### CarritoItemForm

```python
class CarritoItemForm(forms.Form):
    """
    Formulario para agregar un item al carrito.
    
    CAMPOS:
    - cantidad: IntegerField (1-100)
    - talle: ChoiceField (dinámico)
    - color: CharField (opcional)
    
    INICIALIZACIÓN (__init__):
    - Recibe parámetro producto
    - Obtiene talles disponibles del producto (stock > 0)
    - Popula ChoiceField con talles dinámicamente
    - Pre-llena placeholder de color con colores del producto
    
    VALIDACIÓN (clean()):
    - Verifica que talle esté seleccionado
    - Valida cantidad <= 100
    """
```

### 📝 Formularios de Usuario (Webpage/forms.py)

#### RegistroForm

```python
class RegistroForm(UserCreationForm):
    """
    Formulario de registro basado en Django UserCreationForm.
    
    CAMPOS HEREDADOS:
    - username
    - email
    - password
    - password2 (confirmar)
    
    VALIDACIONES PERSONALIZADAS:
    - email: Valida que sea único en la BD
    - email: Valida que tenga al menos 3 caracteres
    - username: Mínimo 3 caracteres
    
    MÉTODO:
    - clean_email(): Verifica no exista otro usuario con ese email
    """
```

#### CheckoutForm

```python
class CheckoutForm(ModelForm):
    """
    Formulario de datos de envío basado en modelo Pedido.
    
    CAMPOS:
    - nombre_completo: CharField
    - dirección: CharField
    - ciudad: CharField
    - código_postal: CharField
    - teléfono: CharField
    - pago_tipo: ChoiceField
    
    VALIDACIONES:
    - teléfono: Regex +54 (formato Argentina)
    - código_postal: Alphanumeric
    - nombre/ciudad: Mínimo 2 caracteres
    """
```

---

## Servicios

### 🔧 CartService (Webpage/services.py)

**Propósito:** Centralizar lógica de carrito (agregar, quitar, calcular totales)

**Por qué existe:**
- Evita duplicar código en vistas
- Facilita cambiar de BD a sesión (o vice versa)
- Valida stock en un solo lugar

**Flujo Típico:**

```
Usuario hace POST /carrito/agregar/1/
    ↓
AgregarAlCarritoView
    ↓
CartService.add_item(1, cantidad=2, talle='M')
    ├─ Valida stock en StockPorTalle
    ├─ Si autenticado: crea ItemCarrito en BD
    └─ Si anónimo: guarda en sesión['carrito']
    ↓
Redirige a producto (o carrito)
```

**Métodos Principales:**

```python
cart_service = CartService(request)

# Agregar item
result = cart_service.add_item(
    producto_id=1,
    cantidad=2,
    talle='M',
    color='Rojo'
)
# result = {'success': True, 'message': '...'}

# Obtener contexto para template
context = cart_service.get_carrito_dict()
# {
#   'items': [{...}, {...}],
#   'total': 1500.00,
#   'cantidad_items': 3,
#   'is_empty': False,
#   'es_autenticado': True
# }

# Limpiar carrito (post-compra)
cart_service.clear()
```

---

## Templates

### 🏗️ Base Template (templates/base.html)

```django
<!-- Navbar -->
├─ Logo + Branding
├─ Links: Tienda, Catálogo, Carrito
├─ Dropdown usuario (si logged in)
│  ├─ Mi Cuenta
│  ├─ Mis Pedidos
│  └─ Logout
└─ Si no autenticado: Login, Registro

<!-- Messages System (Django) -->
├─ Success messages (compra exitosa, item agregado)
├─ Error messages (stock insuficiente)
└─ Info messages (cambios realizados)

<!-- Main Content -->
├─ {% block content %}{% endblock %}

<!-- Footer -->
├─ Información de contacto
├─ Links a redes sociales
└─ Copyright
```

### 📄 Templates de Catálogo

#### templates/ropa/producto_list.html

```django
<!-- Sidebar izquierdo: Filtros -->
├─ Búsqueda por nombre
├─ Filtro por categoría
├─ Rango de precio
├─ Ordenamiento
└─ Botones Filtrar/Limpiar

<!-- Contenido central: Grid de productos -->
├─ Para cada producto:
│  ├─ Imagen (primera de galería o imagen principal)
│  ├─ Nombre
│  ├─ Categoría (badge)
│  ├─ Descripción corta
│  ├─ Precio
│  ├─ Stock (color según disponibilidad)
│  └─ Link a detalle

<!-- Paginación -->
├─ Números de página
├─ Botones Anterior/Siguiente
└─ Info "Página X de Y"
```

#### templates/ropa/producto_detail.html

```django
<!-- Galería de imágenes (izquierda) -->
├─ Imagen grande (con transición suave)
└─ Miniaturas clickeables
   └─ Cada miniatura tiene descripción (ej: "Vista frontal")

<!-- Información del producto (derecha) -->
├─ Nombre y número de artículo
├─ Descripción completa
├─ Categoría
├─ Precio destacado
├─ Stock total (con color según disponibilidad)
├─ Colores disponibles (badges)
│
└─ FORMULARIO: Agregar al carrito
   ├─ Selector de talle (dinámico, solo disponibles)
   ├─ Selector de cantidad
   ├─ Selector de color (opcional)
   └─ Botón "Agregar al Carrito"

<!-- Tabla de Stock por Talle -->
├─ Encabezado: Talle | Stock | Disponible
└─ Una fila por cada talle

<!-- Breadcrumb navigation -->
├─ Inicio > Catálogo > Producto
└─ Links para navegar atrás
```

### 🛒 Templates de Carrito (templates/Webpage/)

#### carrito.html

```django
<!-- Si carrito vacío -->
└─ Mensaje + Link a catálogo

<!-- Si carrito lleno -->
├─ Tabla de items
│  ├─ Columnas: Producto | Talle | Color | Cantidad | Precio Unit | Subtotal
│  └─ Por cada item:
│     ├─ Imagen thumbnail
│     ├─ Nombre (link a detalle)
│     ├─ Inputs para modificar cantidad
│     ├─ Botón eliminar
│     └─ Cálculo de subtotal
│
├─ Resumen derecho
│  ├─ Subtotal
│  ├─ Impuestos (21%)
│  ├─ TOTAL GRANDE
│  └─ Botón "Proceder a Checkout"
│
└─ Link "Continuar Comprando"
```

#### checkout.html

```django
<!-- Columna izquierda: Formulario -->
├─ Nombre completo
├─ Dirección
├─ Ciudad
├─ Código Postal
├─ Teléfono
├─ Método de pago (dropdown)
├─ Términos y condiciones (checkbox)
└─ Botón "Confirmar Compra"

<!-- Columna derecha: Resumen -->
├─ Items del carrito (sin editar)
├─ Subtotal
├─ Impuestos
└─ TOTAL (destacado)
```

#### login.html, registro.html

```django
<!-- Formulario vertical con Bootstrap -->
├─ Campos del formulario
├─ Mensajes de error
├─ Botón de envío
└─ Link a otra acción (Registro / Login)
```

---

## Admin Customizado

### 🔧 Admin de Ropa (ropa/admin.py)

```python
@admin.register(Ropa)
class RopaAdmin(admin.ModelAdmin):
    """
    Admin principal para gestionar productos.
    
    LISTA (list_view):
    ├─ Columnas mostradas:
    │  ├─ nombre (con link a editar)
    │  ├─ Nroarticulo
    │  ├─ categoría (filtrable)
    │  ├─ precio (sorteable)
    │  ├─ stock_total (custom)
    │  ├─ activo (booleano)
    │  └─ fecha_actualización (filtrable)
    │
    ├─ Filtros laterales:
    │  ├─ Por categoría
    │  ├─ Por activo/inactivo
    │  ├─ Por fecha
    │  └─ Por rango de precio
    │
    ├─ Búsqueda:
    │  ├─ Por nombre
    │  ├─ Por Nroarticulo
    │  └─ Por descripción
    
    FORMULARIO (change_view):
    ├─ Fieldsets (pestañas):
    │  ├─ Información Básica (nombre, Nroarticulo, categoría)
    │  ├─ Descripción y Precio (con vista previa)
    │  └─ Timestamps (collapse por defecto)
    │
    └─ Inlines (editar relacionados sin salir):
       ├─ StockPorTalleInline
       │  └─ Ver/editar talles y stock del producto
       │
       └─ ImagenProductoInline
          └─ Subir/editar hasta 3 imágenes a la vez
    """
```

### 🏪 Admin de Imágenes (ropa/admin.py)

```python
@admin.register(ImagenProducto)
class ImagenProductoAdmin(admin.ModelAdmin):
    """
    Admin para gestionar galerías.
    
    LISTA:
    ├─ Columnas: Producto | Descripción | Principal | Orden | Activo
    ├─ Filtros: Por principal, por activo
    └─ Búsqueda: Por nombre producto o descripción
    
    FORMULARIO:
    ├─ Seleccionar producto
    ├─ Subir imagen (file input)
    ├─ Descripción
    ├─ Marcar como principal
    ├─ Número de orden (para galería)
    └─ Activo/inactivo
    """
```

### 📋 Admin de Pedidos (Webpage/admin.py)

```python
@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    """
    Admin para gestionar órdenes de compra.
    
    LISTA:
    ├─ Columnas: #Pedido | Usuario | Estado | Total | Fecha
    ├─ Filtros: Por estado, por fecha, por usuario
    └─ Acciones: Marcar como enviado, Cancelar
    
    FORMULARIO:
    └─ ItemPedidoInline (ver items de la orden)
    """
```

---

## Flujos Principales

### 🔄 Flujo: Un usuario compra

```
1. NAVEGAR CATÁLOGO
   GET /tienda/
   └─ ProductoListView → producto_list.html
   └─ Si filtra: QueryString se pasa a RopaFilterForm

2. VER DETALLE
   GET /tienda/producto/1/
   └─ ProductoDetailView
      ├─ Carga Ropa(id=1)
      ├─ Carga ImagenProducto.objects.filter(ropa=1, activo=True)
      ├─ Carga StockPorTalle (para tabla de disponibilidad)
      └─ Instancia CarritoItemForm(producto=ropa)
   └─ Template muestra galería + talles + formulario

3. AGREGAR AL CARRITO
   POST /carrito/agregar/1/
   └─ AgregarAlCarritoView.post()
      ├─ Extrae cantidad, talle, color del formulario
      ├─ Llama CartService.add_item()
      │  ├─ Valida stock en StockPorTalle
      │  ├─ Si autenticado: crea ItemCarrito(usuario=user, producto=ropa, ...)
      │  └─ Si anónimo: guarda en sesión['carrito']
      ├─ Mensaje "✅ Producto agregado"
      └─ Redirige a /tienda/producto/1/

4. IR AL CARRITO
   GET /carrito/
   └─ CarritoDetailView (requiere login, sino redirige a /login/)
      ├─ Obtiene CartService(request)
      ├─ Obtiene context = cart_service.get_carrito_dict()
      │  ├─ Si autenticado: trae ItemCarrito de BD
      │  └─ Si anónimo: trae desde sesión
      └─ Template muestra tabla + resumen + botón checkout

5. CHECKOUT
   GET /checkout/
   └─ CheckoutView.get()
      ├─ Obtiene contexto con carrito
      └─ Muestra form + resumen

   POST /checkout/
   └─ CheckoutView.post()
      ├─ Valida CheckoutForm
      ├─ CartService.validate_all_stock() (verificar stock actual)
      ├─ procesar_compra(usuario, carrito, form_data)
      │  ├─ Crea Pedido con datos del form
      │  ├─ Para cada item en carrito:
      │  │  ├─ Crea ItemPedido
      │  │  ├─ Reduce stock en StockPorTalle
      │  │  └─ Guarda precio unitario (historial)
      │  └─ Retorna Pedido creado
      ├─ CartService.clear() (borra carrito)
      └─ Redirige a /compra-exitosa/

6. CONFIRMACIÓN
   GET /compra-exitosa/
   └─ CompraExitosaView
      └─ Muestra "✅ Compra exitosa"
         ├─ Número de pedido
         ├─ Email enviado (simulado)
         └─ Link a volver al inicio
```

### 🔑 Flujo: Autenticación

```
REGISTRO
1. GET /registro/
   └─ RegistroView.get() → formulario

2. POST /registro/
   └─ RegistroView.post()
      ├─ Valida RegistroForm
      ├─ user = form.save() (crea User con hash de contraseña)
      ├─ login(request, user) (inicia sesión)
      └─ Redirige a home

LOGIN
1. GET /login/
   └─ LoginView.get() → formulario

2. POST /login/
   └─ DjangoLoginView.post()
      ├─ Verifica credenciales
      ├─ Crea sesión si válidas
      └─ Redirige a home (o next=)

LOGOUT
1. GET /logout/
   └─ LogoutView.get()
      ├─ logout(request) (borra sesión)
      ├─ Mensaje "Sesión cerrada"
      └─ Redirige a home
```

---

## Características Implementadas

### ✅ Fase 1: Seguridad & Configuración
- Variables de entorno (.env) con python-dotenv
- CSRF protection activado
- ALLOWED_HOSTS configurado
- Spanish localization (es, America/Argentina/Buenos_Aires)
- .gitignore apropiado

### ✅ Fase 2: Modelos Mejorados
- Ropa con herencia multi-tabla (Abrigo, Remera, Pantalon, Mameluco)
- StockPorTalle para stock desagregado
- ImagenProducto para galerías
- Pedido/ItemPedido/ItemCarrito con validaciones
- MinValueValidator en precios y cantidades

### ✅ Fase 3: Admin Customizado
- RopaAdmin con list_display, filters, search, fieldsets
- StockPorTalleInline (editar en mismo formulario)
- ImagenProductoInline (subir imágenes en formulario)
- PedidoAdmin con acciones
- ItemCarritoAdmin con limpieza

### ✅ Fase 4: Formularios Django
- RopaFilterForm con filtrado y búsqueda
- CarritoItemForm con talles dinámicos
- RegistroForm con validaciones personalizadas
- CheckoutForm con regex validators

### ✅ Fase 5: Vistas → CBV
- 11 CBVs totales
- Uso de mixins (@login_required, LoginRequiredMixin)
- Herencia correcta de clases genéricas

### ✅ Fase 6: URLs & Routing
- Namespaces ('shop:', 'cart:')
- Reverse URL lookup en templates
- Validación de URLs con manage.py check

### ✅ Fase 7: Carrito Persistente
- CartService centralizado
- Dual storage: BD para autenticados, sesión para anónimos
- Stock validation antes de agregar
- Clear automático post-compra

### ✅ Fase 8: Templates Herencia
- base.html con navbar + footer
- 10 templates hijos (0% duplicación)
- Bootstrap 4.5 + Font Awesome 6.0
- Responsive design (mobile-first)

### ✅ Fase 9: Galerías de Imágenes
- Modelo ImagenProducto con múltiples imágenes por producto
- Galería interactiva con miniaturas
- Imagen principal destacada
- Ordenamiento personalizado

### ✅ Fase 10: Seed Data
- Script seed_productos.py (7 productos con 3 imágenes c/u)
- Script agregar_imagenes_ejemplo.py (21 imágenes totales)
- Productos con colores, descripciones, precios variados

---

## 🚀 Cómo Retomar el Proyecto

### Iniciar Dev Server
```bash
# 1. Activar venv
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependencias (si no están)
pip install -r requirements.txt

# 3. Ejecutar migraciones (si hay cambios)
python manage.py migrate

# 4. Iniciar servidor
python manage.py runserver

# 5. Abrir en navegador
http://localhost:8000/
```

### Acceder al Admin
```
URL: http://localhost:8000/admin/
Usuario: (crear con: python manage.py createsuperuser)
Contraseña: (la que ingreses)
```

### Cargar Datos de Ejemplo
```bash
python seed_productos.py           # Crea 7 productos
python agregar_imagenes_ejemplo.py # Crea 21 imágenes
```

### Validar que Todo Funciona
```bash
python manage.py check             # Verifica configuración
python manage.py test              # Corre tests (si existen)
```

---

## 📊 Estadísticas del Proyecto

- **Líneas de código:** ~3000
- **Modelos:** 8 (Ropa, 4 subclases, StockPorTalle, ImagenProducto, Pedido, ItemPedido, ItemCarrito)
- **Vistas (CBVs):** 11
- **Formularios:** 5
- **Templates:** 10
- **Admin customizados:** 5
- **Migraciones:** 4
- **Scripts helpers:** 2

---

## 🔮 Próximos Pasos

### FASE 11: Testing Básico (🎯 Pendiente)
- Tests de modelos (validators, métodos)
- Tests de vistas (GET/POST, permisos)
- Tests de formularios (validación)
- Coverage > 80%

### FASE 12: Producción (🎯 Pendiente)
- Configurar PostgreSQL
- Collectstatic para archivos estáticos
- Gunicorn + Nginx
- SSL/HTTPS
- Backup automático de BD

### FASE 13: Mejoras UX
- Carrito en tiempo real (AJAX)
- Búsqueda en tiempo real
- Wishlist de favoritos
- Reseñas y ratings
- Historial de compras

---

## 📚 Referencias

- [Django 6.0 Documentation](https://docs.djangoproject.com/en/6.0/)
- [Django Class-Based Views](https://docs.djangoproject.com/en/6.0/topics/class-based-views/)
- [Bootstrap 4.5 Documentation](https://getbootstrap.com/docs/4.5/)
- [Python-dotenv](https://github.com/theskumar/python-dotenv)

---

**Última actualización:** 16 de Julio de 2026
**Versión:** 0.8 (80% completado)
**Estado:** En desarrollo activo

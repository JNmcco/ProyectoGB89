# 🛍️ ProyectoGB89 - Plataforma de Ecommerce de Ropa

**Un proyecto de ecommerce moderno desarrollado con Django 6.0.5 y Python 3.14.5**

---

## 📖 Tabla de Contenidos

- [Características](#-características)
- [Instalación](#-instalación-rápida)
- [Uso](#-uso-rápido)
- [Estructura](#-estructura-del-proyecto)
- [Documentación](#-documentación)
- [Desarrollo](#-desarrollo)
- [Troubleshooting](#-troubleshooting)

---

## ✨ Características

### 🛒 Core Funcionalidad
- ✅ Catálogo de productos con 4 categorías (Abrigo, Remera, Pantalón, Mameluco)
- ✅ Sistema de carrito persistente en BD y sesión
- ✅ Gestión de talles (XS a XXXL) con stock desagregado
- ✅ Colores personalizables por producto
- ✅ **Galerías de múltiples imágenes** por producto
- ✅ Autenticación completa (registro, login, logout)
- ✅ Sistema de pedidos con seguimiento de estado
- ✅ Validación de stock en tiempo real

### 🎨 Frontend
- Bootstrap 4.5 con responsive design
- Font Awesome 6.0 para iconografía
- Galería interactiva con miniaturas
- Filtros dinámicos de catálogo
- Paginación inteligente

### 🔧 Backend
- 11 Class-Based Views (CBV)
- 5 formularios con validación personalizada
- CartService para lógica centralizada
- Admin customizado con inlines
- Validaciones con MinValueValidator
- Multi-table inheritance para categorías

### 🔐 Seguridad
- CSRF protection activado
- Contraseñas hasheadas
- Validación de email único
- Variables de entorno (.env)
- SQL injection prevention

---

## 🚀 Instalación Rápida

### Requisitos
- Python 3.14.5+
- pip (gestor de paquetes)
- SQLite3 (incluído en Python)

### Paso 1: Clonar el Repositorio

```bash
git clone https://github.com/tuusuario/ProyectoGB89.git
cd ProyectoGB89
```

### Paso 2: Crear Virtual Environment

```bash
# En Windows (PowerShell):
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# En Linux/Mac:
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

**Dependencias principales:**
- Django==6.0.5
- Pillow (para imágenes)
- python-dotenv (variables de entorno)

### Paso 4: Configurar Variables de Entorno

```bash
# Copiar template
cp .env.example .env

# Editar .env con tus valores:
# DEBUG=True
# SECRET_KEY=tu-clave-secreta
# ALLOWED_HOSTS=localhost,127.0.0.1
```

### Paso 5: Aplicar Migraciones

```bash
python manage.py migrate
```

**Esto creará:**
- Tablas de BD (Ropa, Pedido, Usuario, etc)
- Tabla de sesiones
- Tabla de auth

### Paso 6: Crear Usuario Admin

```bash
python manage.py createsuperuser
# Ingresar:
# Username: admin
# Email: admin@example.com
# Password: (tu contraseña)
```

### Paso 7: (Opcional) Cargar Datos de Ejemplo

```bash
# Crear 7 productos con stock
python seed_productos.py

# Crear 21 imágenes de ejemplo
python agregar_imagenes_ejemplo.py
```

### Paso 8: Iniciar Servidor

```bash
python manage.py runserver
```

**Acceso:**
- 🏠 Página de inicio: http://localhost:8000/
- 🛍️ Catálogo: http://localhost:8000/tienda/
- 🛒 Carrito: http://localhost:8000/carrito/
- 🔧 Admin: http://localhost:8000/admin/

---

## 💡 Uso Rápido

### Como Cliente (Usuario Final)

1. **Navegar catálogo**
   ```
   http://localhost:8000/tienda/
   ```
   - Filtrar por nombre, categoría, precio
   - Ver productos en grid (12 por página)

2. **Ver detalles del producto**
   ```
   http://localhost:8000/tienda/producto/1/
   ```
   - Galería interactiva con miniaturas
   - Tabla de stock por talle
   - Formulario para agregar al carrito

3. **Agregar al carrito**
   - Seleccionar talle, cantidad, color
   - Click en "Agregar al Carrito"
   - Sistema valida stock automáticamente

4. **Ver carrito**
   ```
   http://localhost:8000/carrito/  (requiere login)
   ```
   - Modificar cantidades
   - Eliminar items
   - Ver resumen con totales

5. **Realizar compra**
   ```
   http://localhost:8000/checkout/
   ```
   - Completar datos de envío
   - Seleccionar método de pago
   - Confirmar compra
   - Ver confirmación

### Como Administrador

1. **Acceder al Admin**
   ```
   http://localhost:8000/admin/
   # Username: admin
   # Password: (tu contraseña)
   ```

2. **Gestionar Productos**
   - Admin → Prendas de Ropa → Agregar
   - Completar: nombre, precio, descripción, categoría
   - En "Stocks por Talle": agregar stock para cada talle
   - En "Imágenes de Productos": subir hasta 3 imágenes

3. **Ver Órdenes**
   - Admin → Pedidos
   - Ver estado de cada compra
   - Marcar como enviado, cancelar, etc.

4. **Gestionar Usuarios**
   - Admin → Usuarios
   - Ver registro de usuarios
   - Cambiar permisos

---

## 📂 Estructura del Proyecto

```
ProyectoGB89/
│
├── proyecto_gb89/          # Configuración central
│   ├── settings.py        # ⚙️ Configuración Django
│   ├── urls.py            # 🔗 Rutas principales
│   ├── wsgi.py            # 🌐 WSGI para producción
│   └── asgi.py            # 🌐 ASGI para WebSockets
│
├── ropa/                  # 👕 App de productos
│   ├── models.py         # 📦 Modelos (Ropa, StockPorTalle, Imagen)
│   ├── views.py          # 👀 Vistas (2 CBVs para catálogo)
│   ├── forms.py          # 📝 Formularios (filtro, carrito)
│   ├── admin.py          # 🔧 Admin customizado
│   ├── urls.py           # 🔗 Rutas (/tienda/*)
│   └── migrations/       # 📊 Historial de BD
│
├── Webpage/              # 🛒 App de carrito y compra
│   ├── models.py        # 📦 Modelos (Pedido, ItemCarrito)
│   ├── views.py         # 👀 Vistas (9 CBVs)
│   ├── forms.py         # 📝 Formularios (checkout, registro)
│   ├── services.py      # 🔧 CartService (lógica)
│   ├── admin.py         # 🔧 Admin customizado
│   ├── urls.py          # 🔗 Rutas (/, /carrito/*, /checkout/)
│   └── migrations/      # 📊 Historial de BD
│
├── templates/           # 📄 Templates HTML
│   ├── base.html        # 🏗️ Base con navbar/footer
│   ├── Webpage/         # 🛒 Carrito, checkout, auth
│   └── ropa/            # 👕 Catálogo, detalle
│
├── static/              # 🎨 CSS, JS, imágenes
│   └── css/style.css    # 🎨 Estilos personalizados
│
├── media/               # 📸 Imágenes subidas
│   └── productos/       # 📷 Imágenes de productos
│
├── README.md            # 📖 Este archivo
├── ARCHITECTURE.md      # 🏗️ Documentación técnica detallada
├── DEVLOG.md            # 📝 Log de desarrollo
├── manage.py            # 🚀 CLI de Django
├── db.sqlite3           # 📊 Base de datos
├── .env                 # 🔐 Variables de entorno (NO versionar)
├── .env.example         # 🔐 Template de .env
├── .gitignore           # 🚫 Archivos a ignorar
├── requirements.txt     # 📦 Dependencias Python
├── seed_productos.py    # 🌱 Crear productos de ejemplo
└── agregar_imagenes_ejemplo.py  # 📸 Crear imágenes de ejemplo
```

---

## 📚 Documentación

### 📖 Guías Principales

| Documento | Contenido |
|-----------|----------|
| **ARCHITECTURE.md** | 📋 Arquitectura completa, modelos, flujos, CBVs |
| **DEVLOG.md** | 📝 Log de cambios, fases completadas, decisiones |
| **Este README** | 🚀 Setup rápido y guía de uso |

### 🎓 Entender el Proyecto

**Si quieres aprender sobre:**
- **Modelos de datos:** Ver [ARCHITECTURE.md - Modelos](ARCHITECTURE.md#modelos-de-datos)
- **Cómo funcionan las vistas:** Ver [ARCHITECTURE.md - Vistas CBV](ARCHITECTURE.md#vistas-cbv)
- **Flujos principales:** Ver [ARCHITECTURE.md - Flujos Principales](ARCHITECTURE.md#flujos-principales)
- **Admin customizado:** Ver [ARCHITECTURE.md - Admin](ARCHITECTURE.md#admin-customizado)
- **Timeline del desarrollo:** Ver [DEVLOG.md](DEVLOG.md)

---

## 🛠️ Desarrollo

### Agregar Nuevo Producto

**Vía Admin (recomendado):**
```
1. Ir a http://localhost:8000/admin/
2. Admin → Prendas de Ropa → Agregar Prenda
3. Completar form:
   - Nombre: "Abrigo Premium"
   - Nroarticulo: 5001
   - Categoría: Abrigo
   - Descripción: "..."
   - Precio: 3000.00
   - Colores: "Negro,Gris,Azul"

4. En sección "Stocks por Talle":
   - Agregar fila por cada talle (XS-XXXL)
   - Ingresar stock para cada uno

5. En sección "Imágenes de Productos":
   - Subir 1-3 imágenes
   - Marcar la principal

6. Guardar
```

**Vía Script:**
```python
# En manage.py shell
python manage.py shell

from ropa.models import Ropa, StockPorTalle

# Crear producto
ropa = Ropa.objects.create(
    nombre="Abrigo Premium",
    Nroarticulo=5001,
    categoria='abrigo',
    descripcion="Abrigo de invierno premium",
    precio=3000.00,
    colores_disponibles="Negro,Gris,Azul"
)

# Crear stock por talle
for talle in ['XS', 'S', 'M', 'L', 'XL', 'XXL', 'XXXL']:
    StockPorTalle.objects.create(
        ropa=ropa,
        talle=talle,
        stock=5
    )
```

### Modificar Campos de Orden

**Si necesitas cambiar el campo `estado` de Pedido:**

```bash
# 1. Editar Webpage/models.py
#    Modificar campo en modelo Pedido

# 2. Crear migración
python manage.py makemigrations Webpage

# 3. Ver cambios propuestos
# (revisar archivo en Webpage/migrations/)

# 4. Aplicar migración
python manage.py migrate Webpage

# 5. Validar
python manage.py check
```

### Agregar Nueva Vista

**Ejemplo: Vista de Mis Pedidos**

```python
# En Webpage/views.py

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from .models import Pedido

class MisPedidosView(LoginRequiredMixin, ListView):
    """Ver historial de pedidos del usuario"""
    model = Pedido
    template_name = 'Webpage/mis_pedidos.html'
    paginate_by = 10
    
    def get_queryset(self):
        """Solo mostrar pedidos del usuario actual"""
        return Pedido.objects.filter(usuario=self.request.user)

# En Webpage/urls.py
path('mis-pedidos/', views.MisPedidosView.as_view(), name='mis-pedidos'),

# En template: {% url 'cart:mis-pedidos' %}
```

---

## 🔍 Troubleshooting

### ❌ Error: "ModuleNotFoundError: No module named 'django'"

**Solución:** Instalar Django
```bash
pip install -r requirements.txt
```

### ❌ Error: "OperationalError: no such table: ropa_ropa"

**Solución:** Aplicar migraciones
```bash
python manage.py migrate
```

### ❌ Error: "Reverse for 'agregar-carrito' not found"

**Solución:** Verificar URL en template
```django
<!-- ❌ Incorrecto:
{% url 'cart:agregar-carrito' pk=producto.id %}

<!-- ✅ Correcto:
{% url 'cart:agregar-carrito' producto_id=producto.id %}
```

### ❌ Error: "ImproperlyConfigured: You haven't set the DEBUG variable"

**Solución:** Crear archivo .env
```bash
cp .env.example .env
# Editar .env con DEBUG=True
```

### ❌ Las imágenes no se ven

**Solución:** Configurar MEDIA_ROOT en settings.py
```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

Y en urls.py:
```python
from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

### ❌ Carrito no persiste después de logout

**Nota:** Esto es por diseño. Para usuarios anónimos, el carrito se guarda en sesión. Para usuarios autenticados, se guarda en BD.

Para cambiar:
```python
# En Webpage/services.py, ver CartService
# Modificar método get_items() para siempre usar BD
```

---

## 📊 Estadísticas

| Métrica | Valor |
|---------|-------|
| Líneas de código | ~3,000 |
| Modelos | 8 |
| Vistas (CBVs) | 11 |
| Formularios | 5 |
| Templates | 10 |
| Admin customizados | 5 |
| Migraciones | 4+ |

---

## 🎯 Roadmap (Próximas Fases)

- [ ] **Fase 11:** Testing Básico (unit tests, integration tests)
- [ ] **Fase 12:** Setup de Producción (PostgreSQL, Nginx, SSL)
- [ ] **Fase 13:** Mejoras UX (AJAX, wishlist, reseñas)
- [ ] **Fase 14:** API REST (Django REST Framework)
- [ ] **Fase 15:** Emails transaccionales (confirmación de pedido)

---

## 🤝 Contribuir

¿Encontraste un bug? ¿Tienes una sugerencia?

1. Fork el proyecto
2. Crea una branch (`git checkout -b feature/mejora`)
3. Commit cambios (`git commit -am 'Agregar mejora'`)
4. Push (`git push origin feature/mejora`)
5. Abre Pull Request

---

## 📜 Licencia

Este proyecto está bajo licencia MIT. Ver LICENSE para detalles.

---

## 👨‍💻 Autor

**ProyectoGB89** - Desarrollado para práctica de Django y ecommerce

---

## 💬 Contacto & Soporte

- 📧 Email: [Tu email]
- 🐛 Issues: [GitHub Issues]
- 📖 Documentación: [Ver ARCHITECTURE.md](ARCHITECTURE.md)

---

## ✅ Checklist para Retomar

```bash
# Cada vez que retomes el proyecto:

□ Activar venv
  .\.venv\Scripts\Activate.ps1

□ Instalar dependencias (si hay nuevas)
  pip install -r requirements.txt

□ Verificar migraciones
  python manage.py migrate

□ Validar project
  python manage.py check

□ Iniciar servidor
  python manage.py runserver

□ Verificar en navegador
  http://localhost:8000/
```

---

**Última actualización:** 16 de Julio de 2026  
**Versión:** 0.8 (80% completado)  
**Estado:** Desarrollo activo ✅

"""
Script para poblar la base de datos con productos de ejemplo.
Ejecutar: python seed_productos.py
"""

import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_gb89.settings')
django.setup()

from ropa.models import Ropa, StockPorTalle

# Datos de productos a crear
PRODUCTOS = [
    {
        'nombre': 'Abrigo Clásico Invierno',
        'nroarticulo': 1001,
        'categoria': 'abrigo',
        'descripcion': 'Abrigo de invierno de alta calidad, perfecto para las temperaturas más bajas. Confeccionado en tela premium con aislamiento térmico. Disponible en varios colores.',
        'precio': 2500.00,
        'colores': 'Negro,Marrón,Gris,Azul',
        'activo': True,
    },
    {
        'nombre': 'Remera Básica Algodón',
        'nroarticulo': 2001,
        'categoria': 'remera',
        'descripcion': 'Remera clásica 100% algodón, cómoda y versátil. Ideal para uso diario, disponible en variedad de colores y talles.',
        'precio': 350.00,
        'colores': 'Blanco,Negro,Rojo,Azul,Verde',
        'activo': True,
    },
    {
        'nombre': 'Remera Estampada Premium',
        'nroarticulo': 2002,
        'categoria': 'remera',
        'descripcion': 'Remera con diseño exclusivo estampado en frente. Confeccionada en tela de alta calidad con acabado profesional.',
        'precio': 450.00,
        'colores': 'Gris,Negro,Blanco',
        'activo': True,
    },
    {
        'nombre': 'Pantalón Jeans Clásico',
        'nroarticulo': 3001,
        'categoria': 'pantalon',
        'descripcion': 'Pantalón jeans de corte clásico, resistente y duradero. Perfecto para uso casual con ajuste cómodo en todos los talles.',
        'precio': 800.00,
        'colores': 'Azul Oscuro,Azul Claro,Negro',
        'activo': True,
    },
    {
        'nombre': 'Pantalón Deportivo Técnico',
        'nroarticulo': 3002,
        'categoria': 'pantalon',
        'descripcion': 'Pantalón deportivo confeccionado con tela transpirable y elástica. Ideal para entrenamiento y actividades físicas.',
        'precio': 650.00,
        'colores': 'Negro,Gris,Rojo',
        'activo': True,
    },
    {
        'nombre': 'Mameluco Casual Elegante',
        'nroarticulo': 4001,
        'categoria': 'mameluco',
        'descripcion': 'Mameluco de corte elegante y casual, perfecto para eventos y ocasiones especiales. Confeccionado con tela premium.',
        'precio': 1200.00,
        'colores': 'Negro,Blanco,Beige',
        'activo': True,
    },
    {
        'nombre': 'Mameluco Deportivo',
        'nroarticulo': 4002,
        'categoria': 'mameluco',
        'descripcion': 'Mameluco con diseño deportivo y moderno. Tela cómoda y transpirable para movimiento libre.',
        'precio': 950.00,
        'colores': 'Negro,Gris,Rosa',
        'activo': True,
    },
]

# Talles disponibles y stock
TALLES_STOCK = {
    'XS': 5,
    'S': 10,
    'M': 15,
    'L': 12,
    'XL': 8,
    'XXL': 5,
    'XXXL': 3,
}

def seed_productos():
    """Crear productos de ejemplo."""
    created_count = 0
    updated_count = 0
    
    for prod_data in PRODUCTOS:
        try:
            # Buscar o crear producto
            producto, created = Ropa.objects.get_or_create(
                Nroarticulo=prod_data['nroarticulo'],
                defaults={
                    'nombre': prod_data['nombre'],
                    'categoria': prod_data['categoria'],
                    'descripcion': prod_data['descripcion'],
                    'precio': prod_data['precio'],
                    'colores_disponibles': prod_data['colores'],
                    'activo': prod_data['activo'],
                }
            )
            
            if created:
                created_count += 1
                print(f"✅ Creado: {producto.nombre} ({producto.Nroarticulo})")
                
                # Crear stock por talle
                for talle, stock in TALLES_STOCK.items():
                    StockPorTalle.objects.create(
                        ropa=producto,
                        talle=talle,
                        stock=stock,
                        activo=True
                    )
                print(f"   → Stock creado: {len(TALLES_STOCK)} talles")
            else:
                # Actualizar solo si cambió
                actualizado = False
                if producto.nombre != prod_data['nombre']:
                    producto.nombre = prod_data['nombre']
                    actualizado = True
                if producto.descripcion != prod_data['descripcion']:
                    producto.descripcion = prod_data['descripcion']
                    actualizado = True
                if producto.precio != prod_data['precio']:
                    producto.precio = prod_data['precio']
                    actualizado = True
                if producto.colores_disponibles != prod_data['colores']:
                    producto.colores_disponibles = prod_data['colores']
                    actualizado = True
                if producto.activo != prod_data['activo']:
                    producto.activo = prod_data['activo']
                    actualizado = True
                
                if actualizado:
                    producto.save()
                    updated_count += 1
                    print(f"🔄 Actualizado: {producto.nombre} ({producto.Nroarticulo})")
                else:
                    print(f"ℹ️  Existente: {producto.nombre} ({producto.Nroarticulo})")
        
        except Exception as e:
            print(f"❌ Error con {prod_data['nombre']}: {str(e)}")
    
    print("\n" + "="*50)
    print(f"✅ Creados: {created_count} productos")
    print(f"🔄 Actualizados: {updated_count} productos")
    print(f"📊 Total en BD: {Ropa.objects.count()} productos")
    print("="*50)

if __name__ == '__main__':
    seed_productos()

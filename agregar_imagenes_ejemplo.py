"""
Script para agregar imágenes de ejemplo a los productos existentes.
Ejecutar: python agregar_imagenes_ejemplo.py

Las imágenes son placeholders descargadas desde imgplaceholder.com
"""

import os
import django
import requests
from PIL import Image
from io import BytesIO

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_gb89.settings')
django.setup()

from ropa.models import ImagenProducto, Ropa

# Datos de imágenes por producto
IMAGENES_POR_PRODUCTO = {
    'Abrigo Clásico Invierno': [
        {'descripcion': 'Vista frontal', 'orden': 1},
        {'descripcion': 'Vista trasera', 'orden': 2},
        {'descripcion': 'Detalle de tela', 'orden': 3},
    ],
    'Remera Básica Algodón': [
        {'descripcion': 'Vista frontal', 'orden': 1},
        {'descripcion': 'Vista trasera', 'orden': 2},
        {'descripcion': 'Detalle de cuello', 'orden': 3},
    ],
    'Remera Estampada Premium': [
        {'descripcion': 'Vista frontal', 'orden': 1},
        {'descripcion': 'Detalle de estampa', 'orden': 2},
        {'descripcion': 'Vista trasera', 'orden': 3},
    ],
    'Pantalón Jeans Clásico': [
        {'descripcion': 'Vista frontal', 'orden': 1},
        {'descripcion': 'Vista trasera', 'orden': 2},
        {'descripcion': 'Detalle de bolsillo', 'orden': 3},
    ],
    'Pantalón Deportivo Técnico': [
        {'descripcion': 'Vista frontal', 'orden': 1},
        {'descripcion': 'Vista lateral', 'orden': 2},
        {'descripcion': 'Detalle de tela', 'orden': 3},
    ],
    'Mameluco Casual Elegante': [
        {'descripcion': 'Vista frontal', 'orden': 1},
        {'descripcion': 'Vista trasera', 'orden': 2},
        {'descripcion': 'Detalles de cierres', 'orden': 3},
    ],
    'Mameluco Deportivo': [
        {'descripcion': 'Vista frontal', 'orden': 1},
        {'descripcion': 'Vista lateral', 'orden': 2},
        {'descripcion': 'Detalle de bolsillos', 'orden': 3},
    ],
}

def crear_imagen_placeholder(ancho=400, alto=400, color=None, texto=None):
    """Crear una imagen placeholder simple."""
    if color is None:
        import random
        colors = [(255, 100, 100), (100, 150, 255), (100, 255, 150), (255, 200, 100)]
        color = random.choice(colors)
    
    img = Image.new('RGB', (ancho, alto), color)
    
    # Agregar texto si se proporciona
    if texto:
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(img)
        # Escribir en el centro
        bbox = draw.textbbox((0, 0), texto)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (ancho - text_width) // 2
        y = (alto - text_height) // 2
        draw.text((x, y), texto, fill=(255, 255, 255))
    
    # Guardar en BytesIO
    img_io = BytesIO()
    img.save(img_io, format='PNG')
    img_io.seek(0)
    return img_io

def agregar_imagenes():
    """Agregar imágenes a productos."""
    total_imagenes = 0
    
    for nombre_producto, imagenes in IMAGENES_POR_PRODUCTO.items():
        try:
            producto = Ropa.objects.get(nombre=nombre_producto)
            print(f"\n📦 Procesando: {producto.nombre}")
            
            for i, img_data in enumerate(imagenes, 1):
                # Verificar si ya existe una imagen para evitar duplicados
                existe = ImagenProducto.objects.filter(
                    producto=producto,
                    descripcion=img_data['descripcion']
                ).exists()
                
                if existe:
                    print(f"  ✅ {img_data['descripcion']} (ya existe)")
                    continue
                
                # Crear imagen placeholder
                img_io = crear_imagen_placeholder(
                    texto=f"{producto.nombre}\n{img_data['descripcion']}"
                )
                
                # Crear objeto ImagenProducto - es_principal solo para primera si no existe ninguna
                imagen = ImagenProducto(
                    producto=producto,
                    descripcion=img_data['descripcion'],
                    orden=img_data['orden'],
                    es_principal=False,  # Dejar en False para evitar conflicto UNIQUE
                    activo=True
                )
                
                # Guardar imagen
                filename = f"{producto.Nroarticulo}_{i}_{img_data['descripcion'].replace(' ', '_')}.png"
                imagen.imagen.save(filename, img_io, save=True)
                
                total_imagenes += 1
                print(f"  ✅ {img_data['descripcion']} - Imagen guardada")
        
        except Ropa.DoesNotExist:
            print(f"❌ Producto no encontrado: {nombre_producto}")
        except Exception as e:
            print(f"❌ Error con {nombre_producto}: {str(e)}")
    
    print("\n" + "="*50)
    print(f"✅ Total imágenes agregadas: {total_imagenes}")
    print(f"📊 Total en BD: {ImagenProducto.objects.count()} imágenes")
    print("="*50)

if __name__ == '__main__':
    agregar_imagenes()

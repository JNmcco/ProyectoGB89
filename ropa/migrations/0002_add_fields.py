# Generated migration - Mejorar modelo Ropa
# Basado en cambios manuales a models.py

from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('ropa', '0001_initial'),
    ]

    operations = [
        # Agregar campos nuevos a Ropa
        migrations.AddField(
            model_name='ropa',
            name='categoria',
            field=models.CharField(
                choices=[
                    ('abrigo', 'Abrigo'),
                    ('remera', 'Remera'),
                    ('pantalon', 'Pantalón'),
                    ('mameluco', 'Mameluco'),
                ],
                db_index=True,
                default='remera',
                help_text='Categoría general del producto',
                max_length=20,
            ),
        ),
        
        migrations.AddField(
            model_name='ropa',
            name='imagen',
            field=models.ImageField(
                blank=True,
                help_text='Imagen principal del producto',
                null=True,
                upload_to='productos/%Y/%m/%d/',
            ),
        ),
        
        migrations.AddField(
            model_name='ropa',
            name='colores_disponibles',
            field=models.CharField(
                blank=True,
                help_text='Colores disponibles (separados por comas: rojo,azul,blanco)',
                max_length=200,
            ),
        ),
        
        migrations.AddField(
            model_name='ropa',
            name='activo',
            field=models.BooleanField(
                db_index=True,
                default=True,
                help_text='Producto visible en tienda',
            ),
        ),
        
        # Mejorar campo nombre con db_index
        migrations.AlterField(
            model_name='ropa',
            name='nombre',
            field=models.CharField(
                db_index=True,
                help_text='Nombre del producto',
                max_length=100,
            ),
        ),
        
        # Mejorar campo precio con validador
        migrations.AlterField(
            model_name='ropa',
            name='precio',
            field=models.DecimalField(
                decimal_places=2,
                help_text='Precio en ARS',
                max_digits=10,
                validators=[django.core.validators.MinValueValidator(0)],
            ),
        ),
        
        # Mejorar StockPorTalle
        migrations.AddField(
            model_name='stockportalle',
            name='activo',
            field=models.BooleanField(
                default=True,
                help_text='Talle disponible para venta',
            ),
        ),
        
        migrations.AddField(
            model_name='stockportalle',
            name='fecha_actualizacion',
            field=models.DateTimeField(
                auto_now=True,
                help_text='Última actualización de stock',
            ),
        ),
        
        # Mejorar campo talle de StockPorTalle con choices
        migrations.AlterField(
            model_name='stockportalle',
            name='talle',
            field=models.CharField(
                choices=[
                    ('XS', 'Extra Pequeño'),
                    ('S', 'Pequeño'),
                    ('M', 'Mediano'),
                    ('L', 'Grande'),
                    ('XL', 'Extra Grande'),
                    ('XXL', 'XXL'),
                    ('XXXL', 'XXXL'),
                ],
                help_text='Talle de la prenda',
                max_length=10,
            ),
        ),
        
        # Mejorar campo stock con validador
        migrations.AlterField(
            model_name='stockportalle',
            name='stock',
            field=models.PositiveIntegerField(
                default=0,
                help_text='Cantidad disponible',
                validators=[django.core.validators.MinValueValidator(0)],
            ),
        ),
    ]

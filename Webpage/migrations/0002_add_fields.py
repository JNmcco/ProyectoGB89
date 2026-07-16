# Generated migration - Adicionar campos y modelos a Webpage
# Basado en cambios manuales a models.py

from django.db import migrations, models
import django.db.models.deletion
import django.core.validators
from decimal import Decimal


class Migration(migrations.Migration):

    dependencies = [
        ('Webpage', '0001_initial'),
        ('auth', '0001_initial'),  # Para User model
    ]

    operations = [
        # Agregar campos a Pedido
        migrations.AddField(
            model_name='pedido',
            name='estado',
            field=models.CharField(
                choices=[
                    ('pendiente', 'Pendiente de Confirmación'),
                    ('confirmado', 'Confirmado'),
                    ('enviado', 'Enviado'),
                    ('entregado', 'Entregado'),
                    ('cancelado', 'Cancelado'),
                ],
                db_index=True,
                default='pendiente',
                help_text='Estado del pedido',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='pedido',
            name='actualizado',
            field=models.DateTimeField(auto_now=True, help_text='Última actualización'),
        ),
        migrations.AddField(
            model_name='pedido',
            name='codigo_postal',
            field=models.CharField(blank=True, help_text='Código postal', max_length=10),
        ),
        migrations.AddField(
            model_name='pedido',
            name='ciudad',
            field=models.CharField(blank=True, help_text='Ciudad', max_length=100),
        ),
        migrations.AddField(
            model_name='pedido',
            name='notas',
            field=models.TextField(blank=True, help_text='Notas adicionales del cliente'),
        ),
        
        # Mejorar campo metodo_pago con choices
        migrations.AlterField(
            model_name='pedido',
            name='metodo_pago',
            field=models.CharField(
                choices=[
                    ('transferencia', 'Transferencia Bancaria'),
                    ('tarjeta', 'Tarjeta de Crédito'),
                    ('efectivo', 'Efectivo en Sucursal'),
                    ('mercadopago', 'Mercado Pago'),
                ],
                default='transferencia',
                help_text='Método de pago elegido',
                max_length=20,
            ),
        ),
        
        # Mejorar campo telefono con validador
        migrations.AlterField(
            model_name='pedido',
            name='telefono',
            field=models.CharField(
                help_text='Teléfono de contacto',
                max_length=20,
                validators=[
                    django.core.validators.RegexValidator(
                        message='Ingrese un teléfono válido',
                        regex='^\\+?[0-9\\-\\s\\(\\)]{7,20}$',
                    ),
                ],
            ),
        ),
        
        # Mejorar campo total con validador
        migrations.AlterField(
            model_name='pedido',
            name='total',
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                help_text='Monto total del pedido',
                max_digits=10,
                validators=[django.core.validators.MinValueValidator(Decimal('0.00'))],
            ),
        ),
        
        # Agregar Meta verbose_name a Pedido (se aplica automáticamente)
        # No requiere migration operation
        
        # Mejorar ItemPedido - agregar validadores
        migrations.AlterField(
            model_name='itempedido',
            name='cantidad',
            field=models.PositiveIntegerField(
                default=1,
                help_text='Cantidad de unidades',
                validators=[django.core.validators.MinValueValidator(1)],
            ),
        ),
        
        migrations.AlterField(
            model_name='itempedido',
            name='precio_unitario',
            field=models.DecimalField(
                decimal_places=2,
                help_text='Precio por unidad al momento de la compra',
                max_digits=10,
                validators=[django.core.validators.MinValueValidator(Decimal('0.00'))],
            ),
        ),
        
        # Crear nuevo modelo ItemCarrito
        migrations.CreateModel(
            name='ItemCarrito',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('cantidad', models.PositiveIntegerField(
                    default=1,
                    help_text='Cantidad de unidades',
                    validators=[django.core.validators.MinValueValidator(1)],
                )),
                ('talle', models.CharField(help_text='Talle seleccionado', max_length=10)),
                ('color', models.CharField(blank=True, help_text='Color seleccionado', max_length=30)),
                ('agregado', models.DateTimeField(auto_now_add=True, help_text='Fecha cuando fue agregado al carrito')),
                ('actualizado', models.DateTimeField(auto_now=True, help_text='Última actualización')),
                ('producto', models.ForeignKey(help_text='Producto en carrito', on_delete=django.db.models.deletion.CASCADE, to='ropa.ropa')),
                ('usuario', models.ForeignKey(
                    help_text='Usuario dueño del carrito',
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='carrito_items',
                    to='auth.user',
                )),
            ],
            options={
                'verbose_name': 'Artículo del Carrito',
                'verbose_name_plural': 'Artículos del Carrito',
                'ordering': ['-agregado'],
            },
        ),
        
        # Agregar constraint único a ItemCarrito
        migrations.AlterUniqueTogether(
            name='itemcarrito',
            unique_together={('usuario', 'producto', 'talle', 'color')},
        ),
    ]

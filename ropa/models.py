from django.db import models
from django.core.validators import MinValueValidator
from django.urls import reverse


class Ropa(models.Model):
    """Modelo base para prendas de ropa con herencia."""
    
    CATEGORIA_CHOICES = [
        ('abrigo', 'Abrigo'),
        ('remera', 'Remera'),
        ('pantalon', 'Pantalón'),
        ('mameluco', 'Mameluco'),
    ]
    
    nombre = models.CharField(
        max_length=100, 
        db_index=True,
        help_text="Nombre del producto"
    )
    Nroarticulo = models.IntegerField(
        unique=True,
        help_text="Número único de artículo"
    )
    categoria = models.CharField(
        max_length=20,
        choices=CATEGORIA_CHOICES,
        db_index=True,
        default='remera',
        help_text="Categoría general del producto"
    )
    descripcion = models.TextField(
        help_text="Descripción detallada del producto"
    )
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Precio en ARS"
    )
    imagen = models.ImageField(
        upload_to='productos/%Y/%m/%d/',
        blank=True,
        null=True,
        help_text="Imagen principal del producto"
    )
    colores_disponibles = models.CharField(
        max_length=200,
        blank=True,
        help_text="Colores disponibles (separados por comas: rojo,azul,blanco)"
    )
    activo = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Producto visible en tienda"
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de creación"
    )
    fecha_actualizacion = models.DateTimeField(
        auto_now=True,
        help_text="Última actualización"
    )

    class Meta:
        verbose_name = "Prenda de Ropa"
        verbose_name_plural = "Prendas de Ropa"
        ordering = ['-fecha_actualizacion']

    def __str__(self):
        return f"{self.nombre} (${self.precio})"

    def get_absolute_url(self):
        """URL canónica del producto."""
        return reverse('ropa:detalle', kwargs={'pk': self.pk})

    def stock_total(self):
        """Retorna stock total del producto (suma de todos los talles)."""
        return self.stocks.aggregate(
            total=models.Sum('stock')
        )['total'] or 0

    def get_stock_por_talle(self):
        """Retorna diccionario {talle: stock} para disponibilidad."""
        return {s.talle: s.stock for s in self.stocks.filter(stock__gt=0)}

    @classmethod
    def crear_articulo(cls, nombre, Nroarticulo, descripcion, precio, stock_por_talle, **kwargs):
        """Crear un artículo con stock específico por talle."""
        articulo = cls.objects.create(
            nombre=nombre,
            Nroarticulo=Nroarticulo,
            descripcion=descripcion,
            precio=precio,
            **kwargs
        )

        for talle, stock in stock_por_talle.items():
            StockPorTalle.objects.create(
                ropa=articulo,
                talle=talle,
                stock=stock,
            )

        return articulo


class StockPorTalle(models.Model):
    """Stock desagregado por talle de prenda."""
    
    TALLE_CHOICES = [
        ('XS', 'Extra Pequeño'),
        ('S', 'Pequeño'),
        ('M', 'Mediano'),
        ('L', 'Grande'),
        ('XL', 'Extra Grande'),
        ('XXL', 'XXL'),
        ('XXXL', 'XXXL'),
    ]
    
    ropa = models.ForeignKey(
        Ropa,
        on_delete=models.CASCADE,
        related_name='stocks',
        help_text="Producto"
    )
    talle = models.CharField(
        max_length=10,
        choices=TALLE_CHOICES,
        help_text="Talle de la prenda"
    )
    stock = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Cantidad disponible"
    )
    activo = models.BooleanField(
        default=True,
        help_text="Talle disponible para venta"
    )
    fecha_actualizacion = models.DateTimeField(
        auto_now=True,
        help_text="Última actualización de stock"
    )

    class Meta:
        verbose_name = "Stock por Talle"
        verbose_name_plural = "Stocks por Talle"
        unique_together = ('ropa', 'talle')
        ordering = ['ropa', 'talle']

    def __str__(self):
        return f"{self.ropa.nombre} - Talle {self.talle}: {self.stock} unidades"

    def disponible(self):
        """¿Este talle tiene stock disponible?"""
        return self.stock > 0 and self.activo


# Herencia de modelos para diferentes tipos de ropa
class Abrigo(Ropa):
    class Meta:
        verbose_name = "Abrigo"
        verbose_name_plural = "Abrigos"

    def save(self, *args, **kwargs):
        self.categoria = 'abrigo'
        super().save(*args, **kwargs)


class Remera(Ropa):
    class Meta:
        verbose_name = "Remera"
        verbose_name_plural = "Remeras"

    def save(self, *args, **kwargs):
        self.categoria = 'remera'
        super().save(*args, **kwargs)


class Pantalon(Ropa):
    class Meta:
        verbose_name = "Pantalón"
        verbose_name_plural = "Pantalones"

    def save(self, *args, **kwargs):
        self.categoria = 'pantalon'
        super().save(*args, **kwargs)


class Mameluco(Ropa):
    class Meta:
        verbose_name = "Mameluco"
        verbose_name_plural = "Mamelucos"

    def save(self, *args, **kwargs):
        self.categoria = 'mameluco'
        super().save(*args, **kwargs)


class ImagenProducto(models.Model):
    """Galería de imágenes para cada producto."""
    
    producto = models.ForeignKey(
        Ropa,
        on_delete=models.CASCADE,
        related_name='imagenes',
        help_text="Producto asociado"
    )
    imagen = models.ImageField(
        upload_to='productos/galeria/%Y/%m/%d/',
        help_text="Imagen del producto"
    )
    descripcion = models.CharField(
        max_length=100,
        blank=True,
        help_text="Descripción de la imagen (ej: Vista frontal, Detalle)"
    )
    es_principal = models.BooleanField(
        default=False,
        help_text="Mostrar como imagen principal en catálogo"
    )
    orden = models.PositiveIntegerField(
        default=0,
        help_text="Orden de visualización en galería"
    )
    activo = models.BooleanField(
        default=True,
        help_text="Mostrar esta imagen en la tienda"
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        help_text="Fecha de subida"
    )

    class Meta:
        verbose_name = "Imagen de Producto"
        verbose_name_plural = "Imágenes de Productos"
        ordering = ['orden', 'fecha_creacion']

    def __str__(self):
        return f"{self.producto.nombre} - {self.descripcion or 'Sin descripción'}"

    def save(self, *args, **kwargs):
        # Si es principal, desmarcar otras
        if self.es_principal:
            ImagenProducto.objects.filter(
                producto=self.producto,
                es_principal=True
            ).exclude(pk=self.pk).update(es_principal=False)
        
        super().save(*args, **kwargs)

from django.db import models

class Ropa(models.Model):
    nombre = models.CharField(max_length=100)
    Nroarticulo = models.IntegerField(unique=True)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nombre


class Abrigo(Ropa):
    class Meta:
        verbose_name = "Abrigo"
        verbose_name_plural = "Abrigos"


class Remera(Ropa):
    class Meta:
        verbose_name = "Remera"
        verbose_name_plural = "Remeras"


class Pantalon(Ropa):
    class Meta:
        verbose_name = "Pantalón"
        verbose_name_plural = "Pantalones"


class Mameluco(Ropa):
    class Meta:
        verbose_name = "Mameluco"
        verbose_name_plural = "Mamelucos"

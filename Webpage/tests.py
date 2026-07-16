from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from ropa.models import Ropa, StockPorTalle
from Webpage.models import Pedido


class CatalogoYDetalleTests(TestCase):
    def setUp(self):
        self.producto = Ropa.objects.create(
            nombre='Remera test',
            Nroarticulo=1001,
            descripcion='Prenda de prueba para el catálogo.',
            precio='15000.00',
        )
        StockPorTalle.objects.create(ropa=self.producto, talle='M', stock=5)

    def test_catalogo_muestra_producto(self):
        response = self.client.get(reverse('catalogo'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.producto.nombre)

    def test_detalle_producto_muestra_formulario(self):
        response = self.client.get(reverse('producto_detalle', args=[self.producto.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.producto.nombre)
        self.assertContains(response, 'Color')
        self.assertContains(response, 'Talle')


class RegistroYCompraTests(TestCase):
    def setUp(self):
        self.producto = Ropa.objects.create(
            nombre='Pantalón test',
            Nroarticulo=1002,
            descripcion='Prenda para pruebas de compra.',
            precio='20000.00',
        )
        StockPorTalle.objects.create(ropa=self.producto, talle='L', stock=3)

    def test_registro_crea_usuario(self):
        response = self.client.post(reverse('registro'), {
            'username': 'nuevo_cliente',
            'email': 'nuevo@example.com',
            'password1': 'MuySegura123!',
            'password2': 'MuySegura123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='nuevo_cliente').exists())

    def test_checkout_anonimo_crea_pedido(self):
        session = self.client.session
        session['carrito'] = {str(self.producto.pk): {'cantidad': 1, 'talle': 'L', 'color': 'Negro'}}
        session.save()

        response = self.client.post(reverse('finalizar_compra'), {
            'nombre': 'Ana',
            'apellido': 'Lopez',
            'email': 'ana@example.com',
            'telefono': '123456',
            'direccion': 'Calle 123',
            'metodo_pago': 'Transferencia',
        })

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Pedido.objects.filter(email='ana@example.com').exists())

from django.urls import reverse

from rest_framework.test import APITestCase

from .models import Categoria, Producto
from .serializers import ProductoSerializer


class ProductoReadApiTests(APITestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(
            nombre='Herramientas',
            descripcion='Herramientas de mano.',
        )
        self.producto = Producto.objects.create(
            nombre='Martillo API',
            categoria=self.categoria,
            precio='3500.00',
            stock=12,
            imagen_url='https://example.com/martillo.jpg',
        )

    def test_list_is_public_and_returns_json(self):
        response = self.client.get(reverse('api_producto_list'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(response.json(), [{
            'id': self.producto.pk,
            'nombre': 'Martillo API',
            'categoria': self.categoria.pk,
            'precio': '3500.00',
            'stock': 12,
        }])

    def test_api_does_not_negotiate_html_responses(self):
        response = self.client.get(
            reverse('api_producto_list'),
            HTTP_ACCEPT='text/html',
        )

        self.assertEqual(response.status_code, 406)
        self.assertEqual(response['Content-Type'], 'application/json')

    def test_detail_returns_existing_product_as_json(self):
        response = self.client.get(reverse(
            'api_producto_detail',
            kwargs={'pk': self.producto.pk},
        ))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(response.json()['id'], self.producto.pk)

    def test_detail_returns_json_404_for_missing_product(self):
        response = self.client.get(reverse(
            'api_producto_detail',
            kwargs={'pk': self.producto.pk + 1},
        ))

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response['Content-Type'], 'application/json')

    def test_serializer_rejects_invalid_price_and_stock(self):
        invalid_price = ProductoSerializer(data={
            'nombre': 'Producto inválido',
            'categoria': self.categoria.pk,
            'precio': '0.00',
            'stock': 1,
        })
        invalid_stock = ProductoSerializer(data={
            'nombre': 'Producto inválido',
            'categoria': self.categoria.pk,
            'precio': '10.00',
            'stock': -1,
        })

        self.assertFalse(invalid_price.is_valid())
        self.assertIn('precio', invalid_price.errors)
        self.assertFalse(invalid_stock.is_valid())
        self.assertIn('stock', invalid_stock.errors)

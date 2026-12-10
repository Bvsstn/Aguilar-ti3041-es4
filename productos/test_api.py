from decimal import Decimal

from django.urls import reverse

from rest_framework.test import APITestCase

from .models import Categoria, Producto
from .serializers import ProductoSerializer


class ProductoApiTests(APITestCase):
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
            'imagen_url': 'https://example.com/producto.jpg',
        })
        invalid_stock = ProductoSerializer(data={
            'nombre': 'Producto inválido',
            'categoria': self.categoria.pk,
            'precio': '10.00',
            'stock': -1,
            'imagen_url': 'https://example.com/producto.jpg',
        })

        self.assertFalse(invalid_price.is_valid())
        self.assertIn('precio', invalid_price.errors)
        self.assertFalse(invalid_stock.is_valid())
        self.assertIn('stock', invalid_stock.errors)

    def test_create_returns_201_and_stores_product(self):
        response = self.client.post(
            reverse('api_producto_list'),
            {
                'nombre': 'Taladro API',
                'categoria': self.categoria.pk,
                'precio': '29990.00',
                'stock': 5,
                'imagen_url': 'https://example.com/taladro.jpg',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response['Content-Type'], 'application/json')
        producto = Producto.objects.get(nombre='Taladro API')
        self.assertEqual(producto.categoria, self.categoria)
        self.assertEqual(producto.precio, Decimal('29990.00'))
        self.assertEqual(producto.stock, 5)
        self.assertEqual(producto.imagen_url, 'https://example.com/taladro.jpg')

    def test_invalid_create_returns_400_without_creating_product(self):
        payload = {
            'nombre': 'Producto inválido',
            'categoria': self.categoria.pk,
            'precio': '0.00',
            'stock': -1,
            'imagen_url': 'https://example.com/producto.jpg',
        }

        response = self.client.post(
            reverse('api_producto_list'),
            payload,
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('precio', response.json())
        self.assertIn('stock', response.json())
        self.assertFalse(Producto.objects.filter(
            nombre='Producto inválido',
        ).exists())

    def test_create_without_image_url_returns_400(self):
        response = self.client.post(
            reverse('api_producto_list'),
            {
                'nombre': 'Producto sin imagen',
                'categoria': self.categoria.pk,
                'precio': '1000.00',
                'stock': 2,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('imagen_url', response.json())
        self.assertFalse(Producto.objects.filter(
            nombre='Producto sin imagen',
        ).exists())

    def test_put_and_patch_update_product(self):
        url = reverse('api_producto_detail', kwargs={'pk': self.producto.pk})
        put_response = self.client.put(
            url,
            {
                'nombre': 'Martillo actualizado',
                'categoria': self.categoria.pk,
                'precio': '4200.00',
                'stock': 8,
                'imagen_url': 'https://example.com/martillo-nuevo.jpg',
            },
            format='json',
        )

        self.assertEqual(put_response.status_code, 200)
        self.assertEqual(put_response['Content-Type'], 'application/json')
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.nombre, 'Martillo actualizado')
        self.assertEqual(self.producto.precio, Decimal('4200.00'))

        patch_response = self.client.patch(
            url,
            {'stock': 3},
            format='json',
        )

        self.assertEqual(patch_response.status_code, 200)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 3)

    def test_delete_returns_204_and_removes_product(self):
        response = self.client.delete(reverse(
            'api_producto_detail',
            kwargs={'pk': self.producto.pk},
        ))

        self.assertEqual(response.status_code, 204)
        self.assertFalse(Producto.objects.filter(pk=self.producto.pk).exists())

    def test_delete_missing_product_returns_404(self):
        response = self.client.delete(reverse(
            'api_producto_detail',
            kwargs={'pk': self.producto.pk + 1},
        ))

        self.assertEqual(response.status_code, 404)

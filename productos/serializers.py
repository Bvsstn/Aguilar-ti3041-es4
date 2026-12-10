from rest_framework import serializers
from .models import Producto

class ProductoSerializer(serializers.ModelSerializer):
    imagen_url = serializers.URLField(
        required=False,
        allow_blank=True,
        write_only=True,
    )

    class Meta:
        model = Producto
        fields = ['id', 'nombre', 'categoria', 'precio', 'stock', 'imagen_url']

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError("El precio debe ser mayor a 0.")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("El stock no puede ser negativo.")
        return value

    def validate(self, attrs):
        imagen_url = attrs.get(
            'imagen_url',
            getattr(self.instance, 'imagen_url', ''),
        )
        imagen_archivo = getattr(self.instance, 'imagen_archivo', None)
        if not imagen_url and not imagen_archivo:
            raise serializers.ValidationError(
                {'imagen_url': 'Debes proporcionar una imagen URL para el producto.'}
            )
        return attrs
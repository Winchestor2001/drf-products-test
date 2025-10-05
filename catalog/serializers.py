from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id","title","description","image"]


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), write_only=True, source="category",
        required=False, allow_null=True
    )
    class Meta:
        model = Product
        fields = ["id","title","price","image","description","category","category_id","created_at","updated_at"]

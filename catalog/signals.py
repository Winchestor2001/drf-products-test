from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Product
from .search import index_product, delete_product


@receiver(post_save, sender=Product)
def product_saved(sender, instance: Product, **kwargs):
    """Keep Elasticsearch in sync when a product is created/updated."""
    try:
        index_product(instance)
    except Exception as exc:
        print(f"[ES] index failed: {exc}")


@receiver(post_delete, sender=Product)
def product_deleted(sender, instance: Product, **kwargs):
    """Remove product from Elasticsearch when deleted."""
    try:
        delete_product(instance.id)
    except Exception as exc:
        print(f"[ES] delete failed: {exc}")

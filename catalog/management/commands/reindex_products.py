from django.core.management.base import BaseCommand
from catalog.models import Product
from catalog.search import get_client, ensure_index, index_name, serialize_product


class Command(BaseCommand):
    help = "Rebuild the Elasticsearch product index from the database."
    def handle(self, *args, **options):
        client = get_client()
        ensure_index(client)
        self.stdout.write(self.style.WARNING("Clearing index..."))
        client.delete_by_query(index=index_name(), body={"query": {"match_all": {}}}, refresh=True, ignore=[404])
        self.stdout.write(self.style.WARNING("Indexing products..."))
        for p in Product.objects.all():
            client.index(index=index_name(), id=str(p.id), document=serialize_product(p))
        client.indices.refresh(index=index_name())
        self.stdout.write(self.style.SUCCESS("Reindex complete."))

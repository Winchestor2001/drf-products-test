"""
Elasticsearch helpers for indexing/searching products. Kept minimal
and decoupled so they can be reused from signals and views.
"""
from typing import Dict, Any
from django.conf import settings
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import NotFoundError


def get_client() -> Elasticsearch:
    """Create an Elasticsearch client using settings. Security disabled in dev compose."""
    conf = settings.ELASTICSEARCH
    return Elasticsearch(f"{conf['SCHEME']}://{conf['HOST']}:{conf['PORT']}")


def index_name() -> str:
    return settings.ELASTICSEARCH["INDEX"]


def ensure_index(client: Elasticsearch) -> None:
    """Ensure index exists with a simple mapping. Safe to call multiple times."""
    idx = index_name()
    mapping = {
        "mappings": {
            "properties": {
                "id": {"type": "keyword"},
                "title": {"type": "text"},
                "description": {"type": "text"},
                "price": {"type": "double"},
                "category": {"type": "keyword"},
                "created_at": {"type": "date"},
                "updated_at": {"type": "date"},
            }
        }
    }
    if not client.indices.exists(index=idx):
        client.indices.create(index=idx, **mapping)


def serialize_product(product) -> Dict[str, Any]:
    """Convert a Product instance to a dict suitable for Elasticsearch."""
    return {
        "id": str(product.id),
        "title": product.title,
        "description": product.description or "",
        "price": float(product.price),
        "category": str(product.category_id) if product.category_id else None,
        "created_at": product.created_at,
        "updated_at": product.updated_at,
    }


def index_product(product) -> None:
    client = get_client()
    ensure_index(client)
    client.index(index=index_name(), id=str(product.id), document=serialize_product(product), refresh="wait_for")


def delete_product(product_id) -> None:
    client = get_client()
    try:
        client.delete(index=index_name(), id=str(product_id), refresh="wait_for")
    except NotFoundError:
        pass


def search_products(query: str, from_: int = 0, size: int = 10):
    client = get_client()
    ensure_index(client)
    q = {
        "query": {"multi_match": {"query": query, "fields": ["title^3", "description"]}},
        "from": from_,
        "size": size,
    }
    return client.search(index=index_name(), body=q)

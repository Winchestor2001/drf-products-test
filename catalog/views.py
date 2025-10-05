from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer
from .permissions import IsReadOnlyOrAuthenticated
from .search import search_products


class CategoryViewSet(viewsets.ModelViewSet):
    """CRUD for Category (read open, writes require JWT)."""
    queryset = Category.objects.all().order_by("id")
    serializer_class = CategorySerializer
    permission_classes = [IsReadOnlyOrAuthenticated]


class ProductViewSet(viewsets.ModelViewSet):
    """CRUD for Product (read open, writes require JWT)."""
    queryset = Product.objects.select_related("category").all().order_by("-created_at")
    serializer_class = ProductSerializer
    permission_classes = [IsReadOnlyOrAuthenticated]
    filterset_fields = ["category"]
    search_fields = ["title","description"]
    ordering_fields = ["created_at","price","title"]


@api_view(["GET"])
@permission_classes([AllowAny])
def search_view(request):
    """Elasticsearch-powered search endpoint."""
    q = request.query_params.get("q","").strip()
    if not q:
        return Response({"detail":"Query 'q' is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        page = max(int(request.query_params.get("page","1")), 1)
    except ValueError:
        page = 1
    try:
        page_size = min(max(int(request.query_params.get("page_size","10")), 1), 100)
    except ValueError:
        page_size = 10
    from_ = (page-1)*page_size
    try:
        es_res = search_products(q, from_=from_, size=page_size)
        hits = es_res.get("hits", {}).get("hits", [])
        total = es_res.get("hits", {}).get("total", {}).get("value", 0)
        ids = [h.get("_id") for h in hits]
        products = list(Product.objects.filter(id__in=ids).select_related("category"))
        products.sort(key=lambda p: ids.index(str(p.id)) if str(p.id) in ids else 9999)
        data = ProductSerializer(products, many=True).data
        return Response({"count": total, "page": page, "page_size": page_size, "results": data})
    except Exception as exc:
        return Response({"count": 0, "page": page, "page_size": page_size, "results": [], "warning": str(exc)}, status=200)

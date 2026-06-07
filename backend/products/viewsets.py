from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework import mixins, viewsets
from .serializers import Product, ProductSerializer


@extend_schema_view(
    list=extend_schema(operation_id="product_list_view"),
    retrieve=extend_schema(operation_id="product_detail_view"),
)
class ProductViewSet(viewsets.ModelViewSet):
    """
    get -> list -> Queryset
    get -> retrieve -> Product Instance Detail View
    post -> create -> New Instance
    put -> Update
    patch -> Partial Update
    delete -> Destroy
    """

    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_field = "pk"


class ProductGenericViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    """
    get -> list -> Queryset
    get -> retrieve -> Product Instance Detail View
    """

    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_field = "pk"

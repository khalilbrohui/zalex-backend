from django.db import DatabaseError, OperationalError
from django.db.models import ObjectDoesNotExist
from django.conf import settings
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics, mixins, status
from rest_framework.exceptions import APIException, NotFound, ValidationError
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.views import exception_handler


from .models import Menu
from .serializers import Product, ProductSerializer, MenuSerializer, Category


@extend_schema_view(get=extend_schema(operation_id="product_list_view"))
class ProductListAPIView(generics.ListAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]


product_list_view = ProductListAPIView.as_view()


class RelatedProductListView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        product_id = self.kwargs.get("product_id")
        # Fetch related products and exclude the given product ID
        return Product.objects.exclude(pk=product_id).prefetch_related("categories")[:5]


class ProductDetailAPIView(generics.RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]


product_detail_view = ProductDetailAPIView.as_view()


# class ProductMixinView(
#     mixins.CreateModelMixin,
#     mixins.UpdateModelMixin,
#     mixins.DestroyModelMixin,
#     mixins.ListModelMixin,
#     mixins.RetrieveModelMixin,
#     generics.GenericAPIView,
# ):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]
#     lookup_field = "pk"

#     def get(self, request, *args, **kwargs):
#         print(args, kwargs)
#         pk = kwargs.get("pk")
#         if pk is not None:
#             return self.retrieve(request, *args, **kwargs)
#         return self.list(request, *args, **kwargs)

#     def post(self, request, *args, **kwargs):
#         return self.create(request, *args, **kwargs)

#     def put(self, request, *args, **kwargs):
#         return self.update(request, *args, **kwargs)

#     def delete(self, request, *args, **kwargs):
#         return self.destroy(request, *args, **kwargs)

#     def perform_update(self, serializer):
#         instance = serializer.save()
#         if not instance.content:
#             instance.content = instance.title
#         return super().perform_update(serializer)

#     def perform_create(self, serializer):
#         print(serializer.validated_data)
#         title = serializer.validated_data.get("title")
#         content = serializer.validated_data.get("content") or None
#         if content is None:
#             content = title
#         serializer.save(content=content)
#         return super().perform_create(serializer)


# product_mixin_view = ProductMixinView.as_view()


# @api_view(["GET", "POST"])
# def product_alt_view(request, pk=None, *args, **kwargs):
#     method = request.method

#     if method == "GET":
#         pass
#         # url_args??
#         # get reques => detail view
#         if pk is not None:
#             obj = get_object_or_404(Product, pk=pk)
#             data = ProductSerializer(obj, many=False).data
#             return Response(data)

#         # list view
#         queryset = Product.objects.all()
#         data = ProductSerializer(queryset, many=True).data
#         return Response(data)
#     if method == "POST":
#         # create an item
#         serializer = ProductSerializer(data=request.data)
#         if serializer.is_valid():
#             print(serializer.validated_data)
#             title = serializer.validated_data.get("title")
#             content = serializer.validated_data.get("content") or None
#             if content is None:
#                 content = title
#             serializer.save(content=content)
#             return Response(serializer.data)


# class HotDealsView(generics.ListAPIView):
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

#     def get_queryset(self):
#         now = timezone.now()

#         # Get products with active discounts of 10% or more
#         hot_deal_products = Product.objects.filter(
#             discount__gt=0,
#             discount_start__lte=now,
#             discount_end__gte=now,
#         ).prefetch_related("categories")

#         return hot_deal_products

#     def get(self, request, *args, **kwargs):
#         queryset = self.get_queryset()
#         serializer = self.get_serializer(queryset, many=True)
#         return Response(serializer.data)


class HotDealsView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        try:
            now = timezone.now()
            # Get products with active discounts of 10% or more
            hot_deal_products = Product.objects.filter(
                discount__gt=0,
                discount_start__lte=now,
                discount_end__gte=now,
            ).prefetch_related("categories")
            return hot_deal_products
        except Exception as e:
            raise APIException(f"Error fetching hot deals: {str(e)}")

    def get(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            serializer = self.get_serializer(queryset, many=True)
            if not queryset.exists():
                return Response(
                    {"error": "No hot deals available at the moment."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            return Response(serializer.data, status=status.HTTP_200_OK)
        except APIException as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            return Response(
                {"error": "An unexpected error occurred."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class DiscountedProductsView(generics.ListAPIView):
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

#     def get(self, request):
#         now = timezone.now()
#         # Fetch products with active discounts
#         products = Product.objects.filter(discount__gt=0, discount_end__gte=now)
#         serializer = ProductSerializer(products, many=True)
#         return Response(serializer.data)


class DiscountedProductsView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            now = timezone.now()
            # Fetch products with active discounts
            products = Product.objects.filter(discount__gt=0, discount_end__gte=now)
            if not products.exists():
                return Response(
                    {"error": "No discounted products are available."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            serializer = ProductSerializer(products, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Product.DoesNotExist:
            return Response(
                {"error": "Product model not found."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as e:
            return Response(
                {"error": f"An unexpected error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class PopularSalesView(generics.ListAPIView):
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

#     def get_queryset(self):
#         # Fetch products ordered by sales count (example logic)
#         queryset = Product.objects.order_by("-sales_count")[
#             :10
#         ]  # Example: top 10 popular products

#         return queryset

#     def get(self, request, *args, **kwargs):
#         queryset = self.get_queryset()
#         serializer = self.get_serializer(queryset, many=True)
#         return Response(serializer.data)


class PopularSalesView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        try:
            queryset = Product.objects.order_by("-sales_count")[:10]
            if not queryset:
                raise NotFound("No popular products found.")
            return queryset
        except DatabaseError:
            raise DatabaseError("A database error occurred. Please try again later.")
        except OperationalError:
            raise OperationalError(
                "The database is currently unavailable. Please contact support."
            )

    def get(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except NotFound as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_404_NOT_FOUND,
            )
        except DatabaseError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as e:
            return Response(
                {"error": "An unexpected error occurred."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class MenuListView(generics.ListAPIView):
#     queryset = Menu.objects.all()
#     serializer_class = MenuSerializer
#     permission_classes = [AllowAny]


class MenuListView(generics.ListAPIView):
    queryset = Menu.objects.all()
    serializer_class = MenuSerializer
    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        try:
            # Ensure queryset exists
            queryset = self.get_queryset()
            if not queryset.exists():
                raise NotFound(
                    detail="No menu items found.", code=status.HTTP_404_NOT_FOUND
                )

            # Serialize and return response
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except NotFound as e:
            # Handle not found errors explicitly
            return Response({"error": str(e)}, status=e.status_code)

        except APIException as e:
            # Handle generic API exceptions
            return Response({"error": str(e)}, status=e.status_code)

        except Exception as e:
            # Handle unexpected errors
            return Response(
                {"error": "An unexpected error occurred. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class MenuDetailView(generics.RetrieveAPIView):
#     queryset = Menu.objects.all()
#     serializer_class = MenuSerializer
#     lookup_field = "id"


class MenuDetailView(generics.RetrieveAPIView):
    queryset = Menu.objects.all()
    serializer_class = MenuSerializer
    permission_classes = [AllowAny]
    lookup_field = "id"

    def get(self, request, *args, **kwargs):
        try:
            # Attempt to retrieve the object.
            menu = self.get_object()
            serializer = self.get_serializer(menu)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except NotFound:
            # Handle case when the Menu object does not exist.
            return Response(
                {"error": "Menu not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except ValidationError:
            # Handle case when the ID is invalid (e.g., not an integer).
            return Response(
                {"error": "Invalid menu ID."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            # Handle unexpected errors.
            return Response(
                {"error": f"An unexpected error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


import logging

logger = logging.getLogger(__name__)


# class ProductsByMenuView(generics.ListAPIView):
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

#     @extend_schema(operation_id="products_by_menu_list")
#     def get_queryset(self):
#         menu_id = self.kwargs["menu_id"]
#         menu = Menu.objects.get(id=menu_id)
#         categories = menu.categories.all()
#         return Product.objects.filter(categories__in=categories).distinct()

#     def get(self, request, *args, **kwargs):
#         queryset = self.get_queryset()
#         serializer = self.get_serializer(queryset, many=True)
#         return Response(serializer.data)


class ProductsByMenuView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    @extend_schema(operation_id="products_by_menu_list")
    def get_queryset(self):
        try:
            menu_id = self.kwargs["menu_id"]
            menu = Menu.objects.get(id=menu_id)  # Handle Menu not found
        except ObjectDoesNotExist:
            raise NotFound(detail="Menu with the given ID does not exist.")
        except DatabaseError as e:
            raise APIException(detail="A database error occurred: " + str(e))

        categories = menu.categories.all()
        return Product.objects.filter(categories__in=categories).distinct()

    def get(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except APIException as e:
            return Response(
                {"error": str(e.detail)},
                status=getattr(e, "status_code", status.HTTP_500_INTERNAL_SERVER_ERROR),
            )
        except Exception as e:
            # Generic exception handler
            return Response(
                {"error": "An unexpected error occurred. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class ProductsByCategoryView(generics.ListAPIView):
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

#     @extend_schema(operation_id="products_category_list")
#     def get_queryset(self):
#         category_id = self.request.query_params.get("category_id", None)
#         category_name = self.request.query_params.get("category_name", None)

#         # Filter by category ID or name
#         if category_id:
#             category = Category.objects.get(id=category_id)
#             return Product.objects.filter(categories=category).distinct()
#         elif category_name:
#             category = Category.objects.get(name=category_name)
#             return Product.objects.filter(categories=category).distinct()
#         else:
#             # Return an empty queryset if no category parameter is provided
#             return Product.objects.none()

#     def get(self, request, *args, **kwargs):
#         queryset = self.get_queryset()
#         serializer = self.get_serializer(queryset, many=True)
#         return Response(serializer.data)


class ProductsByCategoryView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    @extend_schema(operation_id="products_category_list")
    def get_queryset(self):
        category_id = self.request.query_params.get("category_id", None)
        category_name = self.request.query_params.get("category_name", None)

        try:
            # Filter by category ID or name
            if category_id:
                category = Category.objects.get(id=category_id)
                return Product.objects.filter(categories=category).distinct()
            elif category_name:
                category = Category.objects.get(name=category_name)
                return Product.objects.filter(categories=category).distinct()
            else:
                raise ValidationError(
                    "You must provide either 'category_id' or 'category_name'."
                )
        except Category.DoesNotExist:
            raise NotFound("The specified category does not exist.")
        except ValueError:
            raise ValidationError("Invalid value provided for category filter.")
        except Exception as e:
            raise ValidationError(f"An unexpected error occurred: {str(e)}")

    def get(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except NotFound as e:
            return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response(
                {"error": f"An unexpected error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class NewProductsView(generics.ListAPIView):
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

#     def get_queryset(self):
#         return Product.objects.new_products()


class NewProductsView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        try:
            queryset = Product.objects.new_products()
            if not queryset:
                return Response(
                    {"detail": "No new products found."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            return queryset
        except Exception as e:
            # Handle any unexpected errors and log them if necessary
            return Response(
                {"detail": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def handle_exception(self, exc):
        """
        Override the exception handler to ensure custom error responses.
        """
        response = exception_handler(exc, self.context)
        if response is None:
            # For unexpected errors, we return a generic 500 error
            return Response(
                {"detail": "An unexpected error occurred."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        return response

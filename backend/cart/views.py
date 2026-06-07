from django.core.exceptions import ObjectDoesNotExist
from django.db import IntegrityError
from django.db import transaction, DatabaseError
from rest_framework import generics, status
from rest_framework.exceptions import (
    APIException,
    NotAuthenticated,
    NotFound,
    ValidationError,
    PermissionDenied,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .models import Cart, CartItem, Product
from .serializers import (
    CartSerializer,
    CartItemSerializer,
    BulkAddToCartRequestSerializer,
)


# class CartDetailView(generics.RetrieveAPIView):
#     serializer_class = CartSerializer

#     def get_object(self):
#         cart, created = Cart.objects.get_or_create(user=self.request.user)
#         return cart


class CartDetailView(generics.RetrieveAPIView):
    serializer_class = CartSerializer

    def get_object(self):
        try:
            if not self.request.user.is_authenticated:
                raise NotAuthenticated("User must be authenticated to access the cart.")

            cart, created = Cart.objects.get_or_create(user=self.request.user)
            return cart

        except NotAuthenticated as e:
            raise NotAuthenticated(detail=str(e))

        except Exception as e:
            raise APIException(detail="An unexpected error occurred: " + str(e))

    def handle_exception(self, exc):
        """
        Override to provide a more customized error response.
        """
        if isinstance(exc, NotAuthenticated):
            return Response(
                {"error": str(exc)},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        elif isinstance(exc, PermissionDenied):
            return Response(
                {"error": "You do not have permission to access this resource."},
                status=status.HTTP_403_FORBIDDEN,
            )
        elif isinstance(exc, ObjectDoesNotExist):
            return Response(
                {"error": "The requested cart does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )
        else:
            return Response(
                {"error": "An unexpected error occurred. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class BulkAddToCartView(generics.CreateAPIView):
#     serializer_class = BulkAddToCartRequestSerializer

#     def post(self, request, *args, **kwargs):
#         # print(request.data)
#         cart, created = Cart.objects.get_or_create(user=request.user)
#         serializer = self.get_serializer(data=request.data)

#         if serializer.is_valid():
#             items = serializer.validated_data["items"]

#             # Process each item and create CartItem instances
#             for item_data in items:
#                 product = item_data["product_id"]
#                 quantity = item_data["quantity"]
#                 price = item_data.get("price", None)
#                 size_option = item_data.get("size_option", None)
#                 color_option = item_data.get("color_option", None)

#                 # Check if the item already exists in the cart
#                 cart_item = CartItem.objects.filter(cart=cart, product=product).first()

#                 if cart_item:
#                     # Item exists, increase quantity
#                     cart_item.quantity += quantity
#                     cart_item.size_option = product.available_size_options.filter(
#                         size=size_option
#                     ).first()
#                     cart_item.color_option = color_option
#                     cart_item.price = (
#                         price or cart_item.price
#                     )  # Use provided price or keep existing
#                     cart_item.save()

#                 else:
#                     # Item doesn't exist, create a new one
#                     CartItem.objects.create(
#                         cart=cart,
#                         product=product,
#                         quantity=quantity,
#                         size_option=product.available_size_options.filter(
#                             size=size_option
#                         ).first(),
#                         color_option=color_option,
#                         price=price,
#                     )

#             return Response(
#                 {"message": "Items added successfully"},
#                 status=status.HTTP_200_OK,
#             )

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BulkAddToCartView(generics.CreateAPIView):
    serializer_class = BulkAddToCartRequestSerializer

    def post(self, request, *args, **kwargs):
        try:
            # Ensure the user is authenticated
            if not request.user.is_authenticated:
                return Response(
                    {"error": "Authentication required to add items to cart."},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            cart, created = Cart.objects.get_or_create(user=request.user)
            serializer = self.get_serializer(data=request.data)

            if not serializer.is_valid():
                return Response(
                    {"error": "Invalid request data.", "details": serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            items = serializer.validated_data["items"]

            # Use a transaction to ensure atomicity
            with transaction.atomic():
                for item_data in items:
                    try:
                        product_id = item_data["product_id"]
                        quantity = item_data["quantity"]
                        price = item_data.get("price", None)
                        size_option = item_data.get("size_option", None)
                        color_option = item_data.get("color_option", None)

                        # Ensure the product exists
                        product = Product.objects.get(id=product_id)

                        # Check if the item already exists in the cart
                        cart_item = CartItem.objects.filter(
                            cart=cart, product=product
                        ).first()

                        if cart_item:
                            # Item exists, update the details
                            cart_item.quantity += quantity
                            cart_item.size_option = (
                                product.available_size_options.filter(
                                    size=size_option
                                ).first()
                            )
                            cart_item.color_option = color_option
                            cart_item.price = price or cart_item.price
                            cart_item.save()
                        else:
                            # Item doesn't exist, create a new one
                            CartItem.objects.create(
                                cart=cart,
                                product=product,
                                quantity=quantity,
                                size_option=product.available_size_options.filter(
                                    size=size_option
                                ).first(),
                                color_option=color_option,
                                price=price,
                            )
                    except ObjectDoesNotExist:
                        return Response(
                            {"error": f"Product with ID {product_id} not found."},
                            status=status.HTTP_404_NOT_FOUND,
                        )
                    except ValidationError as e:
                        return Response(
                            {"error": "Invalid product data.", "details": str(e)},
                            status=status.HTTP_400_BAD_REQUEST,
                        )

            return Response(
                {"message": "Items added successfully"},
                status=status.HTTP_200_OK,
            )

        except DatabaseError as db_err:
            return Response(
                {"error": "Database error occurred.", "details": str(db_err)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as e:
            return Response(
                {"error": "An unexpected error occurred.", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class AddToCartView(generics.CreateAPIView):
#     serializer_class = CartItemSerializer

#     def post(self, request, *args, **kwargs):
#         cart, created = Cart.objects.get_or_create(user=request.user)
#         product_id = request.data.get("product_id")
#         price = request.data.get("price", None)
#         quantity = request.data.get("quantity", 1)
#         size_option = request.data.get("size_option", None)
#         color_option = request.data.get("color_option", None)

#         try:
#             product = Product.objects.get(product_id=product_id)
#         except Product.DoesNotExist:
#             return Response(
#                 {"detail": "Product not found."}, status=status.HTTP_404_NOT_FOUND
#             )

#         # Convert ManyRelatedManager to a list for size options
#         available_size_options = list(product.available_size_options.all())

#         # No need for .all() on available_color_options if it's already a list
#         available_color_options = product.available_color_options

#         # Validate size_option
#         if size_option and size_option not in [
#             option.size for option in available_size_options
#         ]:
#             return Response(
#                 {
#                     "size_option": "Selected size option is not available for this product."
#                 },
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         # Validate color_option
#         if color_option and color_option not in available_color_options:
#             return Response(
#                 {
#                     "color_option": "Selected color option is not available for this product."
#                 },
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         # Check if the item already exists in the cart
#         cart_item = CartItem.objects.filter(cart=cart, product=product).first()

#         if cart_item:
#             # Item exists, increase quantity by 1
#             cart_item.quantity += quantity
#             cart_item.size_option = product.available_size_options.filter(
#                 size=size_option
#             ).first()
#             cart_item.color_option = color_option
#             cart_item.price = (
#                 price or cart_item.price
#             )  # Use provided price or keep existing
#             cart_item.save()

#             return Response(
#                 {"message": "Item quantity updated successfully"},
#                 status=status.HTTP_200_OK,
#             )
#         else:
#             # Item doesn't exist, create a new one
#             cart_item = CartItem.objects.create(
#                 cart=cart,
#                 product=product,
#                 quantity=quantity,
#                 size_option=product.available_size_options.filter(
#                     size=size_option
#                 ).first(),
#                 color_option=color_option,
#                 price=price,
#             )

#         return Response(
#             {"message": "Item added successfully"}, status=status.HTTP_200_OK
#         )


class AddToCartView(generics.CreateAPIView):
    serializer_class = CartItemSerializer

    def post(self, request, *args, **kwargs):
        try:
            # Ensure user is authenticated
            if not request.user.is_authenticated:
                return Response(
                    {"detail": "Authentication credentials were not provided."},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            # Get or create the cart for the user
            cart, created = Cart.objects.get_or_create(user=request.user)
            product_id = request.data.get("product_id")
            price = request.data.get("price", None)
            quantity = request.data.get("quantity", 1)
            size_option = request.data.get("size_option", None)
            color_option = request.data.get("color_option", None)

            # Validate product_id
            if not product_id:
                return Response(
                    {"product_id": "This field is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            try:
                product = Product.objects.get(product_id=product_id)
            except Product.DoesNotExist:
                return Response(
                    {"detail": "Product not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # Validate size_option
            available_size_options = list(product.available_size_options.all())
            if size_option and size_option not in [
                option.size for option in available_size_options
            ]:
                return Response(
                    {
                        "size_option": "Selected size option is not available for this product."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Validate color_option
            available_color_options = product.available_color_options
            if color_option and color_option not in available_color_options:
                return Response(
                    {
                        "color_option": "Selected color option is not available for this product."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Handle cart item existence
            cart_item = CartItem.objects.filter(cart=cart, product=product).first()
            if cart_item:
                # Update existing cart item
                cart_item.quantity += quantity
                cart_item.size_option = product.available_size_options.filter(
                    size=size_option
                ).first()
                cart_item.color_option = color_option
                cart_item.price = price or cart_item.price
                cart_item.save()

                return Response(
                    {"message": "Item quantity updated successfully"},
                    status=status.HTTP_200_OK,
                )
            else:
                # Create a new cart item
                CartItem.objects.create(
                    cart=cart,
                    product=product,
                    quantity=quantity,
                    size_option=product.available_size_options.filter(
                        size=size_option
                    ).first(),
                    color_option=color_option,
                    price=price,
                )

            return Response(
                {"message": "Item added successfully"}, status=status.HTTP_201_CREATED
            )

        except ValidationError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except IntegrityError:
            return Response(
                {"detail": "A database error occurred. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as e:
            # Log the error for debugging purposes
            print(f"Unexpected error: {e}")
            return Response(
                {"detail": "An unexpected error occurred. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class RemoveFromCartView(generics.DestroyAPIView):
#     serializer_class = CartItemSerializer

#     def get_object(self):
#         cart = Cart.objects.get(user=self.request.user)
#         product_id = self.kwargs.get("product_id")
#         try:
#             return CartItem.objects.get(cart=cart, product_id=product_id)
#         except CartItem.DoesNotExist:
#             return Response(
#                 {"detail": "Item not found in cart."}, status=status.HTTP_404_NOT_FOUND
#             )

#     def delete(self, request, *args, **kwargs):
#         cart_item = self.get_object()

#         if isinstance(cart_item, Response):
#             return cart_item

#         cart_item.delete()
#         return Response(
#             {"message": "Cart item deleted successfully"},
#             status=status.HTTP_204_NO_CONTENT,
#         )


class RemoveFromCartView(generics.DestroyAPIView):
    serializer_class = CartItemSerializer

    def get_object(self):
        try:
            cart = Cart.objects.get(user=self.request.user)
        except Cart.DoesNotExist:
            raise NotFound(detail="Cart not found for the current user.")

        product_id = self.kwargs.get("product_id")

        try:
            return CartItem.objects.get(cart=cart, product_id=product_id)
        except CartItem.DoesNotExist:
            raise NotFound(detail="Item not found in cart.")

    def delete(self, request, *args, **kwargs):
        try:
            cart_item = self.get_object()
            cart_item.delete()
            return Response(
                {"message": "Cart item deleted successfully"},
                status=status.HTTP_204_NO_CONTENT,
            )
        except NotFound as e:
            return Response({"detail": str(e)}, status=status.HTTP_404_NOT_FOUND)
        except APIException as e:
            return Response(
                {"detail": str(e)}, status=e.status_code or status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {"detail": "An unexpected error occurred."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class UpdateCartView(generics.UpdateAPIView):
#     serializer_class = CartItemSerializer

#     def get_object(self):
#         cart = Cart.objects.get(user=self.request.user)
#         product_id = self.request.data.get("product_id")
#         try:
#             return CartItem.objects.get(cart=cart, product_id=product_id)
#         except CartItem.DoesNotExist:
#             raise ValidationError("Item not found in cart.")

#     def patch(self, request, *args, **kwargs):
#         cart_item = self.get_object()
#         quantity = request.data.get("quantity", 1)
#         size_option = request.data.get("size_option", cart_item.size_option)
#         color_option = request.data.get("color_option", cart_item.color_option)

#         # Convert ManyRelatedManager to a list for size options
#         available_size_options = list(cart_item.product.available_size_options.all())

#         # No need for .all() on available_color_options if it's already a list
#         available_color_options = cart_item.product.available_color_options

#         # Validate size_option
#         if size_option not in [option.size for option in available_size_options]:
#             raise ValidationError(
#                 {
#                     "size_option": "Selected size option is not available for this product."
#                 }
#             )

#         # Validate color_option
#         if color_option not in available_color_options:
#             raise ValidationError(
#                 {
#                     "color_option": "Selected color option is not available for this product."
#                 }
#             )

#         if quantity <= 0:
#             cart_item.delete()
#             return Response(
#                 {"detail": "Item removed from cart due to zero quantity."},
#                 status=status.HTTP_204_NO_CONTENT,
#             )

#         # Update the cart item fields
#         cart_item.quantity = quantity
#         cart_item.size_option = cart_item.product.available_size_options.filter(
#             size=size_option
#         ).first()
#         cart_item.color_option = color_option
#         cart_item.save()

#         return Response(CartItemSerializer(cart_item).data, status=status.HTTP_200_OK)


class UpdateCartView(generics.UpdateAPIView):
    serializer_class = CartItemSerializer

    def get_object(self):
        try:
            cart = Cart.objects.get(user=self.request.user)
        except Cart.DoesNotExist:
            raise NotFound({"detail": "Cart does not exist for this user."})

        product_id = self.request.data.get("product_id")
        if not product_id:
            raise ValidationError({"product_id": "Product ID is required."})

        try:
            return CartItem.objects.get(cart=cart, product_id=product_id)
        except CartItem.DoesNotExist:
            raise NotFound({"detail": "Item not found in cart."})

    def patch(self, request, *args, **kwargs):
        try:
            cart_item = self.get_object()
            quantity = request.data.get("quantity", 1)
            size_option = request.data.get("size_option", cart_item.size_option)
            color_option = request.data.get("color_option", cart_item.color_option)

            # Validate size_option
            available_size_options = list(
                cart_item.product.available_size_options.all()
            )
            if size_option not in [option.size for option in available_size_options]:
                raise ValidationError(
                    {
                        "size_option": "Selected size option is not available for this product."
                    }
                )

            # Validate color_option
            available_color_options = cart_item.product.available_color_options
            if color_option not in available_color_options:
                raise ValidationError(
                    {
                        "color_option": "Selected color option is not available for this product."
                    }
                )

            if quantity <= 0:
                cart_item.delete()
                return Response(
                    {"detail": "Item removed from cart due to zero quantity."},
                    status=status.HTTP_204_NO_CONTENT,
                )

            # Update the cart item fields
            cart_item.quantity = quantity
            cart_item.size_option = cart_item.product.available_size_options.filter(
                size=size_option
            ).first()
            cart_item.color_option = color_option
            cart_item.save()

            return Response(
                CartItemSerializer(cart_item).data, status=status.HTTP_200_OK
            )

        except ObjectDoesNotExist as e:
            return Response({"detail": str(e)}, status=status.HTTP_404_NOT_FOUND)
        except ValidationError as e:
            return Response(e.detail, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"detail": "An unexpected error occurred. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# class ClearCartView(generics.DestroyAPIView):
#     serializer_class = None

#     def get_queryset(self):
#         return CartItem.objects.filter(cart__user=self.request.user)

#     def delete(self, request, *args, **kwargs):
#         cart_items = self.get_queryset()
#         cart_items.delete()
#         return Response(
#             {"detail": "All cart items have been deleted."},
#             status=status.HTTP_204_NO_CONTENT,
#         )

#     def get_serializer(self, *args, **kwargs):
#         return None


class ClearCartView(generics.DestroyAPIView):
    serializer_class = None

    def get_queryset(self):
        # Ensure the user is authenticated
        if not self.request.user.is_authenticated:
            raise PermissionDenied("You must be logged in to clear the cart.")
        return CartItem.objects.filter(cart__user=self.request.user)

    def delete(self, request, *args, **kwargs):
        try:
            # Wrap operations in a transaction to ensure atomicity
            with transaction.atomic():
                cart_items = self.get_queryset()

                if not cart_items.exists():
                    raise NotFound("No items found in the cart to delete.")

                cart_items.delete()

            return Response(
                {"detail": "All cart items have been deleted."},
                status=status.HTTP_204_NO_CONTENT,
            )

        except PermissionDenied as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_403_FORBIDDEN,
            )
        except NotFound as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_404_NOT_FOUND,
            )
        except Exception as e:
            # Catch any unexpected errors
            return Response(
                {"detail": "An unexpected error occurred. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def get_serializer(self, *args, **kwargs):
        return None

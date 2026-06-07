# from rest_framework import generics
# from rest_framework.permissions import IsAuthenticated
# from drf_yasg.utils import swagger_auto_schema

# from .serializers import CustomUserSerializer, EmailUpdateSerializer
# from .models import CustomUser


# class EmailUpdateView(generics.UpdateAPIView):
#     serializer_class = EmailUpdateSerializer
#     permission_classes = [IsAuthenticated]

#     def get_object(self):
#         # Ensure the email update is done for the authenticated user
#         return CustomUser.objects.get(user_id=self.request.user.user_id)


# class UserDetailView(generics.RetrieveUpdateAPIView):
#     queryset = CustomUser.objects.all()
#     serializer_class = CustomUserSerializer
#     permission_classes = [IsAuthenticated]

#     @swagger_auto_schema(
#         operation_id="Get or Update User Details",
#         operation_description="Retrieve or update details of a specific user by ID.",
#     )
#     def get(self, request, *args, **kwargs):
#         """
#         Retrieve user details by ID.
#         """
#         return super().get(request, *args, **kwargs)

#     @swagger_auto_schema(
#         operation_id="Update User Details",
#         operation_description="Update the details of a specific user by ID.",
#     )
#     def put(self, request, *args, **kwargs):
#         """
#         Update user details by ID.
#         """
#         return super().put(request, *args, **kwargs)


# class UserListView(generics.ListAPIView):
#     queryset = CustomUser.objects.all()
#     serializer_class = CustomUserSerializer
#     # permission_classes = [IsAuthenticated]

#     @swagger_auto_schema(
#         operation_id="List All Users",
#         operation_description="Retrieve a list of all users.",
#     )
#     def get(self, request, *args, **kwargs):
#         """
#         Retrieve a list of all users.
#         """
#         return super().get(request, *args, **kwargs)


from rest_framework import generics, status
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.core.exceptions import ObjectDoesNotExist
from drf_yasg.utils import swagger_auto_schema

from .serializers import CustomUserSerializer, EmailUpdateSerializer
from .models import CustomUser


class EmailUpdateView(generics.UpdateAPIView):
    serializer_class = EmailUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return CustomUser.objects.get(user_id=self.request.user.user_id)
        except ObjectDoesNotExist:
            return Response(
                {"error": "User not found."}, status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def handle_exception(self, exc):
        if isinstance(exc, ObjectDoesNotExist):
            return Response(
                {"error": "The requested object does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )
        elif isinstance(exc, ValidationError):
            return Response({"error": exc.detail}, status=status.HTTP_400_BAD_REQUEST)
        elif isinstance(exc, PermissionDenied):
            return Response(
                {"error": "You do not have permission to perform this action."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().handle_exception(exc)


class UserDetailView(generics.RetrieveUpdateAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_id="Get or Update User Details",
        operation_description="Retrieve or update details of a specific user by ID.",
    )
    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except ObjectDoesNotExist:
            return Response(
                {"error": "User not found."}, status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @swagger_auto_schema(
        operation_id="Update User Details",
        operation_description="Update the details of a specific user by ID.",
    )
    def put(self, request, *args, **kwargs):
        try:
            return super().put(request, *args, **kwargs)
        except ValidationError as e:
            return Response({"error": e.detail}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserListView(generics.ListAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_id="List All Users",
        operation_description="Retrieve a list of all users.",
    )
    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from smtplib import SMTPException

from .serializers import EmailSerializer
from products.models import Product
from products.serializers import ProductSerializer


@api_view(["GET"])
def api_home(request, *args, **kwargs):
    """
    DFR API View
    """
    data = {}
    instance = Product.objects.all().order_by("?").first()
    if instance:
        # data = model_to_dict(instance)
        data = ProductSerializer(instance).data
        return Response(data)


@api_view(["POST"])
def api_home(request, *args, **kwargs):
    """
    DFR API View
    """
    data = {}
    serializer = ProductSerializer(data=request.data)
    if serializer.is_valid():
        print(serializer.data)
        # data = model_to_dict(instance)
        data = serializer.data
        return Response(data)


class SendEmailView(APIView):
    serializer_class = EmailSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            # Extract data
            subject = request.data.get("subject")
            message = request.data.get("message")
            recipient_email = request.data.get("recipient_email")

            # Validate required fields
            if not all([subject, message, recipient_email]):
                return Response(
                    {
                        "error": "All fields (subject, message, recipient_email) are required."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Send the email
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient_email],
                fail_silently=False,
            )

            return Response(
                {"message": "Email sent successfully!"}, status=status.HTTP_200_OK
            )

        except ValidationError as e:
            return Response(
                {"error": "Invalid email address.", "details": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except SMTPException as e:
            return Response(
                {
                    "error": "Failed to send email due to an SMTP issue.",
                    "details": str(e),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as e:
            return Response(
                {"error": "An unexpected error occurred.", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

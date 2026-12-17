from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Consistent error shape: {"error": ..., "details": ...}"""
    response = exception_handler(exc, context)

    if response is None:
        if isinstance(exc, IntegrityError):
            return Response(
                {"error": "Database integrity error.", "details": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return None  # let Django return a 500

    detail = response.data
    message = detail.get("detail") if isinstance(detail, dict) and "detail" in detail else "Request failed."
    if response.status_code == 400:
        message = "Validation failed."
    response.data = {"error": str(message), "details": detail}
    return response

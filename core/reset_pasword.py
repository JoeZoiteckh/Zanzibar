from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.hashers import check_password

from core.utils import required_field, response


class ResetPasswordView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        user = request.user
        data = request.data
        current_password = required_field(data, 'current_password', 'Current password')
        new_password = required_field(data, 'new_password', 'New password')
        confirm_password = required_field(data, 'confirm_password', 'Confirm password')

        if not check_password(current_password, user.password):
            raise ValidationError(
                {"current_password": "Current password is incorrect."}
            )

        if new_password != confirm_password:
            raise ValidationError(
                {"confirm_password": "New password and confirm password do not match."}
            )

        user.set_password(new_password)
        user.save()
        return response(
            success=True,
            message="Password reset successfully.",
            status_code=status.HTTP_200_OK
        )

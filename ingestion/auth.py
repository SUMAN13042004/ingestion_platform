from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from tenants.models import Client


class APIKeyAuthentication(BaseAuthentication):
    """
    Simple API Key Authentication using Client.api_key
    """

    def authenticate(self, request):
        api_key = request.headers.get("Authorization")

        if not api_key:
            raise AuthenticationFailed("Missing API key")

        try:
            tenant = Client.objects.get(api_key=api_key)
        except Client.DoesNotExist:
            raise AuthenticationFailed("Invalid API key")

        # Attach tenant to request (optional but useful)
        request.tenant = tenant

        return (None, None)  # DRF expects a tuple
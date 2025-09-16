from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

# Override default DRF obtain_auth_token to return JSON in { "token": "..." }
class CustomObtainAuthToken(ObtainAuthToken):
    permission_classes = [AllowAny]   # Anyone can call this API to get token

    def post(self, request, *args, **kwargs):
        # Validate user credentials
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        # Create or fetch token
        token, created = Token.objects.get_or_create(user=user)

        # Return JSON response
        return Response({"token": token.key})

# Expose it as a view function for urls.py
obtain_auth_token_view = CustomObtainAuthToken.as_view()

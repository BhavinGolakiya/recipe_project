from django.contrib.auth.models import AnonymousUser
from django.utils.deprecation import MiddlewareMixin
from rest_framework.authtoken.models import Token

class TokenAuthMiddleware(MiddlewareMixin):
    """
    Custom middleware that reads 'Authorization: Token <token>'
    from HTTP headers and sets request.user for GraphQL.
    """

    def process_request(self, request):
        # Default to anonymous user
        request.user = getattr(request, "user", None) or AnonymousUser()
        auth = request.META.get("HTTP_AUTHORIZATION", "")
        if auth:
            parts = auth.split()
            # Header should be like: "Authorization: Token <key>"
            if len(parts) == 2 and parts[0].lower() == "token":
                token_key = parts[1]
                try:
                    token = Token.objects.select_related("user").get(key=token_key)
                    request.user = token.user
                except Token.DoesNotExist:
                    # Invalid token -> user stays Anonymous
                    request.user = AnonymousUser()

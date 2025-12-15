"""
JWT Authentication middleware for WebSockets.
"""
from urllib.parse import parse_qs
from channels.middleware import BaseMiddleware
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from jwt import decode as jwt_decode
from django.conf import settings

User = get_user_model()


@database_sync_to_async
def get_user_from_token(token):
    """Get user from JWT token."""
    try:
        # Validate token
        UntypedToken(token)
        # Decode token
        decoded_data = jwt_decode(
            token, settings.SECRET_KEY, algorithms=["HS256"]
        )
        # Get user
        user_id = decoded_data.get("user_id")
        if user_id:
            return User.objects.get(id=user_id)
    except (TokenError, InvalidToken, User.DoesNotExist):
        pass
    return AnonymousUser()


class JWTAuthMiddleware(BaseMiddleware):
    """
    Custom middleware to authenticate WebSocket connections using JWT.
    """

    async def __call__(self, scope, receive, send):
        # Get token from query string or headers
        query_string = scope.get("query_string", b"").decode()
        query_params = parse_qs(query_string)
        token = query_params.get("token", [None])[0]

        # If no token in query, try to get from headers (for some clients)
        if not token and "headers" in scope:
            headers = dict(scope["headers"])
            auth_header = headers.get(b"authorization", b"").decode()
            if auth_header.startswith("Bearer "):
                token = auth_header[7:]

        # Authenticate user
        if token:
            scope["user"] = await get_user_from_token(token)
        else:
            scope["user"] = AnonymousUser()

        return await super().__call__(scope, receive, send)


def JWTAuthMiddlewareStack(inner):
    """Stack JWT auth middleware with other middleware."""
    return JWTAuthMiddleware(inner)


import os
import logging

from django.core.asgi import get_asgi_application

# Fetch Django ASGI application early to ensure AppRegistry is populated
# before importing consumers and AuthMiddlewareStack that may import ORM
# models.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "paperless.settings")
django_asgi_app = get_asgi_application()

from channels.auth import AuthMiddlewareStack  # noqa: E402
from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402
from channels.security.websocket import OriginValidator  # noqa: E402

from paperless.urls import websocket_urlpatterns  # noqa: E402

# Allowed origins for WebSocket connections (add any dev domains you use)
# Include both 127.0.0.1 and localhost if your frontend may use either.
allowed_origins = [
    "http://127.0.0.1:4200",
    "http://localhost:4200",
]

application = ProtocolTypeRouter(
    {
        # HTTP handled by Django ASGI app
        "http": django_asgi_app,
        # WebSocket wrapped with origin validator + auth
        "websocket": OriginValidator(
            AuthMiddlewareStack(URLRouter(websocket_urlpatterns)),
            allowed_origins,
        ),
    },
)

from paperless.version import __full_version_str__  # noqa: E402

logger = logging.getLogger("paperless.asgi")
logger.info(f"[init] Paperless-ngx version: v{__full_version_str__}")

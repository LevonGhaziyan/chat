"""
ASGI config for chat project.

It exposes the ASGI callable as a module-level variable named ``application``.
"""

import os
import django
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chat.settings')

# Ensure Django apps are fully loaded before importing routing modules
django.setup()

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from channels.security.websocket import AllowedHostsOriginValidator  # 💡 Added for production WSS
from chat import routing

application = ProtocolTypeRouter({
    # Standard HTTP routing
    'http': get_asgi_application(),

    # Secure real-time WebSocket routing
    "websocket": AllowedHostsOriginValidator(
        AuthMiddlewareStack(
            URLRouter(
                routing.websocket_urlpatterns
            )
        )
    )
})
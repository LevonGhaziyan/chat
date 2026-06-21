from .consumers import OneToOneChatConsumer
from django.urls import re_path

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<username>\w+)/$', OneToOneChatConsumer.as_asgi()),
]
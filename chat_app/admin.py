from django.contrib import admin

from .models import ChatUser, ChatMessage
# Register your models here.
admin.site.register(ChatUser)
admin.site.register(ChatMessage)
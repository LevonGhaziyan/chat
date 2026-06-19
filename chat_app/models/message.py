from django.db import models
from .user import ChatUser

class ChatMessage(models.Model):
    sender = models.ForeignKey(ChatUser, on_delete=models.CASCADE, related_name='sender')
    receiver = models.ForeignKey(ChatUser, on_delete=models.CASCADE, related_name='receiver')
    content = models.TextField()
    datetime = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender} to {self.receiver}: {self.content}"
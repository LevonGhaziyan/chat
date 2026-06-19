import json
from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer
from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist

from chat_app.models import ChatUser, ChatMessage


class OneToOneChatConsumer(WebsocketConsumer):
    def get_group_name(self):
        min_v = min(int(self.user.id), int(self.target_user_id))
        max_v = max(int(self.user.id), int(self.target_user_id))
        return f"chat_{min_v}_{max_v}"

    def identify(self) -> bool:
        try:
            self.chat_user = ChatUser.objects.get(user=self.user)

            self.target_user = User.objects.get(id=self.target_user_id)
            self.target_chat_user = ChatUser.objects.get(user=self.target_user)
        except Exception:
            return False
        else:
            return True

    def write_to_db(self) -> bool:
        if not self.identify():
            return False

        try:
            message = ChatMessage.objects.create(sender=self.chat_user, receiver=self.target_chat_user,
                                                 content=self.message)
            message.save()
        except Exception:
            return False
        else:
            return True

    def connect(self):
        self.target_user_id = self.scope["url_route"]["kwargs"]["user_id"]
        self.user = self.scope["user"]
        self.group_name = self.get_group_name()

        if not self.user.is_authenticated:
            self.close(code=4001)
            return

        async_to_sync(self.channel_layer.group_add)(
            self.group_name,
            self.channel_name
        )

        self.accept()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(self.group_name, self.channel_name)

    def receive(self, text_data):
        text_data = json.loads(text_data)
        self.message = text_data.get("message", "")

        if not self.message:
            self.send(text_data=json.dumps({"type": "error", "message": "Empty string fields rejected."}))
            return

        if not self.write_to_db():
            self.send(text_data=json.dumps({"type": "error", "message": "Database write operation failed."}))
            return

        async_to_sync(self.channel_layer.group_send)(
            self.group_name,
            {
                "type": "chat_message",
                "message": self.message,
                "sender_id": self.user.id
            }
        )

    def chat_message(self, event):
        message = event["message"]
        sender_id = event["sender_id"]
        self.send(text_data=json.dumps({
            "message": message,
            "sender_id": sender_id
        }))

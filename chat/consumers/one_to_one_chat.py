import json
from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer
from django.contrib.auth.models import User
from chat_app.models import ChatUser, ChatMessage


class OneToOneChatConsumer(WebsocketConsumer):
    def get_group_name(self):
        # Unify room names alphabetically by username instead of IDs.
        # This keeps room names deterministic, unique, and string-safe.
        sorted_usernames = sorted([self.user.username, self.target_username])
        return f"chat_{sorted_usernames[0]}_{sorted_usernames[1]}"

    def identify(self) -> bool:
        try:
            self.chat_user = ChatUser.objects.get(user=self.user)

            # Look up the target profile by username string instead of integer ID
            self.target_user = User.objects.get(username=self.target_username)
            self.target_chat_user = ChatUser.objects.get(user=self.target_user)
        except Exception:
            return False
        else:
            return True

    def write_to_db(self) -> bool:
        if not self.identify():
            return False

        try:
            # ChatMessage model instances are saved directly on .create() calls
            ChatMessage.objects.create(
                sender=self.chat_user,
                receiver=self.target_chat_user,
                content=self.message
            )
        except Exception:
            return False
        else:
            return True

    def connect(self):
        # Capture the username parameter passed down from your url routes mapping
        self.target_username = self.scope["url_route"]["kwargs"]["username"]
        self.user = self.scope["user"]

        if not self.user.is_authenticated:
            self.close(code=4001)
            return

        # Initialize the group name string using the safe sorted username algorithm
        self.group_name = self.get_group_name()

        async_to_sync(self.channel_layer.group_add)(
            self.group_name,
            self.channel_name
        )

        self.accept()

    def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            async_to_sync(self.channel_layer.group_discard)(self.group_name, self.channel_name)

    def receive(self, text_data):
        try:
            text_data = json.loads(text_data)
        except json.JSONDecodeError:
            return

        self.message = text_data.get("message", "").strip()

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
                "sender": self.user.username  # Passing the text username back to the frontend
            }
        )

    def chat_message(self, event):
        message = event["message"]
        sender = event["sender"]

        # Matches your chat_room.html JS properties ('data.sender' and 'data.message')
        self.send(text_data=json.dumps({
            "message": message,
            "sender": sender
        }))
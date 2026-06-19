from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.http import HttpRequest, HttpResponse, Http404
from django.shortcuts import render, redirect
from django.views import View

from models import ChatUser, ChatMessage


class SendMessageView(LoginRequiredMixin, View):
    login_url = "/login/"
    def __init__(self):
        super().__init__()
        self.context = {}

    def validate_values(self) -> bool:
        return all([self.receiver_username, self.sender_username, self.content])

    def get_values(self) -> bool:
        self.receiver_username = self.request.POST.get("receiver", "")
        self.content = self.request.POST.get("content", "")

        return self.validate_values()

    def identify(self) -> bool:
        try:
            self.user = self.request.user
            self.chat_user = ChatUser.objects.get(user=self.user)

            self.receiver = User.objects.get(username=self.receiver_username)
            self.receiver_chat_user = ChatUser.objects.get(user=self.receiver)
        except Exception:
            return False
        else:
            return True

    def write_to_db(self) -> bool:
        try:
            message = ChatMessage.objects.create(sender=self.chat_user, receiver=self.receiver_chat_user, content=self.content)
            message.save()
        except Exception:
            return False
        else:
            return True


    def post(self, request: HttpRequest) -> HttpResponse:
        self.request = request

        if not self.validate_values() or not self.get_values():
            raise Http404("Invalid message data.")

        if not self.write_to_db():
            raise Http404("Fail to write to database.")

        return redirect("chat", username=self.receiver_username)
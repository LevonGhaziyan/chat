from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import HttpRequest, HttpResponse, Http404
from django.shortcuts import render, redirect
from django.views import View

from ..models import ChatUser, ChatMessage


class ChatView(LoginRequiredMixin, View):
    login_url = "/login/"

    def __init__(self):
        super().__init__()
        self.contex = {}

    def identify(self) -> bool:
        # try:
        self.user = self.request.user
        self.chat_user = ChatUser.objects.get(user=self.user)

        self.target_user = User.objects.get(username=self.target_username)
        self.target_chat_user = ChatUser.objects.get(user=self.target_user)
        # except Exception:
        #     return False
        # else:
        #     return True
        return True

    def get_values_from_db(self) -> bool:
        try:
            self.contex["messages"] = ChatMessage.objects.filter(
                (Q(sender=self.target_chat_user) & Q(receiver=self.chat_user)) |
                (Q(sender=self.chat_user) & Q(receiver=self.target_chat_user))
            ).order_by('datetime')

            self.contex["target_chat_user"] = self.target_chat_user
        except Exception:
            return False
        else:
            return True

    def validate_values(self) -> bool:
        return all([self.target_username, self.content])

    def get_values_from_post(self) -> bool:
        self.target_username = self.request.POST.get("target", "")
        self.content = self.request.POST.get("content", "")
        print(self.target_username, self.content, "sdfasdfasdf")

        return self.validate_values()

    def write_to_db(self) -> bool:
        try:
            message = ChatMessage.objects.create(sender=self.chat_user, receiver=self.target_chat_user, content=self.content)
            message.save()
        except Exception:
            return False
        else:
            return True


    def get(self, request: HttpRequest, username: str) -> HttpResponse:
        self.request = request
        self.target_username = username

        if not self.identify() or not self.get_values_from_db():
            raise Http404("User account profile metadata does not exist.")

        return render(request, "chat.html", self.contex)


    def post(self, request: HttpRequest, username:str) -> HttpResponse:
        self.request = request
        self.target_username = username

        if not self.identify():
            raise Http404("User account profile metadata does not exist.")

        if not self.get_values_from_post():
            raise Http404("Invalid message data.")

        if not self.write_to_db():
            raise Http404("Fail to write to database.")

        return redirect("chat", username=self.target_username)

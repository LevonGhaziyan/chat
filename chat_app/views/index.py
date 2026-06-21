from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, Http404
from django.shortcuts import render
from django.views import View

from chat_app.models import ChatUser, ChatMessage


class IndexView(LoginRequiredMixin, View):
    login_url = "/login/"

    @property
    def context(self):
        return {
            "active_chat_users": self.active_chat_users,
            "available_chat_users": self.available_chat_users,
        }

    def identify(self) -> bool:
        try:
            self.user = self.request.user
            self.chat_user = self.user.chatuser
        except Exception:
            return False
        else:
            return True

    def get_data_from_db(self) -> bool:
        try:
            self.active_chat_users = ChatUser.objects.filter(
                Q(receiver__sender=self.chat_user) |
                Q(sender__receiver=self.chat_user)
            ).distinct().exclude(id=self.chat_user.id)

            self.available_chat_users = ChatUser.objects.exclude(
                id__in=self.active_chat_users.values_list('id', flat=True)
            ).exclude(id=self.chat_user.id)
        except Exception:
            return False
        else:
            return True

    def get(self, request):
        self.request = request

        if not self.identify():
            raise Http404("User not found")

        if not self.get_data_from_db():
            raise Http404("Data not found")

        return render(request, 'index.html', self.context)

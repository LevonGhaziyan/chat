from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.models import User
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.views import View

from ..models import ChatUser


class RegisterView(UserPassesTestMixin, View):
    login_url = '/profile/'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.context = {}
        self.chat_user = None
        self.user = None

    def test_func(self):
        return not self.request.user.is_authenticated

    def handle_no_permission(self):
        return redirect(self.login_url)

    def username_check(self) -> bool:
        return True

    def pass_check(self) -> bool:
        return True

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, 'register.html')

    def post(self, request: HttpRequest) -> HttpResponse:
        self.username = request.POST.get("username", None)
        self.email = request.POST.get("email", None)
        self.password = request.POST.get("password", None)
        self.password_check = request.POST.get("password_check", None)

        if not self.username_check():
            self.context["error"] = "Username must contain only letters, numbers, and underscore"
            self.context["status"] = 403
            return render(request, "register.html", context=self.context, status=self.context["status"])

        if not self.pass_check():
            self.context["error"] = "Password must contain only letters, numbers, and underscore"
            self.context["status"] = 403
            return render(request, "register.html", context=self.context, status=self.context["status"])

        if self.password == self.password_check:
            try:
                self.user = User.objects.create_user(self.username, self.email, self.password)
                self.chat_user = ChatUser.objects.create(user=self.user)
                self.chat_user.save()
            except Exception as e:
                self.context["status"] = 403
                return render(request, "register.html", context=self.context, status=self.context["status"])

            else:
                return redirect("login")
        else:
            self.context["status"] = 401
            return render(request, "register.html", context=self.context, status=self.context["status"])

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.http import HttpResponse, HttpRequest
from django.shortcuts import render, redirect
from django.views import View
from ..models import ChatUser


class Profile:
    context = {}

    def indentify(self) -> bool:
        username = self.request.user.username
        try:
            self.user = self.request.user
            self.chat_user = ChatUser.objects.get(user=self.user)
        # continue
        except Exception:
            return False
        return True


class ProfileRedirectView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        if request.user.is_authenticated:
            return redirect(f"/profile/{request.user}/")
        return redirect("/login/")


class ProfileView(LoginRequiredMixin, View, Profile):
    login_url = "/login/"

    def __init__(self):
        super().__init__()
        self.context = {}

    def get_search_user(self)->bool:
        try:
            self.search_user = self.request.user
            self.search_chat_user = ChatUser.objects.get(user=self.search_user)
        # continue
        except Exception:
            return False
        return True

    def logged_in_user_check(self) -> bool:
        return self.username == self.user.username

    @property
    def user_data(self) -> dict:
        res = {
            "username": self.search_user.username,
            "first_name": self.search_user.first_name,
            "last_name": self.search_user.last_name,
            "profile_image": self.search_chat_user.profile_image.url if self.search_chat_user.profile_image else None,
        }

        if self.logged_in_user_check():
            res["email"] = self.search_user.email

        return res

    def get(self, request: HttpRequest, username: str) -> HttpResponse:
        self.request = request
        self.username = username

        if not self.indentify():
            self.context["error"] = "User identification failed"
            self.context["status"] = 404
            return render(self.request, "profile.html", context=self.context)

        if not self.get_search_user():
            self.context["error"] = "User does not exist"
            self.context["status"] = 404
            return render(self.request, "profile.html", context=self.context)

        self.context["user_data"] = self.user_data
        return render(self.request, "profile.html", context=self.context)


class ProfileImageUploadView(LoginRequiredMixin, View, Profile):
    login_url = "/login/"

    def post(self, request: HttpRequest, username: str) -> HttpResponse:
        self.request = request
        if 'profile_picture' in request.FILES:
            profile_picture = request.FILES['profile_picture']

            if not self.indentify():
                self.context["error"] = "User identification failed"
                self.context["status"] = 404
                return render(self.request, "profile.html", context=self.context)

            self.chat_user.profile_image = profile_picture
            self.chat_user.save()
        return redirect('/profile/')


class ProfileUpdateView(LoginRequiredMixin, View, Profile):
    login_url = "/login/"

    def get(self, request: HttpRequest, username: str) -> HttpResponse:
        self.request = request

        if not self.indentify():
            self.context["error"] = "User identification failed"
            self.context["status"] = 404
            return render(self.request, "profile_update.html", context=self.context)

        return render(self.request, "profile_update.html", context=self.context)

    def post(self, request: HttpRequest, username: str) -> HttpResponse:
        self.request = request

        if not self.indentify():
            self.context["error"] = "User identification failed"
            self.context["status"] = 404
            return render(self.request, "profile_update.html", context=self.context)

        first_name = request.POST.get('first_name', "")
        last_name = request.POST.get('last_name', "")

        if first_name:
            self.user.first_name = first_name
        if last_name:
            self.user.last_name = last_name

        self.user.save()
        return redirect('/profile/')

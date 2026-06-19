from django.contrib.auth import logout
from django.http import HttpResponse, HttpRequest
from django.shortcuts import render, redirect
from django.views import View


class LogoutView(View):
    def post(self, request: HttpRequest) -> HttpResponse:
        logout(request)
        return redirect("login")

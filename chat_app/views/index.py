from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import render
from django.views import View

class IndexView(LoginRequiredMixin, View):
    login_url = "/login/"

    def get(self, request):
        return render(request, 'index.html', {})
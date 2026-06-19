from django.contrib.auth import authenticate, login
from django.http import HttpResponse, HttpRequest
from django.shortcuts import render, redirect
from django.views import View


class LoginView(View):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.context = {}

    def get(self, request: HttpRequest) -> HttpResponse:
        self.context['next'] = request.GET.get('next', None)
        return render(request, 'login.html', self.context)

    def post(self, request: HttpRequest) -> HttpResponse:
        self.context["status"] = 0
        self.user = authenticate(request, username=request.POST.get('username'), password=request.POST.get('password'))

        if self.user:
            login(request, self.user)
            self.context["status"] = 200
            redirect_to = request.POST.get('next', "")

            if redirect_to:
                return redirect(redirect_to)
            return redirect('/')
        else:
            self.context["status"] = 401
            self.context['next'] = request.POST.get('next', None)

            return render(request, 'login.html', context=self.context, status=self.context["status"])

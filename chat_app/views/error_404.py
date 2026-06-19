from django.shortcuts import render
from django.http import HttpRequest, HttpResponse

def error_404(request: HttpRequest, exception=None) -> HttpResponse:
    return render(request, "error_404.html", status=404)
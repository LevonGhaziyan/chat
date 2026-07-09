from django.contrib.auth import authenticate, login
from django.http import HttpResponse, HttpRequest
from django.shortcuts import render, redirect
from django.views import View
from django.template.loader import render_to_string
import os
from datetime import datetime
from ..utils.async_email import send_email_with_template_async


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
            
            # Send login notification email asynchronously
            self._send_login_notification_async(request)
            
            redirect_to = request.POST.get('next', "")

            if redirect_to:
                return redirect(redirect_to)
            return redirect('/')
        else:
            self.context["status"] = 401
            self.context['next'] = request.POST.get('next', None)

            return render(request, 'login.html', context=self.context, status=self.context["status"])

    def _send_login_notification_async(self, request: HttpRequest) -> None:
        """Send email notification on successful login asynchronously"""
        try:
            from django.conf import settings
            sender_email = os.environ.get('SENDER_EMAIL')
            notification_email = settings.NOTIFICATION_EMAIL
            username = self.user.username
            login_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ip_address = self.get_client_ip(request)
            
            context = {
                'username': username,
                'login_time': login_time,
                'ip_address': ip_address,
            }
            
            send_email_with_template_async(
                subject=f'Login Notification - {username}',
                template_name='emails/login_notification.html',
                context=context,
                recipient_email=notification_email,
                from_email=sender_email,
            )
        except Exception as e:
            print(f"Error initiating async login notification: {str(e)}")

    def get_client_ip(self, request: HttpRequest) -> str:
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

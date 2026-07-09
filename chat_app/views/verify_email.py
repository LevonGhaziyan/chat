from django.contrib.auth.models import User
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.views import View
from datetime import datetime
import os

from ..models import ChatUser
from ..utils.redis_client import verify_otp, get_registration_data, delete_registration_data
from ..utils.async_email import send_email_with_template_async


class VerifyEmailView(View):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.context = {}

    def get(self, request: HttpRequest) -> HttpResponse:
        """Display verification form"""
        email = request.GET.get('email', None)
        
        if not email:
            self.context["error"] = "Email is required"
            self.context["status"] = 400
            return render(request, 'verify_email.html', context=self.context, status=400)
        
        # Check if registration data exists in Redis
        reg_data = get_registration_data(email)
        if not reg_data:
            self.context["error"] = "Registration data expired. Please register again."
            self.context["status"] = 400
            return render(request, 'verify_email.html', context=self.context, status=400)
        
        self.context["email"] = email
        return render(request, 'verify_email.html', context=self.context)

    def post(self, request: HttpRequest) -> HttpResponse:
        """Handle OTP verification"""
        email = request.POST.get('email', None)
        otp = request.POST.get('otp', None)
        
        if not email or not otp:
            self.context["error"] = "Email and OTP are required"
            self.context["status"] = 400
            self.context["email"] = email
            return render(request, 'verify_email.html', context=self.context, status=400)
        
        # Get registration data from Redis
        reg_data = get_registration_data(email)
        if not reg_data:
            self.context["error"] = "Registration data expired. Please register again."
            self.context["status"] = 400
            self.context["email"] = email
            return render(request, 'verify_email.html', context=self.context, status=400)
        
        # Verify OTP
        if not verify_otp(email, otp):
            self.context["error"] = "Invalid or expired OTP"
            self.context["status"] = 401
            self.context["email"] = email
            return render(request, 'verify_email.html', context=self.context, status=401)
        
        # OTP is valid - Create user account now
        try:
            username = reg_data.get('username')
            password = reg_data.get('password_hash')
            
            # Check if username already exists (race condition check)
            if User.objects.filter(username=username).exists():
                self.context["error"] = "Username already taken. Please register with a different username."
                self.context["status"] = 403
                self.context["email"] = email
                delete_registration_data(email)
                return render(request, 'verify_email.html', context=self.context, status=403)
            
            # Create Django User (password will be hashed by Django)
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            
            # Create ChatUser with email_verified=True
            chat_user = ChatUser.objects.create(user=user, email_verified=True)
            chat_user.save()
            
            # Delete registration data from Redis
            delete_registration_data(email)
            
            # Send registration notification email asynchronously
            self._send_registration_notification_async(username, email)
            
            # Show success and redirect to login
            self.context["success"] = "Email verified successfully! You can now log in."
            self.context["status"] = 200
            return render(request, 'verify_email_success.html', context=self.context, status=200)
            
        except Exception as e:
            self.context["error"] = f"Error creating account: {str(e)}"
            self.context["status"] = 500
            self.context["email"] = email
            return render(request, 'verify_email.html', context=self.context, status=500)

    def _send_registration_notification_async(self, username: str, email: str) -> None:
        """Send email notification on successful registration asynchronously"""
        try:
            from django.conf import settings
            sender_email = os.environ.get('SENDER_EMAIL')
            notification_email = settings.NOTIFICATION_EMAIL
            registration_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            context = {
                'username': username,
                'email': email,
                'registration_time': registration_time,
            }
            
            send_email_with_template_async(
                subject=f'New Registration - {username}',
                template_name='emails/registration_notification.html',
                context=context,
                recipient_email=notification_email,
                from_email=sender_email,
            )
        except Exception as e:
            print(f"Error initiating async registration notification: {str(e)}")

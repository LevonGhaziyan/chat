from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.models import User
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.views import View

from ..models import ChatUser
from ..utils.redis_client import store_registration_data, get_registration_data
from ..utils.email_verification import send_verification_email, generate_otp


class RegisterView(UserPassesTestMixin, View):
    login_url = '/profile/'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.context = {}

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
        username = request.POST.get("username", None)
        email = request.POST.get("email", None)
        password = request.POST.get("password", None)
        password_check = request.POST.get("password_check", None)

        if not self.username_check():
            self.context["error"] = "Username must contain only letters, numbers, and underscore"
            self.context["status"] = 403
            return render(request, "register.html", context=self.context, status=self.context["status"])

        if not self.pass_check():
            self.context["error"] = "Password must contain only letters, numbers, and underscore"
            self.context["status"] = 403
            return render(request, "register.html", context=self.context, status=self.context["status"])

        if password != password_check:
            self.context["error"] = "Passwords do not match"
            self.context["status"] = 401
            return render(request, "register.html", context=self.context, status=self.context["status"])

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            self.context["error"] = "Username already taken"
            self.context["status"] = 403
            return render(request, "register.html", context=self.context, status=self.context["status"])

        try:
            # Generate OTP
            otp = generate_otp()
            
            # Store registration data in Redis (NOT creating user yet)
            store_registration_data(
                email=email,
                username=username,
                password_hash=password,  # Will be hashed by Django on user creation
                otp=otp,
                ttl=86400  # 24 hours
            )
            
            # Send verification email asynchronously
            send_verification_email(email, username, otp)

            
            # Redirect to verification page
            return redirect(f"/verify-email/?email={email}")
            
        except Exception as e:
            self.context["error"] = f"Registration failed: {str(e)}"
            self.context["status"] = 500
            return render(request, "register.html", context=self.context, status=self.context["status"])


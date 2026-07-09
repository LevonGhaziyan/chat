import secrets
import string
from django.template.loader import render_to_string
from django.conf import settings
from .async_email import send_email_with_template_async


def generate_otp(length=6):
    """Generate random 6-digit OTP"""
    return ''.join(secrets.choice(string.digits) for _ in range(length))


def send_verification_email(email, username, otp):
    """Send verification OTP email asynchronously"""
    context = {
        'username': username,
        'otp': otp,
    }
    
    try:
        send_email_with_template_async(
            subject='Verify your email address - Chat App',
            template_name='emails/verification_otp.html',
            context=context,
            recipient_email=email,
            from_email=settings.EMAIL_HOST_USER,
        )
    except Exception as e:
        print(f"Error sending verification email: {str(e)}")
    
    return True


import threading
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def send_email_async(subject, html_message, recipient_email, from_email=None):
    """
    Send email asynchronously using a background thread.
    
    Args:
        subject: Email subject
        html_message: HTML content of the email
        recipient_email: Recipient email address
        from_email: Sender email address (optional, uses SENDER_EMAIL from env if not provided)
    """
    def send_email():
        try:
            plain_message = strip_tags(html_message)
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=from_email,
                recipient_list=[recipient_email],
                html_message=html_message,
                fail_silently=True,
            )
        except Exception as e:
            print(f"Error sending email asynchronously: {str(e)}")
    
    thread = threading.Thread(target=send_email, daemon=True)
    thread.start()


def send_email_with_template_async(subject, template_name, context, recipient_email, from_email=None):
    """
    Send email asynchronously using a template.
    
    Args:
        subject: Email subject
        template_name: Path to email template
        context: Template context dictionary
        recipient_email: Recipient email address
        from_email: Sender email address (optional)
    """
    def send_email():
        try:
            html_message = render_to_string(template_name, context)
            plain_message = strip_tags(html_message)
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=from_email,
                recipient_list=[recipient_email],
                html_message=html_message,
                fail_silently=True,
            )
        except Exception as e:
            print(f"Error sending email asynchronously: {str(e)}")
    
    thread = threading.Thread(target=send_email, daemon=True)
    thread.start()

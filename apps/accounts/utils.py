from django.core.mail import send_mail
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
import random


def generate_otp():
    return random.randint(1000, 9999)


def send_email(recipient_list, recipient_name):
    otp_code = generate_otp()
    subject = "Email Verification OTP"

    message = f"""Dear {recipient_name},

Your One-Time Password (OTP) for email verification is: {otp_code}

Please enter this code to complete the verification process. For security reasons, do not share this code with anyone.

If you did not request this verification, you may safely ignore this email.

Best regards,  
Chase The Cash Sa Team
"""

    from_email = settings.EMAIL_HOST_USER

    send_mail(
        subject,
        message.strip(),
        from_email,
        recipient_list,
        fail_silently=False,
    )

    return otp_code


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    access_token = str(refresh.access_token)
    refresh_token = str(refresh)

    return {
        'access_token': access_token,
        'refresh_token': refresh_token
    }

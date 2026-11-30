from django.conf import settings
from django.core.mail import send_mail


def send_account_activation_email(email, email_token):
    if not email:
        return 0

    subject = 'Your account needs to be verified'
    activation_url = f"{settings.SITE_URL.rstrip('/')}/accounts/activate/{email_token}/"
    message = (
        f'Hi, click on the link to activate your account: {activation_url}'
    )
    return send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER or None,
        [email],
    )

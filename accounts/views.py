from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db.models import Q
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect, render

from .models import Profile


def login_page(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        user_obj = User.objects.filter(Q(username__iexact=email) | Q(email__iexact=email)).first()

        if user_obj is None:
            messages.warning(request, 'Invalid email or password.')
            return HttpResponseRedirect(request.path_info)

        try:
            profile = user_obj.profile
        except Profile.DoesNotExist:
            profile = None

        if profile is None or not profile.is_email_verified:
            messages.warning(request, 'Your account is not verified. Check your email for the activation link.')
            return HttpResponseRedirect(request.path_info)

        user_obj = authenticate(username=user_obj.username, password=password)
        if user_obj is not None:
            login(request, user_obj)
            return redirect('/')

        messages.warning(request, 'Invalid email or password.')
        return HttpResponseRedirect(request.path_info)

    return render(request, 'accounts/login.html')


def register_page(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if not first_name or not email or not password:
            messages.warning(request, 'First name, email and password are required.')
            return HttpResponseRedirect(request.path_info)

        try:
            validate_email(email)
        except ValidationError:
            messages.warning(request, 'Enter a valid email address.')
            return HttpResponseRedirect(request.path_info)

        if User.objects.filter(Q(username__iexact=email) | Q(email__iexact=email)).exists():
            messages.warning(request, 'Email is already taken.')
            return HttpResponseRedirect(request.path_info)

        try:
            validate_password(password)
        except ValidationError as error:
            messages.warning(request, ' '.join(error.messages))
            return HttpResponseRedirect(request.path_info)

        User.objects.create_user(
            username=email,
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password,
        )
        messages.success(request, 'An activation link has been sent to your email.')
        return HttpResponseRedirect(request.path_info)

    return render(request, 'accounts/register.html')


def activate_email(request, email_token):
    try:
        profile = Profile.objects.get(email_token=email_token)
    except Profile.DoesNotExist:
        return HttpResponse('Invalid or already used activation token', status=404)

    profile.is_email_verified = True
    profile.email_token = None
    profile.save(update_fields=['is_email_verified', 'email_token', 'updated_at'])
    messages.success(request, 'Your email has been verified. You can log in now.')
    return redirect('login')


def logout_page(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('index')

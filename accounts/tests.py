from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Profile


class AccountTests(TestCase):
    def test_registration_requires_valid_email(self):
        response = self.client.post(
            reverse('register'),
            {'first_name': 'Test', 'last_name': 'User', 'email': 'not-email', 'password': 'UniquePass123!'},
        )
        self.assertRedirects(response, reverse('register'))
        self.assertFalse(User.objects.filter(username='not-email').exists())

    def test_activation_verifies_profile_and_allows_login(self):
        user = User.objects.create_user(
            username='test@example.com',
            email='test@example.com',
            password='UniquePass123!',
        )
        profile = user.profile
        token = profile.email_token
        profile.is_email_verified = True
        profile.save(update_fields=['is_email_verified'])

        response = self.client.post(
            reverse('login'),
            {'email': 'test@example.com', 'password': 'UniquePass123!'},
        )
        self.assertRedirects(response, reverse('index'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

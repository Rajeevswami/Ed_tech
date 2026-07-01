from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status


class AuthFlowTests(APITestCase):
    """Covers the core signup -> login -> access-protected-route flow.
    These are the highest-risk endpoints in the platform (auth + payments),
    so they get test coverage first."""

    def setUp(self):
        self.register_url = '/api/auth/register/'
        self.login_url = '/api/auth/login/'
        self.profile_url = '/api/auth/profile/'
        self.valid_payload = {
            'username': 'rajeev_test',
            'email': 'rajeev_test@example.com',
            'password': 'StrongPass123!',
        }

    def test_register_creates_user_and_returns_token(self):
        response = self.client.post(self.register_url, self.valid_payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
        self.assertTrue(User.objects.filter(username='rajeev_test').exists())

    def test_register_rejects_duplicate_username(self):
        self.client.post(self.register_url, self.valid_payload)
        response = self.client.post(self.register_url, self.valid_payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_with_correct_credentials_returns_token(self):
        self.client.post(self.register_url, self.valid_payload)
        response = self.client.post(self.login_url, {
            'username': 'rajeev_test',
            'password': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)

    def test_login_with_wrong_password_is_rejected(self):
        self.client.post(self.register_url, self.valid_payload)
        response = self.client.post(self.login_url, {
            'username': 'rajeev_test',
            'password': 'wrong-password',
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_endpoint_requires_authentication(self):
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_endpoint_accessible_with_token(self):
        register_response = self.client.post(self.register_url, self.valid_payload)
        token = register_response.data['token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token}')
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'rajeev_test')

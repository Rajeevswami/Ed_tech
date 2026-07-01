from django.test import TestCase, Client
from django.urls import reverse


class HealthCheckTests(TestCase):
    """The /healthz/ endpoint is what your hosting platform polls to decide
    if the container is alive — it must work with zero auth and zero DB deps."""

    def test_health_check_returns_200(self):
        client = Client()
        response = client.get('/healthz/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

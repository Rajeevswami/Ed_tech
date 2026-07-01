from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Course


class CourseVisibilityTests(APITestCase):
    """Unpublished/draft courses must never leak to anonymous or unrelated
    users — this is the core content-access rule for the whole platform."""

    def setUp(self):
        self.instructor = User.objects.create_user(username='instructor1', password='pass12345')
        self.published_course = Course.objects.create(
            instructor=self.instructor,
            title='Published Course',
            description='desc',
            thumbnail='course_thumbnails/test.jpg',
            price=499,
            category='python',
            is_published=True,
        )
        self.draft_course = Course.objects.create(
            instructor=self.instructor,
            title='Draft Course',
            description='desc',
            thumbnail='course_thumbnails/test.jpg',
            price=999,
            category='python',
            is_published=False,
        )

    def test_anonymous_user_sees_only_published_courses(self):
        response = self.client.get('/api/v1/courses/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [c['title'] for c in response.data['results']]
        self.assertIn('Published Course', titles)
        self.assertNotIn('Draft Course', titles)

    def test_authenticated_user_can_see_draft_courses(self):
        self.client.force_authenticate(user=self.instructor)
        response = self.client.get('/api/v1/courses/')
        titles = [c['title'] for c in response.data['results']]
        self.assertIn('Draft Course', titles)

    def test_anonymous_user_cannot_create_course(self):
        response = self.client.post('/api/v1/courses/', {
            'title': 'New Course', 'description': 'x', 'price': 100, 'category': 'python'
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

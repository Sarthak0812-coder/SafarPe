from django.test import TestCase, Client
from django.urls import reverse

class PlanTripViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('plantrip')

    def test_plan_trip_view_with_valid_grpid(self):
        # Simulate setting the session variable
        self.client.session['grpid'] = 'valid_group_id'  # Replace with an actual valid group ID if needed
        response = self.client.post(self.url)

        # Check if the response is successful
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'plantrip.html')

    def test_plan_trip_view_without_grpid(self):
        response = self.client.post(self.url)

        # Check if the response redirects to the error page
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'error.html')
        self.assertContains(response, "Group ID missing")

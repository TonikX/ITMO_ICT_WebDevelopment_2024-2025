from django.test import TestCase
from rest_framework.test import APIClient

from .models import Car, Driver, DrivingLicense, Ownership
from .seed_data import load


class GaragePracticeTests(TestCase):
    def setUp(self):
        self.seed_counts = load()
        self.client = APIClient()

    def test_seed_data_matches_practice_requirements(self):
        self.assertEqual(self.seed_counts, (7, 6, 10))
        self.assertEqual(Driver.objects.count(), 7)
        self.assertEqual(Car.objects.count(), 6)
        self.assertEqual(DrivingLicense.objects.count(), 7)
        for driver in Driver.objects.all():
            self.assertTrue(1 <= driver.ownerships.count() <= 3)

    def test_practice_queries_endpoint_exposes_required_orm_results(self):
        response = self.client.get("/api/garage/practice-queries/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("license_for_driver", response.data)
        self.assertEqual(response.data["license_for_driver"]["driver_id"], Driver.objects.order_by("id").first().id)
        self.assertIn("oldest_license_issue_date", response.data)
        self.assertIn("latest_ownership_date", response.data)
        self.assertEqual(len(response.data["car_count_per_driver"]), 7)
        self.assertEqual(len(response.data["car_count_per_make"]), 5)
        self.assertEqual(len(response.data["drivers_ordered_by_license_date"]), 7)

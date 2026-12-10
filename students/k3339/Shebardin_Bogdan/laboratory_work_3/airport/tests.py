from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import (
    Aircraft, AircraftBrand, AircraftType, Employee, Flight, Organization,
    Route, RouteAircraftType,
)


class AirportApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="airport-test", password="test-password-123"
        )
        self.client.force_authenticate(self.user)

        self.airline = Organization.objects.create(
            name="Test Air", organization_type=Organization.Kind.AIRLINE
        )
        self.brand = AircraftBrand.objects.create(
            name="Test brand", characteristics="Passenger aircraft"
        )
        self.aircraft_type = AircraftType.objects.create(
            brand=self.brand,
            model_name="T-100",
            seat_count=100,
            speed_kmh=800,
            range_km=5000,
        )
        self.route = Route.objects.create(
            origin="Moscow", destination="Kazan", distance_km=720
        )
        self.aircraft = Aircraft.objects.create(
            tail_number="RA-00001",
            aircraft_type=self.aircraft_type,
            carrier=self.airline,
        )

    def create_flight(self, *, sold_tickets=70):
        now = timezone.now()
        return Flight.objects.create(
            flight_number="TA-101",
            route=self.route,
            aircraft=self.aircraft,
            departure_at=now + timedelta(days=1),
            arrival_at=now + timedelta(days=1, hours=2),
            sold_tickets=sold_tickets,
        )

    def test_api_requires_authentication(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/airport/routes/")
        self.assertEqual(response.status_code, 401)

    def test_route_type_link_is_nested_many_to_many(self):
        response = self.client.post(
            f"/api/airport/routes/{self.route.id}/aircraft-types/",
            {"aircraft_type_id": self.aircraft_type.id, "is_active": True},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)

        route_response = self.client.get(f"/api/airport/routes/{self.route.id}/")
        self.assertEqual(route_response.status_code, 200)
        self.assertEqual(
            route_response.data["aircraft_types"][0]["model_name"], "T-100"
        )

    def test_flight_rejects_aircraft_type_not_allowed_on_route(self):
        now = timezone.now()
        response = self.client.post(
            "/api/airport/flights/",
            {
                "flight_number": "TA-101",
                "route_id": self.route.id,
                "aircraft_id": self.aircraft.id,
                "departure_at": (now + timedelta(days=1)).isoformat(),
                "arrival_at": (now + timedelta(days=1, hours=2)).isoformat(),
                "sold_tickets": 70,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("aircraft", response.data)

    def test_flight_crud_and_available_seats(self):
        RouteAircraftType.objects.create(
            route=self.route, aircraft_type=self.aircraft_type
        )
        now = timezone.now()
        response = self.client.post(
            "/api/airport/flights/",
            {
                "flight_number": "TA-101",
                "route_id": self.route.id,
                "aircraft_id": self.aircraft.id,
                "departure_at": (now + timedelta(days=1)).isoformat(),
                "arrival_at": (now + timedelta(days=1, hours=2)).isoformat(),
                "sold_tickets": 70,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        flight_id = response.data["id"]
        self.assertEqual(response.data["available_seats"], 30)
        self.assertEqual(response.data["fill_percent"], 70.0)

        seats = self.client.get(
            f"/api/airport/flights/{flight_id}/available-seats/"
        )
        self.assertEqual(seats.status_code, 200)
        self.assertEqual(seats.data["available_seats"], 30)

    def test_stop_validation_and_composite_key_detail_route(self):
        flight = self.create_flight()
        arrival = timezone.now() + timedelta(days=1, hours=1)
        invalid = self.client.post(
            f"/api/airport/flights/{flight.id}/stops/",
            {
                "sequence_no": 1,
                "airport": "Samara",
                "arrival_at": arrival.isoformat(),
                "departure_at": (arrival - timedelta(minutes=10)).isoformat(),
            },
            format="json",
        )
        self.assertEqual(invalid.status_code, 400)

        created = self.client.post(
            f"/api/airport/flights/{flight.id}/stops/",
            {
                "sequence_no": 1,
                "airport": "Samara",
                "arrival_at": arrival.isoformat(),
                "departure_at": (arrival + timedelta(minutes=30)).isoformat(),
            },
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.data)

        detail = self.client.get(
            f"/api/airport/flights/{flight.id}/stops/1/"
        )
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["airport"], "Samara")

    def test_crew_assignment_rejects_former_employee(self):
        flight = self.create_flight()
        employee = Employee.objects.create(
            organization=self.airline,
            full_name="Test Pilot",
            age=40,
            education="Aviation academy",
            experience_years=12,
            passport_number="TEST-PASSPORT-1",
            hired_at=timezone.localdate() - timedelta(days=5000),
            fired_at=timezone.localdate() - timedelta(days=1),
        )
        response = self.client.post(
            f"/api/airport/flights/{flight.id}/crew/",
            {
                "employee_id": employee.id,
                "role": "captain",
                "is_cleared": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("employee_id", response.data)

    def test_variant_analytics_endpoints(self):
        RouteAircraftType.objects.create(
            route=self.route, aircraft_type=self.aircraft_type
        )
        flight = self.create_flight(sold_tickets=70)

        brand = self.client.get(
            f"/api/airport/analytics/most-frequent-brand/?route_id={self.route.id}"
        )
        self.assertEqual(brand.status_code, 200)
        self.assertEqual(brand.data["top_brands"][0]["brand_name"], "Test brand")

        underfilled = self.client.get(
            "/api/airport/analytics/underfilled-routes/?threshold=80"
        )
        self.assertEqual(underfilled.status_code, 200, underfilled.data)
        self.assertEqual(len(underfilled.data), 1)
        self.assertEqual(underfilled.data[0]["underfilled_flight_count"], 1)
        self.assertEqual(underfilled.data[0]["flights"][0]["id"], flight.id)

        self.aircraft.status = Aircraft.Status.MAINTENANCE
        self.aircraft.save(update_fields=["status"])
        maintenance = self.client.get(
            "/api/airport/analytics/aircraft-in-maintenance/"
        )
        self.assertEqual(maintenance.status_code, 200)
        self.assertEqual(maintenance.data["aircraft_in_maintenance"], 1)

        Employee.objects.create(
            organization=self.airline,
            full_name="Active employee",
            age=30,
            education="University",
            experience_years=5,
            passport_number="TEST-PASSPORT-2",
        )
        employee_count = self.client.get(
            f"/api/airport/analytics/airlines/{self.airline.id}/employee-count/"
        )
        self.assertEqual(employee_count.status_code, 200)
        self.assertEqual(employee_count.data["active_employee_count"], 1)

        airport_owner = Organization.objects.create(
            name="Airport Owner", organization_type=Organization.Kind.AIRPORT_OWNER
        )
        Aircraft.objects.create(
            tail_number="RA-00002",
            aircraft_type=self.aircraft_type,
            carrier=airport_owner,
        )
        fleet = self.client.get(
            "/api/airport/analytics/airport-owner-fleet/"
        )
        self.assertEqual(fleet.status_code, 200)
        self.assertEqual(fleet.data[0]["total_aircraft"], 1)
        self.assertEqual(fleet.data[0]["brands"][0]["aircraft_count"], 1)
        self.assertEqual(fleet.data[0]["brands"][0]["brand_name"], "Test brand")

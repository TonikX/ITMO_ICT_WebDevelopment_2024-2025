"""Idempotent sample data for manually exploring the airport API."""

from datetime import datetime, time, timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .models import (
    Aircraft,
    AircraftBrand,
    AircraftType,
    Employee,
    Flight,
    FlightCrewAssignment,
    FlightStop,
    Organization,
    Route,
    RouteAircraftType,
)


@transaction.atomic
def load_demo_data():
    today = timezone.localdate()

    owner, _ = Organization.objects.update_or_create(
        name="ООО «Терминал Север»",
        defaults={"organization_type": Organization.Kind.AIRPORT_OWNER},
    )
    aeroflot, _ = Organization.objects.update_or_create(
        name="АО «Аэрофлот»",
        defaults={"organization_type": Organization.Kind.AIRLINE},
    )
    northwind, _ = Organization.objects.update_or_create(
        name="АО «Северный ветер»",
        defaults={"organization_type": Organization.Kind.AIRLINE},
    )

    boeing, _ = AircraftBrand.objects.update_or_create(
        name="Boeing",
        defaults={"characteristics": "Американский производитель пассажирских самолётов."},
    )
    airbus, _ = AircraftBrand.objects.update_or_create(
        name="Airbus",
        defaults={"characteristics": "Европейский производитель пассажирских самолётов."},
    )
    sukhoi, _ = AircraftBrand.objects.update_or_create(
        name="Sukhoi",
        defaults={"characteristics": "Российский производитель региональных самолётов."},
    )

    aircraft_types = {}
    for brand, model_name, seats, speed, distance in [
        (boeing, "737-800", 189, 842, 5765),
        (airbus, "A320-200", 180, 840, 6150),
        (sukhoi, "Superjet 100", 100, 830, 4320),
    ]:
        aircraft_types[model_name], _ = AircraftType.objects.update_or_create(
            brand=brand,
            model_name=model_name,
            defaults={
                "seat_count": seats,
                "speed_kmh": speed,
                "range_km": distance,
            },
        )

    routes = {}
    for origin, destination, distance in [
        ("Москва", "Казань", 720),
        ("Москва", "Сочи", 1360),
        ("Казань", "Сочи", 1470),
    ]:
        routes[(origin, destination)], _ = Route.objects.update_or_create(
            origin=origin,
            destination=destination,
            defaults={"distance_km": distance},
        )

    allowed_types = {
        ("Москва", "Казань"): ("737-800", "A320-200", "Superjet 100"),
        ("Москва", "Сочи"): ("737-800", "A320-200", "Superjet 100"),
        ("Казань", "Сочи"): ("A320-200", "Superjet 100"),
    }
    for route_key, type_names in allowed_types.items():
        for type_name in type_names:
            RouteAircraftType.objects.update_or_create(
                route=routes[route_key],
                aircraft_type=aircraft_types[type_name],
                defaults={"is_active": True, "note": "Демонстрационный допуск."},
            )

    aircraft = {}
    for tail, model_name, carrier, status in [
        ("DEMO-OWN-737", "737-800", owner, Aircraft.Status.IN_SERVICE),
        ("DEMO-OWN-SSJ", "Superjet 100", owner, Aircraft.Status.IN_SERVICE),
        ("DEMO-AF-737", "737-800", aeroflot, Aircraft.Status.IN_SERVICE),
        ("DEMO-AF-A320", "A320-200", aeroflot, Aircraft.Status.IN_SERVICE),
        ("DEMO-NW-A320", "A320-200", northwind, Aircraft.Status.IN_SERVICE),
        ("DEMO-NW-SSJ", "Superjet 100", northwind, Aircraft.Status.MAINTENANCE),
        ("DEMO-RETIRED", "737-800", owner, Aircraft.Status.RETIRED),
    ]:
        aircraft[tail], _ = Aircraft.objects.update_or_create(
            tail_number=tail,
            defaults={
                "aircraft_type": aircraft_types[model_name],
                "carrier": carrier,
                "status": status,
            },
        )

    employees = {}
    employee_rows = [
        ("DEMO-EMP-001", owner, "Анна Петрова", 38, "Высшее, транспортный менеджмент", "15.00", None),
        ("DEMO-EMP-002", owner, "Павел Кузнецов", 45, "Высшее, авиационная безопасность", "21.00", None),
        ("DEMO-EMP-003", aeroflot, "Сергей Иванов", 42, "Высшее, лётное училище", "18.00", None),
        ("DEMO-EMP-004", aeroflot, "Мария Соколова", 35, "Высшее, лётное училище", "11.00", None),
        ("DEMO-EMP-005", aeroflot, "Дарья Смирнова", 31, "Среднее профессиональное", "8.00", None),
        ("DEMO-EMP-006", northwind, "Алексей Орлов", 39, "Высшее, лётное училище", "16.00", None),
        ("DEMO-EMP-007", northwind, "Елена Волкова", 29, "Среднее профессиональное", "6.00", None),
        ("DEMO-EMP-008", northwind, "Олег Васильев", 36, "Высшее, авиационный менеджмент", "10.00", today - timedelta(days=30)),
    ]
    for passport, organization, full_name, age, education, experience, fired_at in employee_rows:
        employees[passport], _ = Employee.objects.update_or_create(
            passport_number=passport,
            defaults={
                "organization": organization,
                "full_name": full_name,
                "age": age,
                "education": education,
                "experience_years": Decimal(experience),
                "hired_at": today - timedelta(days=3650),
                "fired_at": fired_at,
            },
        )

    def departure_on(days_from_today, hour):
        local_date = today + timedelta(days=days_from_today)
        value = datetime.combine(local_date, time(hour=hour))
        return timezone.make_aware(value, timezone.get_current_timezone())

    flight_rows = [
        ("DEMO-AF101", routes[("Москва", "Казань")], aircraft["DEMO-AF-737"], 1, 8, 3, 170),
        ("DEMO-AF102", routes[("Москва", "Казань")], aircraft["DEMO-AF-737"], 2, 9, 3, 120),
        ("DEMO-AF201", routes[("Москва", "Сочи")], aircraft["DEMO-AF-A320"], 3, 6, 5, 60),
        ("DEMO-NW301", routes[("Казань", "Сочи")], aircraft["DEMO-NW-A320"], 4, 10, 4, 179),
        ("DEMO-NW401", routes[("Москва", "Сочи")], aircraft["DEMO-NW-A320"], 5, 14, 5, 24),
    ]
    flights = {}
    for number, route, plane, day, hour, duration, sold in flight_rows:
        departure_at = departure_on(day, hour)
        flights[number], _ = Flight.objects.update_or_create(
            flight_number=number,
            defaults={
                "route": route,
                "aircraft": plane,
                "departure_at": departure_at,
                "arrival_at": departure_at + timedelta(hours=duration),
                "sold_tickets": sold,
            },
        )

    stop_flight = flights["DEMO-AF201"]
    stop_arrival = stop_flight.departure_at + timedelta(hours=2)
    FlightStop.objects.update_or_create(
        flight=stop_flight,
        sequence_no=1,
        defaults={
            "airport": "Самара",
            "arrival_at": stop_arrival,
            "departure_at": stop_arrival + timedelta(minutes=35),
        },
    )

    crew_rows = [
        ("DEMO-AF101", "DEMO-EMP-003", FlightCrewAssignment.Role.CAPTAIN),
        ("DEMO-AF101", "DEMO-EMP-004", FlightCrewAssignment.Role.FIRST_OFFICER),
        ("DEMO-AF101", "DEMO-EMP-005", FlightCrewAssignment.Role.ATTENDANT),
        ("DEMO-AF102", "DEMO-EMP-003", FlightCrewAssignment.Role.CAPTAIN),
        ("DEMO-AF102", "DEMO-EMP-004", FlightCrewAssignment.Role.FIRST_OFFICER),
        ("DEMO-AF201", "DEMO-EMP-003", FlightCrewAssignment.Role.CAPTAIN),
        ("DEMO-AF201", "DEMO-EMP-005", FlightCrewAssignment.Role.ATTENDANT),
        ("DEMO-NW301", "DEMO-EMP-006", FlightCrewAssignment.Role.CAPTAIN),
        ("DEMO-NW301", "DEMO-EMP-007", FlightCrewAssignment.Role.ATTENDANT),
    ]
    for flight_number, employee_passport, role in crew_rows:
        FlightCrewAssignment.objects.update_or_create(
            flight=flights[flight_number],
            employee=employees[employee_passport],
            defaults={
                "role": role,
                "is_cleared": True,
                "clearance_note": "Допуск подтверждён для демонстрационного набора.",
            },
        )

    return {
        "organizations": len({owner.pk, aeroflot.pk, northwind.pk}),
        "brands": 3,
        "aircraft_types": len(aircraft_types),
        "routes": len(routes),
        "aircraft": len(aircraft),
        "employees": len(employees),
        "flights": len(flights),
        "stops": 1,
        "crew_assignments": len(crew_rows),
    }

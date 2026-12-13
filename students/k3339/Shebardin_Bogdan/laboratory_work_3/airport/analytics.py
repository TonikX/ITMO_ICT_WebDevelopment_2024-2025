from django.db.models import Count, ExpressionWrapper, F, FloatField, Q
from django.db.models.functions import Cast
from rest_framework.exceptions import ValidationError

from .models import Aircraft, Employee, Flight, Organization, Route


def fill_percent_expression():
    sold = Cast(F("sold_tickets"), output_field=FloatField())
    seats = Cast(F("aircraft__aircraft_type__seat_count"), output_field=FloatField())
    return ExpressionWrapper(sold * 100.0 / seats, output_field=FloatField())


def most_frequent_brand_on_route(route_id: int):
    rows = list(
        Flight.objects.filter(route_id=route_id)
        .values(
            brand_id=F("aircraft__aircraft_type__brand_id"),
            brand_name=F("aircraft__aircraft_type__brand__name"),
        )
        .annotate(flight_count=Count("id"))
        .order_by("-flight_count", "brand_name")
    )
    if not rows:
        return []
    top_count = rows[0]["flight_count"]
    return [row for row in rows if row["flight_count"] == top_count]


def underfilled_routes(threshold: float):
    if not 0 <= threshold <= 100:
        raise ValidationError({"threshold": "Укажите процент от 0 до 100."})
    underfilled_flights = Flight.objects.annotate(
        occupancy=fill_percent_expression()
    ).filter(occupancy__lt=threshold)
    routes = (
        Route.objects.filter(flights__in=underfilled_flights)
        .annotate(underfilled_flights=Count("flights", filter=Q(flights__in=underfilled_flights), distinct=True))
        .distinct()
        .order_by("origin", "destination")
    )
    return [
        {
            "route": route,
            "underfilled_flight_count": route.underfilled_flights,
            "flights": list(
                underfilled_flights.filter(route=route)
                .select_related("aircraft__aircraft_type__brand")
                .order_by("departure_at")
            ),
        }
        for route in routes
    ]


def aircraft_in_maintenance_count() -> int:
    return Aircraft.objects.filter(status=Aircraft.Status.MAINTENANCE).count()


def active_employee_count(organization: Organization) -> int:
    return Employee.objects.filter(organization=organization, fired_at__isnull=True).count()


def airport_owner_fleet_report():
    report = []
    owners = Organization.objects.filter(
        organization_type=Organization.Kind.AIRPORT_OWNER
    ).order_by("name")
    for owner in owners:
        brand_rows = list(
            Aircraft.objects.filter(carrier=owner)
            .values(
                brand_id=F("aircraft_type__brand_id"),
                brand_name=F("aircraft_type__brand__name"),
                characteristics=F("aircraft_type__brand__characteristics"),
            )
            .annotate(aircraft_count=Count("id"))
            .order_by("brand_name")
        )
        report.append({
            "organization_id": owner.id,
            "organization": owner.name,
            "total_aircraft": sum(row["aircraft_count"] for row in brand_rows),
            "brands": brand_rows,
        })
    return report

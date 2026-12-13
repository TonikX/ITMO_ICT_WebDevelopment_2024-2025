from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import (
    Aircraft, AircraftBrand, AircraftType, Employee, Flight, FlightCrewAssignment,
    FlightStop, Organization, Route, RouteAircraftType,
)


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ["id", "name", "organization_type"]


class AircraftBrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = AircraftBrand
        fields = ["id", "name", "characteristics"]


class AircraftTypeSerializer(serializers.ModelSerializer):
    brand = AircraftBrandSerializer(read_only=True)
    brand_id = serializers.PrimaryKeyRelatedField(
        source="brand", queryset=AircraftBrand.objects.all(), write_only=True
    )

    class Meta:
        model = AircraftType
        fields = ["id", "brand", "brand_id", "model_name", "seat_count", "speed_kmh", "range_km"]


class RouteAircraftTypeSerializer(serializers.ModelSerializer):
    route_id = serializers.IntegerField(read_only=True)
    aircraft_type = AircraftTypeSerializer(read_only=True)
    aircraft_type_id = serializers.PrimaryKeyRelatedField(
        source="aircraft_type", queryset=AircraftType.objects.all(), write_only=True
    )

    class Meta:
        model = RouteAircraftType
        fields = ["route_id", "aircraft_type", "aircraft_type_id", "is_active", "note"]


class RouteAircraftTypeUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouteAircraftType
        fields = ["is_active", "note"]


class RouteSerializer(serializers.ModelSerializer):
    aircraft_types = AircraftTypeSerializer(many=True, read_only=True)

    class Meta:
        model = Route
        fields = ["id", "origin", "destination", "distance_km", "aircraft_types"]


class AircraftSerializer(serializers.ModelSerializer):
    aircraft_type = AircraftTypeSerializer(read_only=True)
    aircraft_type_id = serializers.PrimaryKeyRelatedField(
        source="aircraft_type", queryset=AircraftType.objects.all(), write_only=True
    )
    carrier = OrganizationSerializer(read_only=True)
    carrier_id = serializers.PrimaryKeyRelatedField(
        source="carrier", queryset=Organization.objects.all(), write_only=True
    )

    class Meta:
        model = Aircraft
        fields = ["id", "tail_number", "aircraft_type", "aircraft_type_id", "carrier", "carrier_id", "status"]


class EmployeeSerializer(serializers.ModelSerializer):
    organization = OrganizationSerializer(read_only=True)
    organization_id = serializers.PrimaryKeyRelatedField(
        source="organization", queryset=Organization.objects.all(), write_only=True
    )
    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Employee
        fields = [
            "id", "organization", "organization_id", "full_name", "age", "education",
            "experience_years", "passport_number", "hired_at", "fired_at", "is_active",
        ]

    def validate(self, attrs):
        instance = self.instance
        hired_at = attrs.get("hired_at", getattr(instance, "hired_at", None))
        fired_at = attrs.get("fired_at", getattr(instance, "fired_at", None))
        if fired_at and hired_at and fired_at < hired_at:
            raise serializers.ValidationError(
                {"fired_at": "Дата увольнения не может быть раньше даты приёма."}
            )
        return attrs


class FlightStopSerializer(serializers.ModelSerializer):
    flight_id = serializers.IntegerField(read_only=True)

    class Meta:
        model = FlightStop
        fields = ["flight_id", "sequence_no", "airport", "arrival_at", "departure_at"]

    def validate(self, attrs):
        instance = self.instance
        arrival = attrs.get("arrival_at", getattr(instance, "arrival_at", None))
        departure = attrs.get("departure_at", getattr(instance, "departure_at", None))
        if arrival and departure and departure <= arrival:
            raise serializers.ValidationError(
                {"departure_at": "Вылет должен быть позже прибытия."}
            )
        return attrs


class FlightStopUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlightStop
        fields = ["airport", "arrival_at", "departure_at"]

    def validate(self, attrs):
        instance = self.instance
        arrival = attrs.get("arrival_at", getattr(instance, "arrival_at", None))
        departure = attrs.get("departure_at", getattr(instance, "departure_at", None))
        if arrival and departure and departure <= arrival:
            raise serializers.ValidationError(
                {"departure_at": "Вылет должен быть позже прибытия."}
            )
        return attrs


class FlightCrewAssignmentSerializer(serializers.ModelSerializer):
    flight_id = serializers.IntegerField(read_only=True)
    employee = EmployeeSerializer(read_only=True)
    employee_id = serializers.PrimaryKeyRelatedField(
        source="employee", queryset=Employee.objects.all(), write_only=True
    )

    class Meta:
        model = FlightCrewAssignment
        fields = ["flight_id", "employee", "employee_id", "role", "is_cleared", "clearance_note"]

    def validate_employee_id(self, employee):
        if employee.fired_at is not None:
            raise serializers.ValidationError("Уволенного работника нельзя включить в экипаж.")
        return employee


class FlightCrewAssignmentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlightCrewAssignment
        fields = ["role", "is_cleared", "clearance_note"]


class FlightSerializer(serializers.ModelSerializer):
    route = RouteSerializer(read_only=True)
    route_id = serializers.PrimaryKeyRelatedField(
        source="route", queryset=Route.objects.all(), write_only=True
    )
    aircraft = AircraftSerializer(read_only=True)
    aircraft_id = serializers.PrimaryKeyRelatedField(
        source="aircraft", queryset=Aircraft.objects.select_related("aircraft_type__brand", "carrier"),
        write_only=True,
    )
    stops = FlightStopSerializer(many=True, read_only=True)
    crew = FlightCrewAssignmentSerializer(source="crew_assignments", many=True, read_only=True)
    seat_count = serializers.IntegerField(read_only=True)
    available_seats = serializers.IntegerField(read_only=True)
    fill_percent = serializers.FloatField(read_only=True)

    class Meta:
        model = Flight
        fields = [
            "id", "flight_number", "route", "route_id", "aircraft", "aircraft_id",
            "departure_at", "arrival_at", "sold_tickets", "seat_count",
            "available_seats", "fill_percent", "stops", "crew",
        ]

    def validate(self, attrs):
        instance = self.instance
        candidate = Flight(
            route=attrs.get("route", getattr(instance, "route", None)),
            aircraft=attrs.get("aircraft", getattr(instance, "aircraft", None)),
            departure_at=attrs.get("departure_at", getattr(instance, "departure_at", None)),
            arrival_at=attrs.get("arrival_at", getattr(instance, "arrival_at", None)),
            sold_tickets=attrs.get("sold_tickets", getattr(instance, "sold_tickets", 0)),
        )
        try:
            candidate.clean()
        except DjangoValidationError as exc:
            detail = getattr(exc, "message_dict", {"detail": exc.messages})
            raise serializers.ValidationError(detail) from exc
        return attrs

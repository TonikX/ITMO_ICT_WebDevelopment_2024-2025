from django.contrib.auth import get_user_model
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, serializers, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from . import analytics
from .models import (
    Aircraft, AircraftBrand, AircraftType, Employee, Flight, FlightCrewAssignment,
    FlightStop, Organization, Route, RouteAircraftType,
)
from .serializers import (
    AircraftBrandSerializer, AircraftSerializer, AircraftTypeSerializer,
    EmployeeSerializer, FlightCrewAssignmentSerializer,
    FlightCrewAssignmentUpdateSerializer, FlightSerializer, FlightStopSerializer,
    FlightStopUpdateSerializer, OrganizationSerializer, RouteAircraftTypeSerializer,
    RouteAircraftTypeUpdateSerializer, RouteSerializer,
)


class AirportModelViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]


class OrganizationViewSet(AirportModelViewSet):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer


class AircraftBrandViewSet(AirportModelViewSet):
    queryset = AircraftBrand.objects.all()
    serializer_class = AircraftBrandSerializer


class AircraftTypeViewSet(AirportModelViewSet):
    queryset = AircraftType.objects.select_related("brand").prefetch_related("routes")
    serializer_class = AircraftTypeSerializer


class AircraftViewSet(AirportModelViewSet):
    queryset = Aircraft.objects.select_related("aircraft_type__brand", "carrier")
    serializer_class = AircraftSerializer


class RouteViewSet(AirportModelViewSet):
    queryset = Route.objects.prefetch_related("aircraft_types__brand")
    serializer_class = RouteSerializer


class FlightViewSet(AirportModelViewSet):
    queryset = (
        Flight.objects.select_related(
            "route", "aircraft__aircraft_type__brand", "aircraft__carrier"
        )
        .prefetch_related(
            "route__aircraft_types__brand",
            "stops",
            "crew_assignments__employee__organization",
        )
    )
    serializer_class = FlightSerializer


class EmployeeViewSet(AirportModelViewSet):
    queryset = Employee.objects.select_related("organization")
    serializer_class = EmployeeSerializer


class RouteAircraftTypeListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = RouteAircraftTypeSerializer

    def get_queryset(self):
        return RouteAircraftType.objects.filter(
            route_id=self.kwargs["route_id"]
        ).select_related("route", "aircraft_type__brand")

    def perform_create(self, serializer):
        route = get_object_or_404(Route, pk=self.kwargs["route_id"])
        serializer.save(route=route)


class RouteAircraftTypeDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = "aircraft_type_id"
    lookup_url_kwarg = "aircraft_type_id"

    def get_queryset(self):
        return RouteAircraftType.objects.filter(
            route_id=self.kwargs["route_id"]
        ).select_related("route", "aircraft_type__brand")

    def get_serializer_class(self):
        if self.request.method in {"PUT", "PATCH"}:
            return RouteAircraftTypeUpdateSerializer
        return RouteAircraftTypeSerializer


class FlightStopListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = FlightStopSerializer

    def get_queryset(self):
        return FlightStop.objects.filter(flight_id=self.kwargs["flight_id"]).select_related("flight")

    def perform_create(self, serializer):
        flight = get_object_or_404(Flight, pk=self.kwargs["flight_id"])
        serializer.save(flight=flight)


class FlightStopDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = "sequence_no"
    lookup_url_kwarg = "sequence_no"

    def get_queryset(self):
        return FlightStop.objects.filter(flight_id=self.kwargs["flight_id"]).select_related("flight")

    def get_serializer_class(self):
        if self.request.method in {"PUT", "PATCH"}:
            return FlightStopUpdateSerializer
        return FlightStopSerializer


class FlightCrewListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = FlightCrewAssignmentSerializer

    def get_queryset(self):
        return FlightCrewAssignment.objects.filter(
            flight_id=self.kwargs["flight_id"]
        ).select_related("flight", "employee__organization")

    def perform_create(self, serializer):
        flight = get_object_or_404(Flight, pk=self.kwargs["flight_id"])
        serializer.save(flight=flight)


class FlightCrewDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = "employee_id"
    lookup_url_kwarg = "employee_id"

    def get_queryset(self):
        return FlightCrewAssignment.objects.filter(
            flight_id=self.kwargs["flight_id"]
        ).select_related("flight", "employee__organization")

    def get_serializer_class(self):
        if self.request.method in {"PUT", "PATCH"}:
            return FlightCrewAssignmentUpdateSerializer
        return FlightCrewAssignmentSerializer


class RouteBrandAnalyticsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            route_id = int(request.query_params["route_id"])
        except (KeyError, ValueError):
            raise ValidationError({"route_id": "Передайте целый route_id."})
        route = get_object_or_404(Route, pk=route_id)
        rows = analytics.most_frequent_brand_on_route(route.id)
        return Response({
            "route": RouteSerializer(route).data,
            "top_brands": rows,
        })


class UnderfilledRoutesView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            threshold = float(request.query_params.get("threshold", ""))
        except ValueError:
            raise ValidationError({"threshold": "Передайте порог заполнения от 0 до 100."})
        result = analytics.underfilled_routes(threshold)
        return Response([
            {
                "route": RouteSerializer(row["route"]).data,
                "underfilled_flight_count": row["underfilled_flight_count"],
                "flights": FlightSerializer(row["flights"], many=True).data,
            }
            for row in result
        ])


class AvailableSeatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, flight_id):
        flight = get_object_or_404(
            Flight.objects.select_related("aircraft__aircraft_type"),
            pk=flight_id,
        )
        return Response({
            "flight_id": flight.id,
            "flight_number": flight.flight_number,
            "seat_count": flight.seat_count,
            "sold_tickets": flight.sold_tickets,
            "available_seats": flight.available_seats,
        })


class AircraftInMaintenanceView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({
            "aircraft_in_maintenance": analytics.aircraft_in_maintenance_count()
        })


class AirlineEmployeeCountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, organization_id):
        organization = get_object_or_404(
            Organization,
            pk=organization_id,
            organization_type=Organization.Kind.AIRLINE,
        )
        return Response({
            "organization_id": organization.id,
            "organization": organization.name,
            "active_employee_count": analytics.active_employee_count(organization),
        })


class AirportOwnerFleetReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(analytics.airport_owner_fleet_report())


User = get_user_model()


class UserReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "is_active", "date_joined"]
        read_only_fields = fields


class UserListView(generics.ListAPIView):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserReadSerializer
    permission_classes = [permissions.IsAdminUser]


class CurrentUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserReadSerializer(request.user).data)

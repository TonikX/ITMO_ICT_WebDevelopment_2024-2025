from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AircraftBrandViewSet, AircraftInMaintenanceView, AircraftTypeViewSet,
    AircraftViewSet, AirportOwnerFleetReportView, AirlineEmployeeCountView,
    AvailableSeatsView, EmployeeViewSet, FlightCrewDetailView,
    FlightCrewListCreateView, FlightStopDetailView, FlightStopListCreateView,
    FlightViewSet, OrganizationViewSet, RouteAircraftTypeDetailView,
    RouteAircraftTypeListCreateView, RouteBrandAnalyticsView, RouteViewSet,
    UnderfilledRoutesView,
)

router = DefaultRouter()
router.register("organizations", OrganizationViewSet, basename="organization")
router.register("brands", AircraftBrandViewSet, basename="aircraft-brand")
router.register("aircraft-types", AircraftTypeViewSet, basename="aircraft-type")
router.register("aircraft", AircraftViewSet, basename="aircraft")
router.register("routes", RouteViewSet, basename="route")
router.register("flights", FlightViewSet, basename="flight")
router.register("employees", EmployeeViewSet, basename="employee")

urlpatterns = [
    path("routes/<int:route_id>/aircraft-types/", RouteAircraftTypeListCreateView.as_view()),
    path(
        "routes/<int:route_id>/aircraft-types/<int:aircraft_type_id>/",
        RouteAircraftTypeDetailView.as_view(),
    ),
    path("flights/<int:flight_id>/stops/", FlightStopListCreateView.as_view()),
    path(
        "flights/<int:flight_id>/stops/<int:sequence_no>/",
        FlightStopDetailView.as_view(),
    ),
    path("flights/<int:flight_id>/crew/", FlightCrewListCreateView.as_view()),
    path(
        "flights/<int:flight_id>/crew/<int:employee_id>/",
        FlightCrewDetailView.as_view(),
    ),
    path("analytics/most-frequent-brand/", RouteBrandAnalyticsView.as_view()),
    path("analytics/underfilled-routes/", UnderfilledRoutesView.as_view()),
    path("analytics/aircraft-in-maintenance/", AircraftInMaintenanceView.as_view()),
    path(
        "analytics/airlines/<int:organization_id>/employee-count/",
        AirlineEmployeeCountView.as_view(),
    ),
    path(
        "analytics/airport-owner-fleet/",
        AirportOwnerFleetReportView.as_view(),
    ),
    path("flights/<int:flight_id>/available-seats/", AvailableSeatsView.as_view()),
    path("", include(router.urls)),
]

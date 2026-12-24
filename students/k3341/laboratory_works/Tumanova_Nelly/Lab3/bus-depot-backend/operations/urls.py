from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('bus-routes', views.BusRouteViewSet)
router.register('driver-bus', views.DriverBusViewSet)
router.register('flights', views.FlightViewSet)
router.register('reports', views.ReportViewSet, basename='reports')

urlpatterns = router.urls
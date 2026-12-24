from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('routes', views.RouteViewSet)
router.register('directions', views.DirectionViewSet)
router.register('intervals', views.MovementIntervalViewSet)
router.register('stops', views.BusStopViewSet)
router.register('direction-stops', views.DirectionStopViewSet)

urlpatterns = router.urls
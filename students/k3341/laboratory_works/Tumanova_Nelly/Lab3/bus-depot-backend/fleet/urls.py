from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('bus-types', views.BusTypeViewSet)
router.register('buses', views.BusViewSet)
router.register('downtimes', views.BusDowntimeViewSet)

urlpatterns = router.urls
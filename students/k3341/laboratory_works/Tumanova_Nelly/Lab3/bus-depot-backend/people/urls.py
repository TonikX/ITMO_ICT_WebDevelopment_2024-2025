from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('persons', views.PersonViewSet)
router.register('driver-classes', views.DriverClassViewSet)
router.register('drivers', views.DriverViewSet)
router.register('driver-downtimes', views.DriverDowntimeViewSet)

urlpatterns = router.urls
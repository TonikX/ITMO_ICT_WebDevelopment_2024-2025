from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from warriors.views import WarriorViewSet

router = DefaultRouter()
router.register("warriors", WarriorViewSet, basename="warrior")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/skills/", include("warriors.skill_urls")),
]

from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.owner_list, name="owner_list"),
    path("login/", LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", LogoutView.as_view(next_page="owner_list", http_method_names=["post"]), name="logout"),
    path("owner/new/", views.owner_create, name="owner_create"),
    path("owner/<int:owner_id>/", views.owner_detail, name="owner_detail"),
    path("cars/", views.CarListView.as_view(), name="car_list"),
    path("cars/new/", views.CarCreateView.as_view(), name="car_create"),
    path("cars/<int:pk>/", views.CarDetailView.as_view(), name="car_detail"),
    path("cars/<int:pk>/edit/", views.CarUpdateView.as_view(), name="car_update"),
    path("cars/<int:pk>/delete/", views.CarDeleteView.as_view(), name="car_delete"),
]

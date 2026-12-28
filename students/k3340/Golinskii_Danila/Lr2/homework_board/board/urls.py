from django.contrib.auth.views import LoginView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.board, name="board"),
    path("login/", LoginView.as_view(template_name="login.jinja", redirect_authenticated_user=True), name="login"),
    path("register/", views.register, name="register"),
    path("logout/", views.sign_out, name="logout"),
    path("grades/", views.grades, name="grades"),
    path("journal/", views.journal, name="journal"),
    path("assignments/new/", views.assignment_form, name="assignment_create"),
    path("assignments/<int:pk>/", views.detail, name="detail"),
    path("assignments/<int:pk>/edit/", views.assignment_form, name="assignment_edit"),
]

from django.urls import path
from .views import DriverListView,DriverDetailView,CarListView,CarDetailView,PracticeQueriesView
urlpatterns=[path("drivers/",DriverListView.as_view()),path("drivers/<int:pk>/",DriverDetailView.as_view()),path("cars/",CarListView.as_view()),path("cars/<int:pk>/",CarDetailView.as_view()),path("practice-queries/",PracticeQueriesView.as_view())]

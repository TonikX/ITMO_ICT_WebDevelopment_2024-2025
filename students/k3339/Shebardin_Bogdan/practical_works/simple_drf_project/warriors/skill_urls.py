from django.urls import path
from .skill_views import SkillDetailAPIView,SkillListCreateAPIView
urlpatterns=[path("",SkillListCreateAPIView.as_view()),path("<int:pk>/",SkillDetailAPIView.as_view())]

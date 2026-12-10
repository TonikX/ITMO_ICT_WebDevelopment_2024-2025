from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Warrior
from .serializers import WarriorSerializer
class WarriorViewSet(viewsets.ModelViewSet):
 queryset=Warrior.objects.select_related("profession").prefetch_related("warrior_skills__skill")
 serializer_class=WarriorSerializer
 permission_classes=[IsAuthenticatedOrReadOnly]

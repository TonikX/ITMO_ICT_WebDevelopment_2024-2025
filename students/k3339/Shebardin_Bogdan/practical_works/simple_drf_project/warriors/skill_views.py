from rest_framework import status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Skill
from .serializers import SkillSerializer
class SkillListCreateAPIView(APIView):
 permission_classes=[IsAuthenticatedOrReadOnly]
 def get(self,request): return Response(SkillSerializer(Skill.objects.all().order_by("title"),many=True).data)
 def post(self,request):
  s=SkillSerializer(data=request.data); s.is_valid(raise_exception=True); s.save()
  return Response(s.data,status=status.HTTP_201_CREATED)
class SkillDetailAPIView(APIView):
 permission_classes=[IsAuthenticatedOrReadOnly]
 def get(self,request,pk): return Response(SkillSerializer(get_object_or_404(Skill,pk=pk)).data)

from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Car,Driver
from . import queries as q
from .serializers import CarSerializer,DriverSerializer,LicenseSerializer
class DriverListView(generics.ListCreateAPIView):
 queryset=Driver.objects.select_related("license").prefetch_related("ownerships__car")
 serializer_class=DriverSerializer
 permission_classes=[IsAuthenticatedOrReadOnly]
class DriverDetailView(generics.RetrieveUpdateDestroyAPIView):
 queryset=Driver.objects.select_related("license").prefetch_related("ownerships__car")
 serializer_class=DriverSerializer
 permission_classes=[IsAuthenticatedOrReadOnly]
class CarListView(generics.ListCreateAPIView):
 queryset=Car.objects.prefetch_related("ownerships__driver")
 serializer_class=CarSerializer
 permission_classes=[IsAuthenticatedOrReadOnly]
class CarDetailView(generics.RetrieveUpdateDestroyAPIView):
 queryset=Car.objects.prefetch_related("ownerships__driver")
 serializer_class=CarSerializer
 permission_classes=[IsAuthenticatedOrReadOnly]
class PracticeQueriesView(APIView):
 def get(self,request):
  licensed_driver_id=Driver.objects.filter(license__isnull=False).order_by("id").values_list("id",flat=True).first()
  license_data=(
   {"driver_id":licensed_driver_id,"license":LicenseSerializer(q.license_for_driver(licensed_driver_id)).data}
   if licensed_driver_id is not None else None
  )
  return Response({"toyota_cars":CarSerializer(q.toyota_cars(),many=True).data,"drivers_named_oleg":DriverSerializer(q.drivers_named_oleg(),many=True).data,"license_for_driver":license_data,"drivers_with_red_cars":DriverSerializer(q.drivers_with_red_cars(),many=True).data,"owners_by_year_2020":DriverSerializer(q.owners_whose_ownership_started_in(2020),many=True).data,"oldest_license_issue_date":q.oldest_license_issue_date(),"latest_ownership_date":q.latest_ownership_date_for_existing_models(),"car_count_per_driver":[{"driver":x.full_name,"count":x.car_count} for x in q.car_count_per_driver()],"car_count_per_make":list(q.car_count_per_make()),"drivers_ordered_by_license_date":DriverSerializer(q.drivers_ordered_by_license_date(),many=True).data})

from rest_framework import serializers
from .models import Car,Driver,DrivingLicense,Ownership
class LicenseSerializer(serializers.ModelSerializer):
 class Meta: model=DrivingLicense; fields="__all__"
class OwnershipSerializer(serializers.ModelSerializer):
 car=serializers.StringRelatedField(read_only=True)
 class Meta: model=Ownership; fields="__all__"
class DriverSerializer(serializers.ModelSerializer):
 license=LicenseSerializer(read_only=True)
 ownerships=OwnershipSerializer(many=True,read_only=True)
 class Meta: model=Driver; fields="__all__"
class CarSerializer(serializers.ModelSerializer):
 ownerships=OwnershipSerializer(many=True,read_only=True)
 class Meta: model=Car; fields="__all__"

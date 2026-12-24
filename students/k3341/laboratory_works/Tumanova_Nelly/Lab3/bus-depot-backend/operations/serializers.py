from datetime import date

from people.serializers import DriverSerializer
from fleet.serializers import BusSerializer
from rest_framework import serializers
from .models import BusRoute, DriverBus, Flight


class BusRouteSerializer(serializers.ModelSerializer):
    bus_number = serializers.CharField(source='bus.state_number', read_only=True)
    route_name = serializers.CharField(source='route.name', read_only=True)

    class Meta:
        model = BusRoute
        fields = '__all__'

    def validate(self, attrs):
        bus = attrs.get('bus') or getattr(self.instance, 'bus', None)
        if bus and not bus.is_active:
            raise serializers.ValidationError({'bus': 'Автобус списан.'})
        return attrs


class DriverBusSerializer(serializers.ModelSerializer):
    bus_number = serializers.CharField(source='bus.state_number', read_only=True)
    driver_name = serializers.CharField(source='driver.__str__', read_only=True)
    driver_detail = DriverSerializer(source='driver', read_only=True)
    bus_detail = BusSerializer(source='bus', read_only=True)

    class Meta:
        model = DriverBus
        fields = '__all__'

    def validate(self, attrs):
        driver = attrs.get('driver') or getattr(self.instance, 'driver', None)
        if driver and driver.termination_date and driver.termination_date <= date.today():
            raise serializers.ValidationError({'driver': 'Водитель уволен.'})
        bus = attrs.get('bus') or getattr(self.instance, 'bus', None)
        if bus and not bus.is_active:
            raise serializers.ValidationError({'bus': 'Автобус списан.'})
        return attrs


class FlightSerializer(serializers.ModelSerializer):
    route_id = serializers.IntegerField(source='direction.route.id', read_only=True)
    route_name = serializers.CharField(source='direction.route.name', read_only=True)
    direction_id = serializers.IntegerField(source='direction.id', read_only=True)
    direction_name = serializers.CharField(source='direction.name', read_only=True)
    bus_id = serializers.IntegerField(source='bus.id', read_only=True)
    bus_number = serializers.CharField(source='bus.state_number', read_only=True)
    driver_id = serializers.IntegerField(source='driver.id', read_only=True)
    driver_name = serializers.SerializerMethodField()
    arrival_time = serializers.SerializerMethodField()

    class Meta:
        model = Flight
        fields = '__all__'

    @staticmethod
    def get_driver_name(obj):
        return str(obj.driver)

    @staticmethod
    def get_arrival_time(obj):
        if not obj.direction:
            return None
        total_minutes = obj.direction.total_time
        from datetime import datetime, timedelta
        start = datetime.combine(obj.start_date, obj.start_time)
        arrival = start + timedelta(minutes=total_minutes)
        return arrival.time().strftime('%H:%M')
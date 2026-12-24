from rest_framework import serializers
from .models import Route, Direction, MovementInterval, BusStop, DirectionStop


class DirectionSerializer(serializers.ModelSerializer):
    route_name = serializers.CharField(source='route.name', read_only=True)
    total_distance = serializers.ReadOnlyField()
    stops_count = serializers.ReadOnlyField()
    total_time = serializers.ReadOnlyField()

    class Meta:
        model = Direction
        fields = '__all__'


class RouteSerializer(serializers.ModelSerializer):
    directions = DirectionSerializer(many=True, read_only=True)

    class Meta:
        model = Route
        fields = '__all__'


class MovementIntervalSerializer(serializers.ModelSerializer):
    route_name = serializers.CharField(source='direction.route.name', read_only=True)
    direction_name = serializers.CharField(source='direction.name', read_only=True)

    class Meta:
        model = MovementInterval
        fields = '__all__'


class BusStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusStop
        fields = '__all__'


class DirectionStopSerializer(serializers.ModelSerializer):
    stop_name = serializers.CharField(source='stop.name', read_only=True)

    class Meta:
        model = DirectionStop
        fields = '__all__'
from django.db.models import Q
from rest_framework import serializers
from .models import BusType, Bus, BusDowntime


class BusTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusType
        fields = '__all__'


class BusSerializer(serializers.ModelSerializer):
    type_name = serializers.CharField(source='type.name', read_only=True)
    type_capacity = serializers.IntegerField(source='type.capacity', read_only=True)
    type_seats_number = serializers.IntegerField(source='type.seats_number', read_only=True)
    is_downtime = serializers.BooleanField(read_only=True, default=False)
    age = serializers.SerializerMethodField()
    routes_on_date = serializers.SerializerMethodField()

    class Meta:
        model = Bus
        fields = '__all__'

    def get_age(self, obj):
        return obj.age_on(self.context.get('on_date'))

    def get_routes_on_date(self, obj):
        on_date = self.context.get('on_date')
        if not on_date:
            return []
        from operations.models import BusRoute
        from routes.serializers import RouteSerializer

        assignments = (
            BusRoute.objects
            .filter(bus=obj, start_date__lte=on_date)
            .filter(
                Q(end_date__isnull=True) | Q(end_date__gte=on_date)
            )
            .select_related('route')
        )
        route_ids = [a.route_id for a in assignments]
        from routes.models import Route
        routes = Route.objects.filter(id__in=route_ids).prefetch_related('directions')
        return RouteSerializer(routes, many=True, context=self.context).data


class BusDowntimeSerializer(serializers.ModelSerializer):
    bus_number = serializers.CharField(source='bus.state_number', read_only=True)

    class Meta:
        model = BusDowntime
        fields = '__all__'
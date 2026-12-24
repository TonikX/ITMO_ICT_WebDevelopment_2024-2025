from datetime import date as date_cls
from datetime import datetime, timedelta

import holidays
from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Route, Direction, MovementInterval, BusStop, DirectionStop
from .serializers import RouteSerializer, DirectionSerializer, MovementIntervalSerializer, BusStopSerializer, DirectionStopSerializer


def resolve_day_type(d: date_cls) -> str:
    ru_holidays = holidays.Russia(years=d.year)
    if d in ru_holidays:
        return 'holiday'
    if d.weekday() >= 5:
        return 'weekend'
    return 'weekday'


class RouteViewSet(viewsets.ModelViewSet):
    queryset = Route.objects.prefetch_related(
        'directions__stops__stop',
        'directions__intervals',
    ).all()
    serializer_class = RouteSerializer

    @action(detail=True, methods=['get'], url_path='day')
    def day(self, request, pk=None):
        route = self.get_object()
        on_date = request.query_params.get('on_date')
        if not on_date:
            return Response({'detail': 'Нужен on_date'}, status=400)
        try:
            d = date_cls.fromisoformat(on_date)
        except ValueError:
            return Response({'detail': 'Неверная дата'}, status=400)

        day_type = resolve_day_type(d)

        from operations.models import Flight, BusRoute
        from operations.serializers import FlightSerializer
        from fleet.models import Bus
        from fleet.serializers import BusSerializer

        directions = []
        for direction in route.directions.prefetch_related('stops', 'intervals'):
            flights = (
                Flight.objects
                .filter(direction=direction, start_date=d)
                .select_related('driver__person', 'driver__driver_class', 'bus', 'bus__type')
                .order_by('start_time')
            )
            flights_by_time = {
                f.start_time.strftime('%H:%M'): f for f in flights
            }

            slots = direction.time_slots(d, day_type)
            if not slots and day_type == 'holiday':
                slots = direction.time_slots(d, 'weekend')

            slot_keys = {t.strftime('%H:%M') for t in slots if hasattr(t, 'strftime')}
            extra = sorted(set(flights_by_time.keys()) - slot_keys)

            rows = []
            for t in slots:
                key = t.strftime('%H:%M') if hasattr(t, 'strftime') else t
                f = flights_by_time.get(key)
                arrival = None
                if hasattr(t, 'strftime'):
                    arrival_dt = datetime.combine(d, t) + timedelta(minutes=direction.total_time)
                    arrival = arrival_dt.time().strftime('%H:%M')
                rows.append({
                    'time': key,
                    'arrival_time': arrival,
                    'flight': FlightSerializer(f).data if f else None,
                })

            for key in extra:
                rows.append({
                    'time': key,
                    'arrival_time': None,
                    'flight': FlightSerializer(flights_by_time[key]).data,
                })

            rows.sort(key=lambda r: r['time'])

            directions.append({
                'id': direction.id,
                'name': direction.name,
                'stops_count': direction.stops_count,
                'total_distance': direction.total_distance,
                'total_time': direction.total_time,
                'day_type': day_type,
                'rows': rows,
            })

        bus_assignments = (
            BusRoute.objects
            .filter(route=route, start_date__lte=d)
            .filter(Q(end_date__isnull=True) | Q(end_date__gte=d))
            .select_related('bus', 'bus__type')
        )
        bus_ids = [a.bus_id for a in bus_assignments]
        bus_qs = Bus.objects.filter(id__in=bus_ids).select_related('type')
        bus_data = BusSerializer(
            bus_qs, many=True, context={'on_date': d, 'request': request}
        ).data

        return Response({
            'id': route.id,
            'name': route.name,
            'date': on_date,
            'day_type': day_type,
            'directions': directions,
            'buses': bus_data,
        })

class DirectionViewSet(viewsets.ModelViewSet):
    queryset = Direction.objects.select_related('route').all()
    serializer_class = DirectionSerializer

    def retrieve(self, request, *args, **kwargs):
        direction = self.get_object()
        data = self.get_serializer(direction).data
        stops = (
            direction.stops
            .select_related('stop')
            .order_by('order_number')
        )
        data['stops'] = DirectionStopSerializer(stops, many=True).data
        return Response(data)


class MovementIntervalViewSet(viewsets.ModelViewSet):
    queryset = MovementInterval.objects.select_related('direction').all()
    serializer_class = MovementIntervalSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        direction_id = self.request.query_params.get('direction')
        if direction_id:
            qs = qs.filter(direction_id=direction_id)
        return qs.order_by('day_type', 'start_time')


class BusStopViewSet(viewsets.ModelViewSet):
    queryset = BusStop.objects.all()
    serializer_class = BusStopSerializer


class DirectionStopViewSet(viewsets.ModelViewSet):
    queryset = DirectionStop.objects.select_related('direction', 'stop').all()
    serializer_class = DirectionStopSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        direction_id = self.request.query_params.get('direction')
        if direction_id:
            qs = qs.filter(direction_id=direction_id)
        return qs.order_by('direction', 'order_number')

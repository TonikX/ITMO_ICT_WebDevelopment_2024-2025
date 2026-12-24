from datetime import date as date_cls, datetime, time, date

from django.db.models import Count, Sum, Q
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from fleet.models import Bus, BusType, BusDowntime
from people.models import Driver
from routes.models import Route, DirectionStop
from .models import BusRoute, DriverBus, Flight
from .serializers import BusRouteSerializer, DriverBusSerializer, FlightSerializer


class BusRouteViewSet(viewsets.ModelViewSet):
    queryset = BusRoute.objects.select_related('bus', 'route').all()
    serializer_class = BusRouteSerializer


class DriverBusViewSet(viewsets.ModelViewSet):
    queryset = DriverBus.objects.select_related('bus', 'driver', 'driver__person', 'driver__driver_class').all()
    serializer_class = DriverBusSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params

        bus_id = params.get('bus')
        if bus_id:
            qs = qs.filter(bus_id=bus_id)

        driver_id = params.get('driver')
        if driver_id:
            qs = qs.filter(driver_id=driver_id)

        on_date = params.get('on_date')
        if on_date:
            try:
                d = date_cls.fromisoformat(on_date)
            except ValueError:
                d = None
            if d:
                qs = qs.filter(start_date__lte=d).filter(Q(end_date__isnull=True) | Q(end_date__gte=d))

        return qs.order_by('-start_date')

    @action(detail=False, methods=['post'], url_path='reassign')
    def reassign(self, request):
        driver_id = request.data.get('driver')
        bus_id = request.data.get('bus')
        if not driver_id or not bus_id:
            return Response({'detail': 'Нужны driver и bus'}, status=400)

        driver = Driver.objects.filter(pk=driver_id).first()
        if not driver:
            return Response({'detail': 'Водитель не найден'}, status=404)
        if driver.termination_date and driver.termination_date <= date.today():
            return Response({'detail': 'Водитель уволен'}, status=400)

        bus = Bus.objects.filter(pk=bus_id).first()
        if not bus:
            return Response({'detail': 'Автобус не найден'}, status=404)
        if not bus.is_active:
            return Response({'detail': 'Автобус списан'}, status=400)

        DriverBus.objects.filter(
            driver=driver, end_date__isnull=True
        ).update(end_date=date.today())

        assignment = DriverBus.objects.create(
            driver=driver, bus=bus, start_date=date.today()
        )
        serializer = self.get_serializer(assignment)
        return Response(serializer.data, status=201)


class FlightViewSet(viewsets.ModelViewSet):
    queryset = Flight.objects.select_related('direction', 'driver', 'bus').all()
    serializer_class = FlightSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        driver_id = self.request.query_params.get('driver')
        if driver_id:
            qs = qs.filter(driver_id=driver_id)
        bus_id = self.request.query_params.get('bus')
        if bus_id:
            qs = qs.filter(bus_id=bus_id)
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        if date_from:
            qs = qs.filter(start_date__gte=date_from)
        if date_to:
            qs = qs.filter(start_date__lte=date_to)
        return qs.order_by('start_date', 'start_time')

    @action(detail=True, methods=['post'], url_path='set-status')
    def set_status(self, request, pk=None):
        flight = self.get_object()
        status_value = request.data.get('status')
        if status_value not in dict(Flight.STATUS_CHOICES):
            return Response({'detail': 'Недопустимый статус'}, status=400)
        flight.status = status_value
        flight.message = request.data.get('message', flight.message)
        flight.save()
        return Response(self.get_serializer(flight).data)


class ReportViewSet(viewsets.ViewSet):
    """Сводные отчёты для диспетчера."""

    @action(detail=False, methods=['get'], url_path='drivers-on-route/(?P<route_id>[^/.]+)')
    def drivers_on_route(self, request, route_id=None):
        assignments = (
            DriverBus.objects
            .filter(bus__route_assignments__route_id=route_id)
            .select_related('driver__person', 'bus')
            .distinct()
        )
        data = [
            {
                'driver': str(a.driver),
                'bus': a.bus.state_number,
                'start_date': a.start_date,
                'end_date': a.end_date,
            }
            for a in assignments
        ]
        return Response(data)

    @action(detail=False, methods=['get'], url_path='route-times')
    def route_times(self, request):
        result = []
        for route in Route.objects.all():
            for d in route.directions.prefetch_related('intervals'):
                intervals = list(d.intervals.all())
                if not intervals:
                    continue
                result.append({
                    'route': route.name,
                    'direction': d.name,
                    'start_time': min(i.start_time for i in intervals),
                    'end_time': max(i.end_time for i in intervals),
                })
        return Response(result)

    @action(detail=False, methods=['get'], url_path='total-length')
    def total_length(self, request):
        total = DirectionStop.objects.aggregate(
            total=Sum('duration_from_prev')
        )['total'] or 0
        return Response({'total_duration_min': total})

    @action(detail=False, methods=['get'], url_path='not-on-line')
    def not_on_line(self, request):
        date = request.query_params.get('date')
        if not date:
            date = timezone.now().date()

        result = []
        for bus in Bus.objects.filter(is_active=True):
            if not Flight.objects.filter(bus=bus, start_date=date).exists():
                downtime = BusDowntime.objects.filter(
                    bus=bus, start_datetime__date=date
                ).first()
                reason = (
                    f"неисправность: {downtime.reason}"
                    if downtime else "отсутствие водителя"
                )
                result.append({'bus': bus.state_number, 'reason': reason})
        return Response(result)

    @action(detail=False, methods=['get'], url_path='drivers-by-class')
    def drivers_by_class(self, request):
        data = (
            Driver.objects
            .filter(termination_date__isnull=True)
            .values('driver_class__class_name')
            .annotate(count=Count('person', distinct=True))
            .order_by('driver_class__class_name')
        )
        return Response(list(data))

    @action(detail=False, methods=['get'], url_path='summary-report')
    def summary_report(self, request):
        report = []
        for bus_type in BusType.objects.all():
            buses = Bus.objects.filter(type=bus_type)
            bus_ids = list(buses.values_list('id', flat=True))
            routes = Route.objects.filter(
                bus_assignments__bus_id__in=bus_ids
            ).distinct()

            route_data = []
            for r in routes:
                r_buses = Bus.objects.filter(
                    route_assignments__route=r, id__in=bus_ids
                ).distinct()
                r_drivers = Driver.objects.filter(
                    bus_assignments__bus__route_assignments__route=r
                ).distinct()
                route_data.append({
                    'route': r.name,
                    'buses': list(r_buses.values_list('state_number', flat=True)),
                    'drivers': [str(d) for d in r_drivers],
                })

            drivers_list = list(
                Driver.objects.filter(
                    bus_assignments__bus_id__in=bus_ids,
                    termination_date__isnull=True
                ).distinct()
            )
            drivers_count = len(drivers_list)
            avg_experience = (
                sum(d.experience_years for d in drivers_list) / drivers_count
                if drivers_count else 0
            )
            avg_age = (
                sum(d.age for d in drivers_list) / drivers_count
                if drivers_count else 0
            )

            total_length = DirectionStop.objects.filter(
                direction__route__in=routes
            ).aggregate(total=Sum('duration_from_prev'))['total'] or 0

            report.append({
                'bus_type': bus_type.name,
                'capacity': bus_type.capacity,
                'buses_count': buses.count(),
                'routes': route_data,
                'total_route_length': total_length,
                'drivers_count': drivers_count,
                'avg_experience': round(avg_experience, 1),
                'avg_age': round(avg_age, 1),
            })
        return Response(report)

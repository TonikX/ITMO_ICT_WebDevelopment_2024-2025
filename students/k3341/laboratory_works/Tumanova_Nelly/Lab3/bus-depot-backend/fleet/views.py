from datetime import date as date_cls, datetime, time

from django.db.models import Exists, OuterRef, Q
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import BusType, Bus, BusDowntime
from .serializers import BusTypeSerializer, BusSerializer, BusDowntimeSerializer


class BusTypeViewSet(viewsets.ModelViewSet):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer


class BusViewSet(viewsets.ModelViewSet):
    queryset = Bus.objects.select_related('type').all()
    serializer_class = BusSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        on_date = self.request.query_params.get('on_date')
        if on_date:
            try:
                ctx['on_date'] = date_cls.fromisoformat(on_date)
            except ValueError:
                pass
        return ctx

    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params

        on_date = params.get('on_date')
        d = None
        if on_date:
            try:
                d = date_cls.fromisoformat(on_date)
            except ValueError:
                d = None

        if d:
            start = timezone.make_aware(datetime.combine(d, time.min))
            end = timezone.make_aware(datetime.combine(d, time.max))
            qs = qs.annotate(
                is_downtime=Exists(
                    BusDowntime.objects.filter(
                        bus=OuterRef('pk'),
                        start_datetime__lte=end,
                    ).filter(
                        Q(end_datetime__isnull=True) | Q(end_datetime__gte=start)
                    )
                )
            )

            if self.action == 'list':
                status = params.get('status', 'active')
                active_q = Q(is_active=True) & (
                    Q(decommission_date__isnull=True) | Q(decommission_date__gt=d)
                )
                fired_q = (
                    Q(decommission_date__isnull=False) & Q(decommission_date__lte=d)
                ) | (Q(is_active=False) & Q(decommission_date__isnull=True))

                if status == 'active':
                    qs = qs.filter(active_q)
                elif status == 'fired':
                    qs = qs.filter(fired_q)

        type_id = params.get('bus_type')
        if type_id:
            qs = qs.filter(type_id=type_id)

        age_min = params.get('age_min')
        age_max = params.get('age_max')
        if age_min or age_max:
            today = d or date_cls.today()
            ids = []
            for b in qs:
                age = today.year - b.manufacture_date.year - (
                    (today.month, today.day) < (b.manufacture_date.month, b.manufacture_date.day)
                )
                if age_min and age < int(age_min):
                    continue
                if age_max and age > int(age_max):
                    continue
                ids.append(b.id)
            qs = qs.filter(id__in=ids)

        driver_id = params.get('driver')
        if driver_id:
            from operations.models import DriverBus
            bus_ids = DriverBus.objects.filter(
                driver_id=driver_id,
                start_date__lte=d or date_cls.today(),
            ).filter(
                Q(end_date__isnull=True) | Q(end_date__gte=d or date_cls.today())
            ).values_list('bus_id', flat=True)
            qs = qs.filter(id__in=bus_ids)

        return qs

    @action(detail=True, methods=['post'], url_path='decommission')
    def decommission(self, request, pk=None):
        bus = self.get_object()
        if not bus.is_active:
            return Response({'detail': 'Автобус уже списан'}, status=400)
        bus.is_active = False
        bus.decommission_date = date_cls.today()
        bus.save()
        return Response({'detail': f'Автобус {bus.state_number} списан'})


class BusDowntimeViewSet(viewsets.ModelViewSet):
    queryset = BusDowntime.objects.select_related('bus').all()
    serializer_class = BusDowntimeSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        bus_id = self.request.query_params.get('bus')
        if bus_id:
            qs = qs.filter(bus_id=bus_id)
        return qs.order_by('-start_datetime')
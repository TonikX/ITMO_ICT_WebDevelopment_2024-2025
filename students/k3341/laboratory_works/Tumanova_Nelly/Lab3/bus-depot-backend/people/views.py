from datetime import date as date_cls, datetime, time

from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone
from rest_framework import viewsets

from .models import Person, DriverClass, Driver, DriverDowntime
from .serializers import PersonSerializer, DriverClassSerializer, DriverSerializer, DriverDowntimeSerializer


class PersonViewSet(viewsets.ModelViewSet):
    queryset = Person.objects.all()
    serializer_class = PersonSerializer


class DriverClassViewSet(viewsets.ModelViewSet):
    queryset = DriverClass.objects.all()
    serializer_class = DriverClassSerializer


class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.select_related('person', 'driver_class').all()
    serializer_class = DriverSerializer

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
                    DriverDowntime.objects.filter(
                        driver=OuterRef('pk'),
                        start_datetime__lte=end,
                    ).filter(
                        Q(end_datetime__isnull=True) | Q(end_datetime__gte=start)
                    )
                )
            )

            status = params.get('status', 'active')
            if status == 'active':
                qs = qs.filter(hire_date__lte=d).filter(
                    Q(termination_date__isnull=True) | Q(termination_date__gte=d)
                )
            elif status == 'fired':
                qs = qs.filter(
                    Q(hire_date__gt=d) |
                    Q(termination_date__lt=d)
                )

        class_id = params.get('driver_class')
        if class_id:
            qs = qs.filter(driver_class_id=class_id)

        exp_min = params.get('experience_min')
        exp_max = params.get('experience_max')
        if exp_min or exp_max:
            ids = []
            for drv in qs:
                exp = drv.experience_years_on(d)
                if exp_min and exp < int(exp_min):
                    continue
                if exp_max and exp > int(exp_max):
                    continue
                ids.append(drv.id)
            qs = qs.filter(id__in=ids)

        age_min = params.get('age_min')
        age_max = params.get('age_max')
        if age_min or age_max:
            ids = []
            for drv in qs:
                age = drv.age
                if age_min and age < int(age_min):
                    continue
                if age_max and age > int(age_max):
                    continue
                ids.append(drv.id)
            qs = qs.filter(id__in=ids)

        return qs


class DriverDowntimeViewSet(viewsets.ModelViewSet):
    queryset = DriverDowntime.objects.select_related('driver').all()
    serializer_class = DriverDowntimeSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        driver_id = self.request.query_params.get('driver')
        if driver_id:
            qs = qs.filter(driver_id=driver_id)
        return qs.order_by('-start_datetime')

    @action(detail=False, methods=['get'], url_path='by-date')
    def by_date(self, request):
        date_value = request.query_params.get('date')
        qs = self.get_queryset()
        if date_value:
            qs = qs.filter(start_datetime__date=date_value)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)
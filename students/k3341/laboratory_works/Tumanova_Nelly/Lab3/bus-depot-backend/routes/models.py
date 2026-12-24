from datetime import datetime, timedelta

from django.db import models
from django.db.models import Q


class Route(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        verbose_name = 'Маршрут'
        verbose_name_plural = 'Маршруты'

    def __str__(self):
        return self.name


class Direction(models.Model):
    route = models.ForeignKey(
        Route,
        on_delete=models.CASCADE,
        related_name='directions',
    )
    name = models.CharField(max_length=255)

    class Meta:
        verbose_name = 'Направление'
        verbose_name_plural = 'Направления'

    def __str__(self):
        return f"{self.route} ({self.name})"

    @property
    def total_distance(self):
        return sum(s.distance_from_prev for s in self.stops.all())

    @property
    def stops_count(self):
        return self.stops.count()

    @property
    def total_time(self):
        stops = list(self.stops.all())
        if not stops:
            return 0
        return sum(s.duration_from_prev for s in stops) + 3 * len(stops)

    def time_slots(self, on_date, day_type='weekday'):
        slots = []
        intervals = self.intervals.filter(
            day_type=day_type,
            valid_from__lte=on_date,
        ).filter(
            Q(valid_to__isnull=True) | Q(valid_to__gte=on_date)
        )
        for interval in intervals:
            cur = datetime.combine(on_date, interval.start_time)
            end = datetime.combine(on_date, interval.end_time)
            while cur <= end:
                slots.append(cur.time())
                cur += timedelta(minutes=interval.interval_min)
        return sorted(set(slots))


class MovementInterval(models.Model):
    DAY_TYPE_CHOICES = [
        ('weekday', 'Будни'),
        ('weekend', 'Выходные'),
        ('holiday', 'Праздники'),
    ]

    direction = models.ForeignKey(
        Direction,
        on_delete=models.CASCADE,
        related_name='intervals',
    )
    day_type = models.CharField(max_length=20, choices=DAY_TYPE_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    interval_min = models.PositiveIntegerField()
    valid_from = models.DateField()
    valid_to = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = 'Интервал движения'
        verbose_name_plural = 'Интервалы движения'

    def __str__(self):
        return f"{self.direction} {self.day_type} {self.start_time}-{self.end_time}"


class BusStop(models.Model):
    name = models.CharField(max_length=255)
    coordinates = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = 'Остановка'
        verbose_name_plural = 'Остановки'

    def __str__(self):
        return self.name


class DirectionStop(models.Model):
    direction = models.ForeignKey(
        Direction,
        on_delete=models.CASCADE,
        related_name='stops',
    )
    stop = models.ForeignKey(
        BusStop,
        on_delete=models.CASCADE,
        related_name='direction_stops',
    )
    order_number = models.PositiveIntegerField()
    duration_from_prev = models.PositiveIntegerField()
    distance_from_prev = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Остановка направления'
        verbose_name_plural = 'Остановки направлений'
        ordering = ['order_number']
        unique_together = ('direction', 'order_number')

    def __str__(self):
        return f"{self.direction} – {self.stop} (#{self.order_number})"
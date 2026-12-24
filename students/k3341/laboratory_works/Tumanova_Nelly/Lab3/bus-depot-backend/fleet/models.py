from datetime import date

from django.db import models


class BusType(models.Model):
    name = models.CharField(max_length=100)
    capacity = models.PositiveIntegerField()
    seats_number = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Тип автобуса'
        verbose_name_plural = 'Типы автобусов'

    def __str__(self):
        return self.name


class Bus(models.Model):
    type = models.ForeignKey(
        BusType,
        on_delete=models.PROTECT,
        related_name='buses',
    )
    state_number = models.CharField(max_length=20, unique=True)
    manufacture_date = models.DateField()
    is_active = models.BooleanField(default=True)
    decommission_date = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = 'Автобус'
        verbose_name_plural = 'Автобусы'

    def __str__(self):
        return self.state_number

    def age_on(self, on_date=None):
        today = on_date or date.today()
        start = self.manufacture_date
        if start > today:
            return 0
        return today.year - start.year - ((today.month, today.day) < (start.month, start.day))

    @property
    def age(self):
        return self.age_on()


class BusDowntime(models.Model):
    bus = models.ForeignKey(
        Bus,
        on_delete=models.CASCADE,
        related_name='downtimes',
    )
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField(blank=True, null=True)
    reason = models.CharField(max_length=255)

    class Meta:
        verbose_name = 'Простой автобуса'
        verbose_name_plural = 'Простои автобусов'

    def __str__(self):
        return f"{self.bus}: {self.reason}"
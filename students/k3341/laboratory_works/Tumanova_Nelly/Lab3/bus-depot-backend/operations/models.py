from django.core.exceptions import ValidationError
from django.db import models
from datetime import date


class BusRoute(models.Model):
    bus = models.ForeignKey(
        'fleet.Bus',
        on_delete=models.CASCADE,
        related_name='route_assignments',
    )
    route = models.ForeignKey(
        'routes.Route',
        on_delete=models.CASCADE,
        related_name='bus_assignments',
    )
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = 'Закрепление автобуса за маршрутом'
        verbose_name_plural = 'Закрепления автобусов за маршрутами'

    def __str__(self):
        return f"{self.bus} на {self.route}"

    def clean(self):
        if not self.bus.is_active:
            raise ValidationError({'bus': 'Нельзя закрепить списанный автобус.'})
        if self.end_date and self.start_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': 'Дата окончания раньше даты начала.'})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class DriverBus(models.Model):
    bus = models.ForeignKey(
        'fleet.Bus',
        on_delete=models.CASCADE,
        related_name='driver_assignments',
    )
    driver = models.ForeignKey(
        'people.Driver',
        on_delete=models.CASCADE,
        related_name='bus_assignments',
    )
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = 'Закрепление водителя за автобусом'
        verbose_name_plural = 'Закрепления водителей за автобусами'

    def __str__(self):
        return f"{self.driver}  {self.bus}"

    def clean(self):
        if self.driver.termination_date and self.driver.termination_date <= date.today():
            raise ValidationError({'driver': 'Нельзя закрепить уволенного водителя.'})
        if not self.bus.is_active:
            raise ValidationError({'bus': 'Нельзя закрепить списанный автобус.'})
        if self.end_date and self.start_date and self.end_date < self.start_date:
            raise ValidationError({'end_date': 'Дата окончания раньше даты начала.'})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Flight(models.Model):
    STATUS_CHOICES = [
        ('planned', 'Запланирован'),
        ('done', 'Выполнен'),
        ('cancelled', 'Отменён'),
    ]

    direction = models.ForeignKey(
        'routes.Direction',
        on_delete=models.CASCADE,
        related_name='flights',
    )
    driver = models.ForeignKey(
        'people.Driver',
        on_delete=models.PROTECT,
        related_name='flights',
    )
    bus = models.ForeignKey(
        'fleet.Bus',
        on_delete=models.PROTECT,
        related_name='flights',
    )
    start_date = models.DateField()
    start_time = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    message = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Рейс'
        verbose_name_plural = 'Рейсы'

    def __str__(self):
        return f"Рейс {self.id}: {self.bus} / {self.driver}"

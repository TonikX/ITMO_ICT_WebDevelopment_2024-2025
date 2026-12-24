from datetime import date

from django.db.models.signals import post_save
from django.dispatch import receiver

from people.models import Driver
from fleet.models import Bus
from .models import BusRoute, DriverBus


@receiver(post_save, sender=Driver)
def close_driver_assignments(sender, instance, **kwargs):
    """При увольнении водителя закрываем его активные закрепления."""
    if instance.termination_date:
        DriverBus.objects.filter(
            driver=instance, end_date__isnull=True
        ).update(end_date=instance.termination_date)


@receiver(post_save, sender=Bus)
def close_bus_assignments(sender, instance, **kwargs):
    """При списании автобуса закрываем его закрепления за маршрутами и водителями."""
    if not instance.is_active:
        today = date.today()
        BusRoute.objects.filter(
            bus=instance, end_date__isnull=True
        ).update(end_date=today)
        DriverBus.objects.filter(
            bus=instance, end_date__isnull=True
        ).update(end_date=today)
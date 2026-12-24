from datetime import date
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Bus


@receiver(post_save, sender=Bus)
def set_decommission_date(sender, instance, **kwargs):
    if not instance.is_active and not instance.decommission_date:
        Bus.objects.filter(pk=instance.pk).update(decommission_date=date.today())
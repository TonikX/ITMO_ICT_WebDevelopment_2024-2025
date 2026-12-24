from django.contrib import admin
from .models import BusType, Bus, BusDowntime


@admin.register(BusType)
class BusTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'capacity', 'seats_number')


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ('state_number', 'type', 'manufacture_date', 'is_active')
    list_filter = ('type', 'is_active')
    search_fields = ('state_number',)


@admin.register(BusDowntime)
class BusDowntimeAdmin(admin.ModelAdmin):
    list_display = ('bus', 'start_datetime', 'end_datetime', 'reason')
    list_filter = ('bus',)
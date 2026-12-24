from django.contrib import admin
from .models import BusRoute, DriverBus, Flight


@admin.register(BusRoute)
class BusRouteAdmin(admin.ModelAdmin):
    list_display = ('bus', 'route', 'start_date', 'end_date')


@admin.register(DriverBus)
class DriverBusAdmin(admin.ModelAdmin):
    list_display = ('driver', 'bus', 'start_date', 'end_date')


@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = ('direction', 'driver', 'bus', 'start_date', 'start_time', 'status')
    list_filter = ('status', 'start_date')
from django.contrib import admin
from .models import Route, Direction, MovementInterval, BusStop, DirectionStop


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Direction)
class DirectionAdmin(admin.ModelAdmin):
    list_display = ('route', 'name')


@admin.register(MovementInterval)
class MovementIntervalAdmin(admin.ModelAdmin):
    list_display = ('direction', 'day_type', 'start_time', 'end_time', 'interval_min')


@admin.register(BusStop)
class BusStopAdmin(admin.ModelAdmin):
    list_display = ('name', 'coordinates')


@admin.register(DirectionStop)
class DirectionStopAdmin(admin.ModelAdmin):
    list_display = ('direction', 'stop', 'order_number', 'duration_from_prev', 'distance_from_prev')
from django.contrib import admin
from .models import Person, DriverClass, Driver, DriverDowntime


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'patronymic', 'birth_date')
    search_fields = ('last_name', 'first_name')


@admin.register(DriverClass)
class DriverClassAdmin(admin.ModelAdmin):
    list_display = ('class_name', 'base_salary')


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('person', 'driver_class', 'hire_date', 'termination_date', 'experience_years', 'salary')
    list_filter = ('driver_class',)
    search_fields = ('person__last_name', 'person__first_name')


@admin.register(DriverDowntime)
class DriverDowntimeAdmin(admin.ModelAdmin):
    list_display = ('driver', 'start_datetime', 'end_datetime', 'reason')
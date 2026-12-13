from django.contrib import admin
from .models import (
    Aircraft, AircraftBrand, AircraftType, Employee, Flight, Organization, Route,
)

admin.site.register([
    Organization, AircraftBrand, AircraftType, Aircraft, Route, Flight, Employee,
])
# Django admin currently does not support CompositePrimaryKey models.

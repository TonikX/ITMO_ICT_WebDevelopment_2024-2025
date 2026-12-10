from django.contrib import admin
from .models import Car,Driver,DrivingLicense,Ownership
admin.site.register([Car,Driver,DrivingLicense,Ownership])

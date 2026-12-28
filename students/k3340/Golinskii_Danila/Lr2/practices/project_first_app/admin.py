from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import CarForm, OwnerChangeForm, OwnerForm
from .models import Car, CarOwner, DrivingLicense, Ownership

admin.site.site_header = "Автомобильный реестр"
admin.site.site_title = "АвтоРеестр"


@admin.register(CarOwner)
class CarOwnerAdmin(UserAdmin):
    form = OwnerChangeForm
    add_form = OwnerForm
    fieldsets = UserAdmin.fieldsets + (
        ("Сведения о владельце", {
            "fields": ("birth_date", "passport_number", "address", "nationality", "is_dealership_owner"),
        }),
    )
    add_fieldsets = (
        ("Учётная запись", {"fields": ("username", "password1", "password2")}),
        ("Владелец", {
            "fields": ("first_name", "last_name", "birth_date", "passport_number", "address", "nationality"),
        }),
    )
    list_display = ("username", "first_name", "last_name", "birth_date", "is_dealership_owner", "is_staff")
    search_fields = ("username", "first_name", "last_name", "passport_number")


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    form = CarForm
    list_display = ("plate", "brand", "model", "color")
    search_fields = ("plate", "brand", "model")
    list_filter = ("brand",)


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("owner", "car", "start_date", "end_date")
    search_fields = ("owner__last_name", "car__plate")
    list_filter = ("start_date", "end_date")


@admin.register(DrivingLicense)
class DrivingLicenseAdmin(admin.ModelAdmin):
    list_display = ("number", "owner", "category", "issued_at")
    list_filter = ("category",)
    search_fields = ("number", "owner__last_name")

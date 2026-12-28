from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Параграф · Проверка работ"
admin.site.site_title = "Параграф"
urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("board.urls")),
]

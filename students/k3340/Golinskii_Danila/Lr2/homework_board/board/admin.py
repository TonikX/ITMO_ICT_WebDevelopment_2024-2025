from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Assignment, SchoolClass, Subject, Submission, User


admin.site.site_header = "Доска домашних заданий"
admin.site.site_title = "Управление доской"
admin.site.index_title = "Администрирование"


@admin.register(User)
class BoardUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Обучение", {"fields": ("school_class",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Профиль", {"fields": ("first_name", "last_name", "school_class")}),
    )
    list_display = ("username", "last_name", "first_name", "school_class", "is_staff")
    list_filter = ("is_staff", "school_class")


@admin.register(SchoolClass, Subject)
class DirectoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "school_class", "teacher", "issued_at", "due_at")
    list_filter = ("school_class", "subject", "due_at")
    search_fields = ("title", "text")
    list_select_related = ("subject", "school_class", "teacher")

    def get_queryset(self, request):
        return super().get_queryset(request).visible_to(request.user)

    def get_exclude(self, request, obj=None):
        if not request.user.is_superuser:
            return ("teacher",)
        return super().get_exclude(request, obj)

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser:
            obj.teacher = request.user
        super().save_model(request, obj, form, change)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    fields = ("assignment", "student", "text", "submitted_at", "late", "grade")
    readonly_fields = ("assignment", "student", "text", "submitted_at", "late")
    list_display = ("student", "assignment", "submitted_at", "late", "grade")
    list_filter = ("assignment__school_class", "assignment__subject", "grade", "submitted_at")
    search_fields = (
        "student__username", "student__first_name", "student__last_name",
        "assignment__title", "text",
    )

    @admin.display(boolean=True, description="Опоздание")
    def late(self, obj):
        return obj.is_late

    def get_queryset(self, request):
        answers = super().get_queryset(request).select_related(
            "student", "assignment__school_class", "assignment__subject",
        )
        if not request.user.is_superuser:
            answers = answers.filter(assignment__teacher=request.user)
        return answers

    def has_add_permission(self, request):
        # Ответы появляются только после отправки самими учениками.
        return False

    def save_model(self, request, obj, form, change):
        # Оценивание не меняет ни текст, ни время отправки ответа.
        obj.save(update_fields=["grade"])

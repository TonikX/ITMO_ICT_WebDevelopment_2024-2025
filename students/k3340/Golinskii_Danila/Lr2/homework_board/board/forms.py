from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Assignment, SchoolClass, Submission


class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(label="Имя", max_length=150)
    last_name = forms.CharField(label="Фамилия", max_length=150)
    school_class = forms.ModelChoiceField(
        label="Класс", queryset=SchoolClass.objects.all(), empty_label="Выберите класс",
    )

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "first_name", "last_name", "school_class")


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ("title", "subject", "school_class", "issued_at", "due_at", "text", "penalties")
        widgets = {
            "issued_at": forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}),
            "due_at": forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}),
            "text": forms.Textarea(attrs={"rows": 5}),
            "penalties": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key in ("issued_at", "due_at"):
            self.fields[key].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"]
        if not self.instance.pk:
            self.initial["due_at"] = timezone.now() + timezone.timedelta(days=7)


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ("text",)
        widgets = {
            "text": forms.Textarea(attrs={"rows": 6, "placeholder": "Введите ответ на задание…"}),
        }

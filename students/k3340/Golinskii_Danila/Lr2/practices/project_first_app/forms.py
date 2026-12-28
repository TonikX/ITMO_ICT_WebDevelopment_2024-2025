from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import Car


class OwnerForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = (
            "first_name", "last_name", "birth_date", "passport_number",
            "address", "nationality", "username",
        )
        widgets = {
            "birth_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("passport_number", "address", "nationality"):
            self.fields[name].required = True


class OwnerChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = get_user_model()


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("brand", "model", "plate", "color")
        widgets = {
            "brand": forms.TextInput(attrs={"placeholder": "Например, Toyota"}),
            "model": forms.TextInput(attrs={"placeholder": "Например, Corolla"}),
            "plate": forms.TextInput(attrs={"placeholder": "А123ВС78"}),
        }

    def clean_plate(self):
        return self.cleaned_data["plate"].upper()

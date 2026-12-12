from django import forms
from .models import *


class TravelRequestForm(forms.ModelForm):
    class Meta:
        model = Travel
        fields = [
            "start_lat", "start_lng", "end_lat", "end_lng",
            "scheduled_at", "seats", "description",
        ]

        widgets = {
            "start_lat": forms.HiddenInput(),
            "start_lng": forms.HiddenInput(),
            "end_lat": forms.HiddenInput(),
            "end_lng": forms.HiddenInput(),
            "scheduled_at": forms.HiddenInput(),
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_scheduled_at(self):
        value = self.cleaned_data.get("scheduled_at")
        if value and value < timezone.now():
            raise forms.ValidationError("زمان حرکت نمی‌تواند در گذشته باشد.")
        return value

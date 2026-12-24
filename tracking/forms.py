from django import forms
from django.utils import timezone
from datetime import timedelta
from .models import Travel, TravelRate

MIN_LEAD = timedelta(minutes=30)
MAX_LEAD = timedelta(days=7)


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
        if not value:
            return value

        now = timezone.now()
        if value < now + MIN_LEAD:
            raise forms.ValidationError(
                "زمان حرکت باید حداقل ۳۰ دقیقه بعد از الان باشد.")
        if value > now + MAX_LEAD:
            raise forms.ValidationError(
                "زمان حرکت نمی‌تواند بیشتر از ۷ روز آینده باشد.")
        return value


class TravelCanceledForm(forms.ModelForm):
    class Meta:
        model = Travel
        fields = ['cancel_reason']

        widgets = {
            "cancel_reason": forms.TextInput(),
        }

        labels = {
            'cancel_reason': 'علت لغو'
        }


class TravelRateForm(forms.ModelForm):
    class Meta:
        model = TravelRate
        fields = ['rate']

        widgets = {'rate': forms.Select(choices=[
            ('', 'انتخاب کنید'),
            (5, '۵ - عالی'),
            (4, '۴ - خوب'),
            (3, '۳ - متوسط'),
            (2, '۲ - ضعیف'),
            (1, '۱ - خیلی بد'),
        ]),
        }

        labels = {'rate': 'امتیاز شما به راننده', }

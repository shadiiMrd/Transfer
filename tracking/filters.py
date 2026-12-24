import django_filters
from django import forms
from django.db.models import Q

from .models import Travel


class TravelFilter(django_filters.FilterSet):
    passenger_name = django_filters.CharFilter(
        method='filter_passenger_name', label='نام مسافر',
        widget=forms.TextInput(attrs={'placeholder': 'نام یا نام خانوادگی'}),
    )
    start_address = django_filters.CharFilter(
        lookup_expr='icontains', label='مبدا',
        widget=forms.TextInput(attrs={'placeholder': 'بخشی از آدرس مبدا'}),
    )
    end_address = django_filters.CharFilter(
        lookup_expr='icontains', label='مقصد',
        widget=forms.TextInput(attrs={'placeholder': 'بخشی از آدرس مقصد'}),
    )
    status = django_filters.ChoiceFilter(
        choices=Travel.Status.choices, label='وضعیت', empty_label='همه‌ی وضعیت‌ها',
    )

    class Meta:
        model = Travel
        fields = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # فیلتر نام مسافر فقط برای راننده‌هاست
        if not self.request.user.is_driver:
            del self.filters['passenger_name']

    def filter_passenger_name(self, queryset, name, value):
        # «علی رضایی» یعنی هر دو کلمه باید در نام یا نام خانوادگی باشند
        for word in value.split():
            queryset = queryset.filter(
                Q(passenger__first_name__icontains=word)
                | Q(passenger__last_name__icontains=word)
            )
        return queryset
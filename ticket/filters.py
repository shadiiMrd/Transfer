from django import forms
import django_filters
import jdatetime
from .models import Ticket


class TicketFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        method='search_filter',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'موضوع'}))

    start_date = django_filters.CharFilter(
        method='filter_start_date',
        widget=forms.TextInput(attrs={
            'id': 'start_date',
            'class': 'form-control',
            'autocomplete': 'off',  # جلوگیری از پر شدن خودکار مرورگر
            'value': '',  # مقدار پیش‌فرض خالی
            'placeholder': 'از شروع',
        })
    )

    end_date = django_filters.CharFilter(
        method='filter_end_date',
        widget=forms.TextInput(attrs={
            'id': 'end_date',
            'class': 'form-control',
            'autocomplete': 'off',
            'value': '',  # مقدار پیش‌فرض خالی
            'placeholder': 'تا پایان',
        })
    )

    class Meta:
        model = Ticket
        fields = []

    def search_filter(self, queryset, name, value):
        if value:
            return queryset.filter(subject__icontains=value)
        return queryset

    def filter_start_date(self, queryset, name, value):
        if value:
            try:
                jalali_date = jdatetime.datetime.strptime(value, "%Y/%m/%d")
                gregorian_date = jalali_date.togregorian()
                return queryset.filter(created__gte=gregorian_date)
            except:
                return queryset
        return queryset

    def filter_end_date(self, queryset, name, value):
        if value:
            try:
                jalali_date = jdatetime.datetime.strptime(value, "%Y/%m/%d")
                gregorian_date = jalali_date.togregorian()
                return queryset.filter(created__lte=gregorian_date)
            except:
                return queryset
        return queryset

import django_filters
import jdatetime
from django import forms
import django_jalali
from tracking.models import *


class TrackingReportFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method='search_filter',
                                       widget=forms.TextInput(attrs={'class': 'form-control' ,
                                                                     'placeholder' : 'شماره درخواست'}))

    start_date = django_filters.CharFilter(method='filter_start_date',
                                           widget=forms.TextInput(attrs={
                                               'id': 'start_date',
                                               'class': 'form-control',
                                               'autocomplete': 'off',
                                               'value': '',
                                               'placeholder': 'شروع از',
                                           }))

    end_date = django_filters.CharFilter(method='filter_end_date',
                                         widget=forms.TextInput(attrs={'id': 'end_date',
                                                                       'class': 'form-control',
                                                                       'autocomplete': 'off',
                                                                       'value': '',
                                                                       'placeholder': 'تا تاریخ'}))

    class Meta:
        model = Travel
        fields = []

    def search_filter(self, queryset, name, value):
        if value:
            return queryset.filter(id__icontains=value)
        return queryset

    def filter_start_date(self, queryset, name, value):
        if value:
            try:
                jalali_date = jdatetime.datetime.strptime(value, "%Y/%m/%d")
                gregorian_date = jalali_date.togregorian()
                return queryset.filter(start_time__gte=gregorian_date)
            except ValueError:
                return queryset
        return queryset

    def filter_end_date(self, queryset, name, value):
        if value:
            try:
                jalali_date = jdatetime.datetime.strptime(value, "%Y/%m/%d")
                georgian_date = jalali_date.togregorian()
                return queryset.filter(end_time__gte=georgian_date)
            except ValueError:
                return queryset
        return queryset

from django import forms
from django_jalali.forms import jDateField , jDateInput
from .models import *


class AddTicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['subject', 'text', ]

        labels = {
            'subject': 'موضوع',
            'text': 'متن درخواست',
        }


class AddReplyTicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['text', 'file']

        labels = {
            'text': 'متن درخواست',
            'file':'فایل پیوست'
        }


class SearchForm(forms.Form):
    search = forms.CharField(required=False, label=None, widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'جست و جو'}))

    start_date = jDateField(
        required=False,
        label='از تاریخ',
        widget=jDateInput(attrs={'class': 'form-control'}),
    )
    end_date = jDateField(
        required=False,
        label='تا تاریخ'
    )
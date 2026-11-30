import os

from django.db import models
from accounts.models import User
from django_jalali.db import models as jmodels
from django.core.exceptions import ValidationError

ALLOWED_EXTENSIONS = ['.pdf', '.png', '.jpg', '.jpeg', '.doc', '.docx']
MAX_SIZE = 10 * 1024 * 1024


def validate_file(file):
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError('پسوند نامعتبر است')
    if file.size > MAX_SIZE:
        raise ValidationError('حجم فایل زیاد است')


class Ticket(models.Model):
    STATUS_CHOICES = (
        ('ثبت شده', 'ثبت شده'),
        ('در حال بررسی', 'درحال بررسی'),
        ('بسته شده', 'بسته شده')
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CHOICES[0][0])
    text = models.TextField()
    file = models.FileField(upload_to='ticket/files/', validators=[validate_file], blank=True, null=True)

    reply = models.ForeignKey('self', on_delete=models.CASCADE, related_name='replies', blank=True, null=True)
    is_reply = models.BooleanField(default=False)

    created = jmodels.jDateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject

    def get_persian_date(self):
        return self.created.strftime('%Y/%m/%d')

    def get_persian_date_time(self):
        return self.created.strftime('%Y/%m/%d %H:%M')

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from accounts.models import User

PLATE_LETTERS = [
    ('الف', 'الف'), ('ب', 'ب'), ('پ', 'پ'), ('ت', 'ت'), ('ث', 'ث'),
    ('ج', 'ج'), ('چ', 'چ'), ('ح', 'ح'), ('خ', 'خ'), ('د', 'د'),
    ('ذ', 'ذ'), ('ر', 'ر'), ('ز', 'ز'), ('ژ', 'ژ'), ('س', 'س'),
    ('ش', 'ش'), ('ص', 'ص'), ('ض', 'ض'), ('ط', 'ط'), ('ظ', 'ظ'),
    ('ع', 'ع'), ('غ', 'غ'), ('ف', 'ف'), ('ق', 'ق'), ('ک', 'ک'),
    ('گ', 'گ'), ('ل', 'ل'), ('م', 'م'), ('ن', 'ن'), ('و', 'و'),
    ('ه', 'ه'), ('ی', 'ی'),
]

COLOR_MAP = {
    'سفید': '#ffffff',
    'مشکی': '#111111',
    'نقره‌ای': '#c0c0c0',
    'نقرهای': '#c0c0c0',
    'خاکستری': '#808080',
    'قرمز': '#d32f2f',
    'آبی': '#1976d2',
    'سبز': '#388e3c',
    'زرد': '#fbc02d',
    'نارنجی': '#f57c00',
    'قهوه‌ای': '#6d4c41',
    'بژ': '#d7c4a3',
}


class Car(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='کاربر', )

    name = models.CharField('مدل ماشین', max_length=100)
    color = models.CharField('رنگ', max_length=100)

    plate_part1 = models.PositiveSmallIntegerField(
        'دو رقم اول',
        validators=[MinValueValidator(10), MaxValueValidator(99)],
    )
    plate_letter = models.CharField('حرف',
                                    max_length=3, choices=PLATE_LETTERS, )
    plate_part3 = models.PositiveSmallIntegerField(
        'سه رقم',
        validators=[MinValueValidator(100), MaxValueValidator(999)],
    )
    plate_iran = models.PositiveSmallIntegerField(
        'کد ایران',
        validators=[MinValueValidator(10), MaxValueValidator(99)],
    )

    is_active = models.BooleanField('فعال', default=True)

    created_at = models.DateTimeField('تاریخ ثبت', auto_now_add=True)
    updated_at = models.DateTimeField('آخرین ویرایش', auto_now=True)

    class Meta:
        verbose_name = 'ماشین'
        verbose_name_plural = 'ماشین‌ها'
        constraints = [
            models.UniqueConstraint(
                fields=['plate_part1', 'plate_letter', 'plate_part3', 'plate_iran'],
                name='unique_plate',
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.plate}) - {self.user}"

    @property
    def plate(self):
        return f"{self.plate_part1} {self.plate_letter} {self.plate_part3} - ایران {self.plate_iran}"

    @property
    def color_hex(self):
        return COLOR_MAP.get(self.color.strip())
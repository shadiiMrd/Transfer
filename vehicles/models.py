from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.db import models

from accounts.models import User


class Car(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='کاربر', )

    name = models.CharField('مدل ماشین', max_length=100)
    color = models.CharField('رنگ', max_length=100)

    plate_part1 = models.PositiveSmallIntegerField(
        'دو رقم اول',
        validators=[MinValueValidator(10), MaxValueValidator(99)],
    )
    plate_letter = models.CharField(
        'حرف',
        max_length=2,
        validators=[RegexValidator(r'^[آ-ی]{1,2}$', 'فقط حروف فارسی')],
    )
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

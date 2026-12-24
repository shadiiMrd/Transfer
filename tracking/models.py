from tkinter.constants import CASCADE
import jdatetime
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.db import models
from accounts.models import User
from django.utils import timezone
from vehicles.models import Car
from datetime import timedelta
from django.db.models import Avg

LAT_VALIDATORS = [MinValueValidator(-90), MaxValueValidator(90)]
LNG_VALIDATORS = [MinValueValidator(-180), MaxValueValidator(180)]


class Travel(models.Model):
    TRIP_WINDOW = timedelta(hours=1)
    START_EARLY = timedelta(minutes=30)
    WAIT_LIMIT = timedelta(minutes=10)
    CLOSE_BEFORE = timedelta(minutes=5)

    class Status(models.TextChoices):
        PENDING = "pending", "در انتظار تایید"
        ACCEPTED = "accepted", "تایید شد"
        IN_PROGRESS = "in_progress", "در حال حرکت"
        COMPLETED = "completed", "رسیده به مقصد"
        CANCELED = "canceled", "لغو شده"

    # مسافر
    passenger = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="passenger_travels", verbose_name="مسافر", )

    # راننده (بعداً ست می‌شود)
    driver = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="driver_travels", limit_choices_to={"is_driver": True},
        verbose_name="راننده",
    )
    car = models.ForeignKey(Car, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name="travels", verbose_name="خودرو", )
    start_lat = models.FloatField(validators=LAT_VALIDATORS)
    start_lng = models.FloatField(validators=LNG_VALIDATORS)
    end_lat = models.FloatField(validators=LAT_VALIDATORS)
    end_lng = models.FloatField(validators=LNG_VALIDATORS)
    start_address = models.CharField("مبدا", max_length=500, blank=True)
    end_address = models.CharField("مقصد", max_length=500, blank=True)

    status = models.CharField("وضعیت", max_length=20, choices=Status.choices,
                              default=Status.PENDING, db_index=True, )
    seats = models.PositiveSmallIntegerField("تعداد مسافر", default=1,
                                             validators=[MinValueValidator(1), MaxValueValidator(4)], )
    cancel_reason = models.CharField("دلیل لغو", max_length=200, blank=True)
    description = models.CharField("توضیحات", max_length=300, blank=True)

    scheduled_at = models.DateTimeField("زمان درخواستی حرکت", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    canceled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'سفر'
        verbose_name_plural = 'سفرها'

        constraints = [
            models.UniqueConstraint(
                name='one_active_travel_per_drive',
                fields=['driver'],
                condition=models.Q(status='in_progress'),
            ),
        ]

    def __str__(self):
        return f"سفر #{self.id} - {self.status}"

    @staticmethod
    def to_jalali(value, with_time=False):
        if not value:
            return "—"
        value = timezone.localtime(value)
        fmt = "%Y/%m/%d %H:%M" if with_time else "%Y/%m/%d"
        return jdatetime.datetime.fromgregorian(datetime=value).strftime(fmt)

    @property
    def scheduled_jalali(self):
        return self.to_jalali(self.scheduled_at, with_time=True)

    @property
    def expires_at(self):
        if self.scheduled_at:
            return self.scheduled_at - self.WAIT_LIMIT
        return self.created_at + self.WAIT_LIMIT

    @property
    def is_expired(self):
        return (self.status == self.Status.PENDING
                and timezone.now() > self.expires_at)

    @property
    def created_jalali(self):
        return self.to_jalali(self.created_at, with_time=True)

    def clean(self):
        super().clean()
        if self.driver_id and self.driver_id == self.passenger_id:
            raise ValidationError("راننده و مسافر نمی‌توانند یک نفر باشند.")

        start = (self.start_lat, self.start_lng)
        end = (self.end_lat, self.end_lng)
        if None not in start and start == end:
            raise ValidationError("مبدا و مقصد نمی‌توانند یکی باشند.")

    @property
    def can_start(self):
        if self.status != self.Status.ACCEPTED:
            return False
        if not self.scheduled_at:
            return True
        return timezone.now() >= self.scheduled_at - self.START_EARLY

    @property
    def start_opens_jalali(self):
        if not self.scheduled_at:
            return "—"
        return self.to_jalali(self.scheduled_at - self.START_EARLY, with_time=True)

    @property
    def can_cancel(self):
        return self.status in (self.Status.PENDING, self.Status.ACCEPTED)


class TravelLocation(models.Model):
    travel = models.ForeignKey(
        Travel, on_delete=models.CASCADE, related_name="locations",
    )

    lat = models.FloatField(validators=LAT_VALIDATORS)
    lng = models.FloatField(validators=LNG_VALIDATORS)

    created_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = 'مکان لحظه ای سفر'
        verbose_name_plural = 'مکان لحظه ای سفرها'
        indexes = [models.Index(fields=["travel", "created_at"])]

    def __str__(self):
        return f"موقعیت سفر #{self.travel_id}"


class TravelRate(models.Model):
    travel = models.OneToOneField(Travel, on_delete=models.CASCADE, related_name="rating")
    rate = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )

    class Meta:
        verbose_name = 'امتیاز'
        verbose_name_plural = 'امتیازها'

    @classmethod
    def total_rate(cls, driver):
        return cls.objects.filter(travel__driver=driver).aggregate(
            avg=Avg('rate')
        )['avg'] or 0

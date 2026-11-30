from django.db import models
from accounts.models import User
from django_jalali.db import models as jmodels
from geopy.geocoders import Nominatim


class Car(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    name = models.CharField(max_length=100)
    color = models.CharField(max_length=100)

    pelak_1 = models.PositiveSmallIntegerField()
    pelak_2 = models.CharField(max_length=2)
    pelak_3 = models.PositiveSmallIntegerField()
    pelak_4 = models.PositiveSmallIntegerField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} - {self.name}"


class Travel(models.Model):
    TRAVEL_STATUS = (
        ('در انتضار تایید', 'در انتضار تایید'),
        ('تایید شد', 'تایید شد'),
        ('در حال حرکت', 'در حال حرکت'),
        ('رسیدن به مقصد', 'رسیدن به مقصد'),
        ('کنسل', 'کنسل'),
    )
    # مسافر
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="user_routes"
    )

    # راننده (بعداً ست می‌شود)
    driver = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="driver_routes"
    )
    car = models.ForeignKey(Car, on_delete=models.CASCADE, blank=True, null=True)

    start_lat = models.FloatField()
    start_lng = models.FloatField()
    end_lat = models.FloatField()
    end_lng = models.FloatField()

    status = models.CharField(
        max_length=20,
        choices=TRAVEL_STATUS,
        default=TRAVEL_STATUS[0][0]
    )

    created_at = jmodels.jDateTimeField(auto_now_add=True)

    start_time = jmodels.jDateTimeField(blank=True, null=True)
    end_time = jmodels.jDateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Route #{self.id} - {self.status}"

    def get_persian_created_at(self):
        return self.created_at.strftime("%Y/%m/%d")


    def get_persian_created_at_time(self):
        return self.created_at.strftime('%Y/%m/%d %H:%M')

    def get_persian_start_date(self):
        return self.start_time.strftime('%Y/%m/%d')

    def get_persian_start_date_time(self):
        return self.start_time.strftime('%Y/%m/%d %H:%M')

    def get_persian_end_date(self):
        return self.end_time.strftime('%Y/%m/%d')

    def get_persian_end_date_time(self):
        return self.end_time.strftime('%Y/%m/%d %H:%M')

    def get_start_address(self):
        try:
            geolocator = Nominatim(user_agent="tracking")
            location = geolocator.reverse((self.start_lat, self.start_lng))
            return location.address if location else 'آدرس نامشخص'
        except Exception:
            return 'آدرس نامشخص'

    def get_end_address(self):
        try:
            geolocator = Nominatim(user_agent="tracking")
            location = geolocator.reverse((self.end_lat, self.end_lng))
            return location.address if location else 'آدرس نامشخص'
        except Exception:
            return 'آدرس نامشخص'


class TravelLocation(models.Model):
    route = models.ForeignKey(
        Travel,
        on_delete=models.CASCADE,
        related_name="locations"
    )

    lat = models.FloatField()
    lng = models.FloatField()

    created_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Route {self.route.id} Location"

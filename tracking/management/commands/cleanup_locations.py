from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from tracking.models import Travel, TravelLocation

KEEP_DAYS = 30


class Command(BaseCommand):
    help = "حذف لوکیشن سفرهای تمام‌شده یا لغوشده که از پایانشان بیش از KEEP_DAYS روز گذشته"

    def handle(self, *args, **options):
        limit = timezone.now() - timedelta(days=KEEP_DAYS)

        old_ids = Travel.objects.filter(
            status__in=[Travel.Status.COMPLETED, Travel.Status.CANCELED],
        ).filter(
            ended_at__lt=limit
        ).values_list('id', flat=True)

        deleted, _ = TravelLocation.objects.filter(travel_id__in=old_ids).delete()
        self.stdout.write(f"{deleted} ردیف حذف شد.")
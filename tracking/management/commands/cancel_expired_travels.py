from datetime import timedelta
from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils import timezone
from tracking.models import Travel, TravelLocation

CANCEL_DAYS = 1
WAIT_MINUTES = 10


class Command(BaseCommand):
    help = 'لغو خودکار سفرهای منقضی شده'

    def handle(self, *args, **options):
        now = timezone.now()
        scheduled = Q(scheduled_at__lte=now)
        immediate = Q(scheduled_at__isnull=True, created_at__lt=now - timedelta(minutes=WAIT_MINUTES))
        count = Travel.objects.filter(scheduled | immediate, status__in=Travel.Status.PENDING).update(
            status=Travel.Status.CANCELED,
            canceled_at=now,
            cancel_reason='لغو خودکار: راننده‌ای پیدا نشد',
        )
        self.stdout.write(f'{count} سفر لغو شد.')
